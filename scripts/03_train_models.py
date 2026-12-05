"""Step 3 - Train, tune, validate and compare classical ML models.

Design
  * Stratified 80/20 train/test split (seed 42); the test set is used ONCE at the end.
  * Hyper-parameters chosen by GridSearchCV with 5-fold stratified CV on the training
    set, scoring = macro-F1 (treats every disease equally despite class imbalance).
  * Class imbalance handled with class weights (no synthetic oversampling).
  * Models: Logistic Regression, K-Nearest Neighbours, SVM (RBF), Random Forest, XGBoost
    on deep EfficientNet features; Logistic Regression and Random Forest on the
    hand-crafted colour features as a baseline.

Outputs: tables (tuning, CV, test metrics, per-class), figures (confusion matrices,
ROC curves, model comparison, PCA/t-SNE of features), best model in models/.
"""
import json
import time

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.manifold import TSNE
from sklearn.metrics import (accuracy_score, auc, balanced_accuracy_score,
                             classification_report, confusion_matrix, f1_score,
                             roc_auc_score, roc_curve)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, label_binarize
from sklearn.svm import SVC
from sklearn.utils.class_weight import compute_sample_weight
from xgboost import XGBClassifier

from config import CLASS_SHORT, FEAT_DIR, FIG_DIR, MODEL_DIR, SEED, TAB_DIR, TEST_SIZE

sns.set_theme(style="whitegrid")
N_JOBS = 4

d = np.load(FEAT_DIR / "features.npz", allow_pickle=True)
X_deep, X_col, y, ids = d["deep"], d["colour"], d["labels"], d["image_ids"]

idx_tr, idx_te = train_test_split(np.arange(len(y)), test_size=TEST_SIZE,
                                  stratify=y, random_state=SEED)
pd.DataFrame({"image_id": ids, "label": y,
              "split": np.where(np.isin(np.arange(len(y)), idx_te), "test", "train")}
             ).to_csv(TAB_DIR / "train_test_split.csv", index=False)

split_tab = pd.DataFrame({
    "Class": CLASS_SHORT,
    "Train": np.bincount(y[idx_tr], minlength=5),
    "Test": np.bincount(y[idx_te], minlength=5),
})
split_tab.loc[len(split_tab)] = ["Total", split_tab["Train"].sum(), split_tab["Test"].sum()]
split_tab.to_csv(TAB_DIR / "split_counts.csv", index=False)
print(split_tab)

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)

# name -> (feature set, pipeline, param grid, needs sample_weight)
experiments = {
    "Colour + Logistic Regression": ("colour", Pipeline([
        ("scale", StandardScaler()),
        ("clf", LogisticRegression(max_iter=3000, class_weight="balanced"))]),
        {"clf__C": [0.1, 1, 10]}, False),
    "Colour + Random Forest": ("colour", Pipeline([
        ("clf", RandomForestClassifier(n_estimators=300, class_weight="balanced_subsample",
                                       random_state=SEED, n_jobs=1))]),
        {"clf__max_depth": [None, 20], "clf__min_samples_leaf": [1, 5]}, False),
    "CNN + Logistic Regression": ("deep", Pipeline([
        ("scale", StandardScaler()),
        ("clf", LogisticRegression(max_iter=3000, class_weight="balanced"))]),
        {"clf__C": [0.0001, 0.0003, 0.001, 0.01]}, False),
    "CNN + KNN": ("deep", Pipeline([
        ("scale", StandardScaler()), ("pca", PCA(n_components=128, random_state=SEED)),
        ("clf", KNeighborsClassifier())]),
        {"clf__n_neighbors": [1, 3, 5, 15, 31], "clf__weights": ["uniform", "distance"]}, False),
    "CNN + SVM (RBF)": ("deep", Pipeline([
        ("scale", StandardScaler()), ("pca", PCA(n_components=256, random_state=SEED)),
        ("clf", SVC(kernel="rbf", class_weight="balanced", probability=False, random_state=SEED))]),
        {"clf__C": [1, 5, 10]}, False),
    "CNN + Random Forest": ("deep", Pipeline([
        ("clf", RandomForestClassifier(n_estimators=400, class_weight="balanced_subsample",
                                       max_features="sqrt", random_state=SEED, n_jobs=1))]),
        {"clf__max_depth": [None, 25], "clf__min_samples_leaf": [1, 3]}, False),
    "CNN + XGBoost": ("deep", Pipeline([
        ("pca", PCA(n_components=256, random_state=SEED)),
        ("clf", XGBClassifier(n_estimators=400, learning_rate=0.1, tree_method="hist",
                              subsample=0.8, colsample_bytree=0.8, eval_metric="mlogloss",
                              random_state=SEED, n_jobs=2))]),
        {"clf__max_depth": [4, 6], "clf__min_child_weight": [1, 5]}, True),
}

tuning_rows, cv_rows, test_rows, perclass_rows = [], [], [], []
probas, preds, fitted = {}, {}, {}
Y_te_bin = label_binarize(y[idx_te], classes=range(5))

CACHE_DIR = FEAT_DIR.parent / "cache"
CACHE_DIR.mkdir(exist_ok=True)


def run_search(name, feat, pipe, grid, use_sw):
    """Grid search one model; results are cached so an interrupted run can resume."""
    cache = CACHE_DIR / (name.replace(" ", "_").replace("+", "").replace("(", "").replace(")", "") + ".joblib")
    if cache.exists():
        print(f"[cached] {name}", flush=True)
        return joblib.load(cache)
    X = X_deep if feat == "deep" else X_col
    Xtr, ytr = X[idx_tr], y[idx_tr]
    fit_params = {"clf__sample_weight": compute_sample_weight("balanced", ytr)} if use_sw else {}
    print(f"[start] {name}", flush=True)
    t0 = time.time()
    gs = GridSearchCV(pipe, grid, scoring={"f1_macro": "f1_macro", "accuracy": "accuracy"},
                      refit="f1_macro", cv=cv, n_jobs=N_JOBS, return_train_score=False, verbose=1)
    gs.fit(Xtr, ytr, **fit_params)
    model = gs.best_estimator_
    if isinstance(model.named_steps["clf"], SVC):
        # Probabilities (needed for ROC-AUC) are only fitted for the chosen SVM, as
        # Platt scaling multiplies training time by ~5 during the grid search.
        model.set_params(clf__probability=True).fit(Xtr, ytr)
    out = {"cv_results": gs.cv_results_, "best_index": gs.best_index_, "best_params": gs.best_params_,
           "best_score": gs.best_score_, "model": model, "minutes": (time.time() - t0) / 60}
    joblib.dump(out, cache)
    return out


for name, (feat, pipe, grid, use_sw) in experiments.items():
    X = X_deep if feat == "deep" else X_col
    Xte, yte = X[idx_te], y[idx_te]
    r_ = run_search(name, feat, pipe, grid, use_sw)
    mins = r_["minutes"]
    print(f"\n== {name}: best {r_['best_params']}  CV macro-F1 {r_['best_score']:.4f}  ({mins:.1f} min)", flush=True)

    res = pd.DataFrame(r_["cv_results"])
    for _, r in res.iterrows():
        tuning_rows.append({"Model": name,
                            "Hyper-parameters": ", ".join(f"{k.split('__')[1]}={v}" for k, v in r["params"].items()),
                            "CV macro-F1 (mean)": r["mean_test_f1_macro"],
                            "CV macro-F1 (sd)": r["std_test_f1_macro"],
                            "CV accuracy (mean)": r["mean_test_accuracy"],
                            "Selected": r["rank_test_f1_macro"] == 1})
    best_i = r_["best_index"]
    for k in range(5):
        cv_rows.append({"Model": name, "Fold": k + 1,
                        "Macro-F1": res.loc[best_i, f"split{k}_test_f1_macro"],
                        "Accuracy": res.loc[best_i, f"split{k}_test_accuracy"]})

    model = r_["model"]
    p = model.predict_proba(Xte)
    yp = p.argmax(1)
    probas[name], preds[name], fitted[name] = p, yp, model
    test_rows.append({
        "Model": name, "Features": "EfficientNet-B0 (1280)" if feat == "deep" else "Colour (54)",
        "Best hyper-parameters": ", ".join(f"{k.split('__')[1]}={v}" for k, v in r_["best_params"].items()),
        "CV macro-F1": r_["best_score"], "Test accuracy": accuracy_score(yte, yp),
        "Test balanced accuracy": balanced_accuracy_score(yte, yp),
        "Test macro-F1": f1_score(yte, yp, average="macro"),
        "Test ROC-AUC (macro OvR)": roc_auc_score(Y_te_bin, p, average="macro", multi_class="ovr"),
        "Tuning time (min)": mins,
    })
    rep = classification_report(yte, yp, target_names=CLASS_SHORT, output_dict=True)
    for c in CLASS_SHORT:
        perclass_rows.append({"Model": name, "Class": c, "Precision": rep[c]["precision"],
                              "Recall": rep[c]["recall"], "F1": rep[c]["f1-score"]})
    pd.DataFrame(test_rows).round(4).to_csv(TAB_DIR / "test_results.csv", index=False)  # save progress

tuning = pd.DataFrame(tuning_rows).round(4)
tuning.to_csv(TAB_DIR / "hyperparameter_tuning.csv", index=False)
cvdf = pd.DataFrame(cv_rows).round(4)
cvdf.to_csv(TAB_DIR / "cv_folds.csv", index=False)
cv_summary = cvdf.groupby("Model")[["Macro-F1", "Accuracy"]].agg(["mean", "std"]).round(4)
cv_summary.to_csv(TAB_DIR / "cv_summary.csv")
test = pd.DataFrame(test_rows).round(4).sort_values("Test macro-F1", ascending=False)
test.to_csv(TAB_DIR / "test_results.csv", index=False)
perclass = pd.DataFrame(perclass_rows).round(4)
perclass.to_csv(TAB_DIR / "per_class_metrics.csv", index=False)
print("\n", test.to_string(index=False))

best_name = test.iloc[0]["Model"]
joblib.dump({"model": fitted[best_name], "name": best_name, "classes": CLASS_SHORT},
            MODEL_DIR / "best_classical_model.joblib")
for name, m in fitted.items():
    joblib.dump(m, MODEL_DIR / f"{name.replace(' ', '_').replace('+', '').replace('(', '').replace(')', '')}.joblib")
json.dump({"best_model": best_name, "test_metrics": test.iloc[0].to_dict()},
          open(MODEL_DIR / "best_classical_model.json", "w"), indent=2, default=str)

# ---------------- Figures ----------------
yte = y[idx_te]
order = test["Model"].tolist()

# Model comparison
fig, ax = plt.subplots(figsize=(10, 5))
m = test.melt(id_vars="Model", value_vars=["Test accuracy", "Test macro-F1", "Test balanced accuracy"],
              var_name="Metric", value_name="Score")
sns.barplot(data=m, y="Model", x="Score", hue="Metric", order=order, ax=ax, palette="Set2")
ax.set_xlim(0, 1); ax.set_title("Model comparison on the held-out test set"); ax.set_ylabel("")
fig.tight_layout(); fig.savefig(FIG_DIR / "10_model_comparison.png", dpi=200); plt.close(fig)

# CV boxplot
fig, ax = plt.subplots(figsize=(10, 5))
sns.boxplot(data=cvdf, y="Model", x="Macro-F1", order=order, ax=ax, color="#9ecae1")
sns.stripplot(data=cvdf, y="Model", x="Macro-F1", order=order, ax=ax, color="k", size=4)
ax.set_title("5-fold cross-validation macro-F1 (best hyper-parameters)"); ax.set_ylabel("")
fig.tight_layout(); fig.savefig(FIG_DIR / "11_cv_boxplot.png", dpi=200); plt.close(fig)

# Confusion matrices (normalised by true class)
n = len(order)
cols = 4
rows_ = int(np.ceil(n / cols))
fig, axes = plt.subplots(rows_, cols, figsize=(cols * 4.2, rows_ * 3.9))
for ax, name in zip(axes.flat, order):
    cm = confusion_matrix(yte, preds[name], normalize="true")
    sns.heatmap(cm, annot=True, fmt=".2f", cmap="Blues", vmin=0, vmax=1, cbar=False,
                xticklabels=CLASS_SHORT, yticklabels=CLASS_SHORT, ax=ax)
    ax.set_title(name, fontsize=10); ax.set_xlabel("Predicted"); ax.set_ylabel("True")
for ax in list(axes.flat)[n:]:
    ax.axis("off")
fig.tight_layout(); fig.savefig(FIG_DIR / "12_confusion_matrices.png", dpi=200); plt.close(fig)

# Best model: confusion matrix with counts
fig, ax = plt.subplots(figsize=(6, 5))
sns.heatmap(confusion_matrix(yte, preds[best_name]), annot=True, fmt="d", cmap="Blues",
            xticklabels=CLASS_SHORT, yticklabels=CLASS_SHORT, ax=ax)
ax.set_title(f"Confusion matrix - {best_name}"); ax.set_xlabel("Predicted"); ax.set_ylabel("True")
fig.tight_layout(); fig.savefig(FIG_DIR / "13_best_confusion_matrix.png", dpi=200); plt.close(fig)

# ROC curves for best model (one-vs-rest)
fig, ax = plt.subplots(figsize=(6.5, 5.5))
for k, c in enumerate(CLASS_SHORT):
    fpr, tpr, _ = roc_curve(Y_te_bin[:, k], probas[best_name][:, k])
    ax.plot(fpr, tpr, label=f"{c} (AUC = {auc(fpr, tpr):.3f})")
ax.plot([0, 1], [0, 1], "k--", lw=1)
ax.set_xlabel("False positive rate"); ax.set_ylabel("True positive rate")
ax.set_title(f"ROC curves (one-vs-rest) - {best_name}"); ax.legend(loc="lower right")
fig.tight_layout(); fig.savefig(FIG_DIR / "14_best_roc_curves.png", dpi=200); plt.close(fig)

# Per-class F1 heatmap across models
pv = perclass.pivot(index="Model", columns="Class", values="F1").reindex(order)[CLASS_SHORT]
fig, ax = plt.subplots(figsize=(8, 5))
sns.heatmap(pv, annot=True, fmt=".2f", cmap="YlGn", vmin=0, vmax=1, ax=ax)
ax.set_title("Per-class F1 score on the test set"); ax.set_ylabel("")
fig.tight_layout(); fig.savefig(FIG_DIR / "15_per_class_f1.png", dpi=200); plt.close(fig)

# PCA explained variance + 2-D projections of the deep features
pca = PCA(n_components=256, random_state=SEED).fit(StandardScaler().fit_transform(X_deep[idx_tr]))
fig, ax = plt.subplots(figsize=(6.5, 4))
ax.plot(np.arange(1, 257), np.cumsum(pca.explained_variance_ratio_))
ax.axhline(0.9, ls="--", c="grey"); ax.set_xlabel("Number of principal components")
ax.set_ylabel("Cumulative explained variance"); ax.set_title("PCA of EfficientNet features")
fig.tight_layout(); fig.savefig(FIG_DIR / "05_pca_explained_variance.png", dpi=200); plt.close(fig)

rng = np.random.default_rng(SEED)
sub = rng.choice(len(y), 4000, replace=False)
Z = StandardScaler().fit_transform(X_deep[sub])
emb = TSNE(n_components=2, perplexity=40, random_state=SEED, init="pca").fit_transform(
    PCA(50, random_state=SEED).fit_transform(Z))
fig, ax = plt.subplots(figsize=(7, 6))
sns.scatterplot(x=emb[:, 0], y=emb[:, 1], hue=[CLASS_SHORT[i] for i in y[sub]],
                hue_order=CLASS_SHORT, palette="Set2", s=8, linewidth=0, ax=ax)
ax.set_title("t-SNE of EfficientNet features (4,000 random images)")
ax.set_xticks([]); ax.set_yticks([])
fig.tight_layout(); fig.savefig(FIG_DIR / "06_tsne_features.png", dpi=200); plt.close(fig)

print("\nBest classical model:", best_name)
print("Done. Tables in", TAB_DIR, "| Figures in", FIG_DIR)
