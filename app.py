"""CassavaScan - interactive dashboard for the cassava leaf disease ML project.

Run:  .\\.venv\\Scripts\\python.exe -m streamlit run app.py
"""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import torch
from PIL import Image
from sklearn.metrics import confusion_matrix
from torchvision import models, transforms

ROOT = Path(__file__).parent
TAB = ROOT / "outputs" / "tables"
FIG = ROOT / "outputs" / "figures"
MOD = ROOT / "models"
FEAT = ROOT / "outputs" / "features" / "features.npz"

CLASSES = ["CBB", "CBSD", "CGM", "CMD", "Healthy"]
FULL = {
    "CBB": "Cassava Bacterial Blight",
    "CBSD": "Cassava Brown Streak Disease",
    "CGM": "Cassava Green Mottle",
    "CMD": "Cassava Mosaic Disease",
    "Healthy": "Healthy leaf",
}
COLORS = dict(zip(CLASSES, ["#66c2a5", "#8da0cb", "#e78ac3", "#fc8d62", "#a6d854"]))
ADVICE = {
    "CBB": "Bacterial disease spread by infected cuttings, rain splash and tools. Remove and burn infected "
           "plants, use clean cuttings from healthy fields, and disinfect tools.",
    "CBSD": "Virus spread by whiteflies and infected cuttings; it rots the roots, so yield loss can be hidden. "
            "Uproot infected plants, plant certified CBSD-tolerant varieties, and report to the local agronomist.",
    "CGM": "Mite-transmitted (green mite) damage causing mottled, yellow-speckled leaves. Plant early in the rains, "
           "use tolerant varieties; biological control with predatory mites is effective.",
    "CMD": "Virus spread by whiteflies and infected cuttings; the most common cassava disease in East Africa. "
           "Rogue (remove) infected plants early and use certified CMD-resistant varieties.",
    "Healthy": "No disease detected. Keep monitoring the field regularly, especially during whitefly peaks.",
}

st.set_page_config(page_title="CassavaScan", page_icon="🌿", layout="wide")
st.markdown("""
<style>
.block-container {padding-top: 1.6rem;}
div[data-testid="stMetric"] {background: rgba(102,194,165,0.10); border-radius: 12px; padding: 10px 14px;
    border: 1px solid rgba(102,194,165,0.35);}
.small-note {font-size: 0.85rem; opacity: 0.75;}
</style>""", unsafe_allow_html=True)


# ------------------------------------------------------------------ loaders
@st.cache_data
def load_csv(name):
    p = TAB / name
    return pd.read_csv(p) if p.exists() else None


@st.cache_resource
def load_backbone():
    net = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.IMAGENET1K_V1)
    net.classifier = torch.nn.Identity()
    return net.eval()


@st.cache_resource
def load_ood():
    p = MOD / "ood_detector.joblib"
    return joblib.load(p) if p.exists() else None


def ood_score(feats, det):
    """Cosine distance to the k-th nearest training image (deep k-NN OOD detector)."""
    f = feats / np.linalg.norm(feats, axis=1, keepdims=True)
    sims = f @ det["bank"].T.astype(np.float32)
    return float(1 - np.sort(sims, 1)[0, -det["k"]])


@st.cache_resource
def load_classical():
    p = MOD / "best_classical_model.joblib"
    return joblib.load(p) if p.exists() else None


@st.cache_resource
def load_finetuned():
    p = MOD / "cnn_effnet_b0.pt"
    if not p.exists():
        return None
    net = models.efficientnet_b0(weights=None)
    net.classifier = torch.nn.Sequential(torch.nn.Dropout(0.3), torch.nn.Linear(1280, 5))
    net.load_state_dict(torch.load(p, map_location="cpu"))
    return net.eval()


@st.cache_data
def load_test_predictions():
    """Test-set predictions of every classical model (recomputed from cached features)."""
    tp = load_csv("test_predictions.csv")  # written by scripts/04_save_test_predictions.py
    if tp is None:
        return None
    out = {"y": tp["label"].to_numpy()}
    for c in tp.columns[2:]:
        out[c] = tp[c].to_numpy()
    cnn = MOD / "cnn_test_predictions.csv"
    if cnn.exists():
        c = pd.read_csv(cnn)
        out["Fine-tuned EfficientNet-B0"] = c[[f"p{k}" for k in range(5)]].to_numpy().argmax(1)
    return out


MEAN, STD = (0.485, 0.456, 0.406), (0.229, 0.224, 0.225)
tf_feat = transforms.Compose([transforms.Resize((240, 320)), transforms.ToTensor(), transforms.Normalize(MEAN, STD)])
tf_cnn = transforms.Compose([transforms.Resize((384, 384)), transforms.ToTensor(), transforms.Normalize(MEAN, STD)])


def gradcam(net, x, cls):
    """Grad-CAM on the last convolutional block of EfficientNet-B0."""
    acts, grads = {}, {}
    layer = net.features[-1]
    h1 = layer.register_forward_hook(lambda m, i, o: acts.__setitem__("a", o))
    h2 = layer.register_full_backward_hook(lambda m, gi, go: grads.__setitem__("g", go[0]))
    net.zero_grad()
    out = net(x)
    out[0, cls].backward()
    h1.remove(); h2.remove()
    w = grads["g"].mean(dim=(2, 3), keepdim=True)
    cam = torch.relu((w * acts["a"]).sum(1))[0].detach().numpy()
    return cam / (cam.max() + 1e-8)


def overlay(img, cam):
    import matplotlib.cm as cm
    heat = Image.fromarray((cm.jet(cam)[..., :3] * 255).astype(np.uint8)).resize(img.size, Image.BILINEAR)
    return Image.blend(img.convert("RGB"), heat, 0.40)


# ------------------------------------------------------------------ sidebar
st.sidebar.title("🌿 CassavaScan")
st.sidebar.caption("Machine-learning detection of cassava leaf diseases")
page = st.sidebar.radio("Navigate", ["🏠 Overview", "🔍 Diagnose a leaf", "📊 Data exploration",
                                     "🤖 Model comparison", "🧪 Error analysis", "ℹ️ About & limitations"])
st.sidebar.markdown("---")
st.sidebar.markdown('<p class="small-note">Data: Kaggle Cassava Leaf Disease Classification '
                    '(Makerere AI Lab, Uganda). 21,397 labelled field photos.</p>', unsafe_allow_html=True)

dist = load_csv("class_distribution.csv")
test = load_csv("test_results.csv")
perclass = load_csv("per_class_metrics.csv")
cvf = load_csv("cv_folds.csv")
tuning = load_csv("hyperparameter_tuning.csv")
cnn_metrics = json.load(open(MOD / "cnn_test_metrics.json")) if (MOD / "cnn_test_metrics.json").exists() else None


def all_results():
    t = test.copy() if test is not None else pd.DataFrame()
    if cnn_metrics:
        t = pd.concat([t, pd.DataFrame([{
            "Model": "Fine-tuned EfficientNet-B0", "Features": "End-to-end CNN (384x384)",
            "Best hyper-parameters": f"epochs={cnn_metrics['epochs']}, lr=3e-4, label smoothing=0.1",
            "Test accuracy": cnn_metrics["test_accuracy"],
            "Test balanced accuracy": cnn_metrics["test_balanced_accuracy"],
            "Test macro-F1": cnn_metrics["test_macro_f1"],
            "Test ROC-AUC (macro OvR)": cnn_metrics["test_roc_auc_macro_ovr"]}])], ignore_index=True)
    return t.sort_values("Test macro-F1", ascending=False) if len(t) else t


# ------------------------------------------------------------------ pages
if page == "🏠 Overview":
    st.title("Detecting cassava leaf diseases from smartphone photos")
    st.markdown(
        "Cassava is a staple food for millions of households in Rwanda and East Africa, but viral and bacterial "
        "diseases, especially **Cassava Mosaic Disease** and **Cassava Brown Streak Disease**, can destroy a large "
        "share of the harvest. Expert diagnosis is slow and scarce in rural areas. This project trains machine-learning "
        "models that recognise **4 diseases + healthy leaves** from an ordinary phone photo.")
    res = all_results()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Labelled images", "21,397")
    c2.metric("Classes", "5")
    c3.metric("Models compared", len(res) if len(res) else "-")
    if len(res):
        best = res.iloc[0]
        c4.metric("Best test macro-F1", f"{best['Test macro-F1']:.3f}", help=best["Model"])
    st.markdown("### Machine-learning pipeline")
    st.graphviz_chart("""
    digraph { rankdir=LR; node [shape=box, style="rounded,filled", fillcolor="#eaf6f1", color="#66c2a5", fontname="Helvetica"];
      A [label="21,397 leaf photos\\n(Kaggle)"]; B [label="EDA & cleaning\\n(no missing / corrupt / duplicates)"];
      C [label="Feature engineering\\ncolour histograms (54)\\nEfficientNet-B0 (1,280)"];
      D [label="Stratified 80/20 split\\n5-fold CV grid search"];
      E [label="7 classical models\\n+ fine-tuned CNN"]; F [label="Test-set evaluation\\nmacro-F1, ROC-AUC"]; G [label="CassavaScan\\ndashboard"];
      A->B->C->D->E->F->G; }""")
    if len(res):
        st.markdown("### Headline results (held-out test set, 4,280 images)")
        fig = px.bar(res, x="Test macro-F1", y="Model", orientation="h", text_auto=".3f",
                     color="Test macro-F1", color_continuous_scale="Greens", range_x=[0, 1])
        fig.update_layout(yaxis={"categoryorder": "total ascending"}, height=380, coloraxis_showscale=False,
                          margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig, use_container_width=True)

elif page == "🔍 Diagnose a leaf":
    st.title("Diagnose a cassava leaf")
    st.caption("Upload a clear photo of a cassava leaf. The result is a screening suggestion, not a diagnosis.")
    clf_bundle, ft = load_classical(), load_finetuned()
    options = []
    if ft is not None:
        options.append("Fine-tuned EfficientNet-B0 (best)")
    if clf_bundle is not None:
        options.append(f"Classical: {clf_bundle['name']}")
    if not options:
        st.warning("No trained model found in models/. Run scripts/03_train_models.py first.")
        st.stop()
    choice = st.radio("Model", options, horizontal=True)
    up = st.file_uploader("Leaf photo", type=["jpg", "jpeg", "png"])
    ex_dir = ROOT / "examples"
    examples = sorted(ex_dir.glob("*.jpg")) if ex_dir.exists() else []
    ex = None
    if examples and not up:
        names = ["(none)"] + [f"{e.name.split('_')[0]} - test image {e.stem.split('_')[1]}" for e in examples]
        pick = st.selectbox("...or try a photo from the held-out test set (true label shown)", names)
        if pick != "(none)":
            ex = examples[names.index(pick) - 1]
    if up or ex:
        img = Image.open(up or ex).convert("RGB")
        with torch.no_grad():
            f = load_backbone()(tf_feat(img).unsqueeze(0)).numpy()
        det = load_ood()
        if det is not None:
            s = ood_score(f, det)
            if s > det["threshold"]:
                c1, c2 = st.columns([1, 1])
                c1.image(img, use_container_width=True)
                with c2:
                    st.error("**This does not look like a cassava leaf.**")
                    st.write("CassavaScan only recognises cassava leaves, so no diagnosis is given. "
                             "Upload a close, well-lit photo of a single cassava leaf.")
                    st.caption(f"Out-of-distribution score {s:.2f} (cassava photos score below "
                               f"{det['threshold']:.2f}). The photo is compared with 5,000 training leaves "
                               "using EfficientNet-B0 features; see the About page.")
                st.stop()
        if choice.startswith("Fine-tuned"):
            x = tf_cnn(img).unsqueeze(0)
            with torch.no_grad():
                prob = ft(x).softmax(1)[0].numpy()
        else:
            prob = clf_bundle["model"].predict_proba(f)[0]
        k = int(prob.argmax())
        left, right = st.columns([1, 1])
        with left:
            if choice.startswith("Fine-tuned"):
                show_cam = st.toggle("Show Grad-CAM heatmap (where the model looked)", value=True)
                if show_cam:
                    cam = gradcam(ft, tf_cnn(img).unsqueeze(0).requires_grad_(True), k)
                    st.image(overlay(img, cam), use_container_width=True,
                             caption="Red = regions that most influenced the prediction")
                else:
                    st.image(img, use_container_width=True)
            else:
                st.image(img, use_container_width=True)
        with right:
            conf = prob[k]
            st.markdown(f"## {FULL[CLASSES[k]]}")
            st.progress(float(conf), text=f"Confidence {conf:.1%}")
            if conf < 0.5:
                st.warning("Low confidence: retake the photo closer to a single leaf in good daylight.")
            fig = go.Figure(go.Bar(x=prob, y=[FULL[c] for c in CLASSES], orientation="h",
                                   marker_color=[COLORS[c] for c in CLASSES], text=[f"{p:.1%}" for p in prob],
                                   textposition="auto"))
            fig.update_layout(height=260, margin=dict(l=0, r=0, t=10, b=0), xaxis=dict(range=[0, 1]))
            st.plotly_chart(fig, use_container_width=True)
            st.info(f"**What to do:** {ADVICE[CLASSES[k]]}")

elif page == "📊 Data exploration":
    st.title("Exploratory data analysis")
    if dist is not None:
        d = dist.rename(columns={"class": "Class"})
        c1, c2 = st.columns([1.2, 1])
        fig = px.bar(d, x="Class", y="Images", color="Class", color_discrete_map=COLORS, text="Share (%)")
        fig.update_traces(texttemplate="%{text}%")
        fig.update_layout(showlegend=False, height=360, title="Class distribution (imbalance 12:1)")
        c1.plotly_chart(fig, use_container_width=True)
        c2.dataframe(d, hide_index=True, use_container_width=True)
        c2.markdown("CMD dominates (61.5%). A model that always predicts CMD would reach 61.5% accuracy, "
                    "so **macro-F1** is used as the main metric.")
    summ = load_csv("dataset_summary.csv")
    if summ is not None:
        with st.expander("Dataset summary and data-quality checks", expanded=False):
            st.dataframe(summ, hide_index=True, use_container_width=True)
    if (FIG / "02_sample_images.png").exists():
        st.markdown("### Example images")
        st.image(str(FIG / "02_sample_images.png"), use_container_width=True)
    stats = load_csv("image_stats.csv")
    if stats is not None:
        st.markdown("### Colour characteristics by class")
        feat = st.selectbox("Feature", ["greenness", "brightness", "saturation", "mean_R", "mean_G", "mean_B"])
        fig = px.box(stats, x="cls", y=feat, color="cls", color_discrete_map=COLORS,
                     category_orders={"cls": CLASSES}, points=False)
        fig.update_layout(showlegend=False, height=380, xaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
        st.caption("The distributions overlap strongly: simple colour statistics cannot separate the diseases, "
                   "which motivates learned (CNN) features.")
    if (FIG / "06_tsne_features.png").exists():
        c1, c2 = st.columns(2)
        c1.image(str(FIG / "06_tsne_features.png"), caption="t-SNE of EfficientNet features", use_container_width=True)
        c2.image(str(FIG / "05_pca_explained_variance.png"), caption="PCA of EfficientNet features",
                 use_container_width=True)

elif page == "🤖 Model comparison":
    st.title("Model comparison")
    res = all_results()
    if not len(res):
        st.warning("Run scripts/03_train_models.py to produce results.")
        st.stop()
    cols = ["Model", "Features", "Best hyper-parameters", "CV macro-F1", "Test accuracy",
            "Test balanced accuracy", "Test macro-F1", "Test ROC-AUC (macro OvR)"]
    show = res[[c for c in cols if c in res.columns]]
    st.dataframe(show.style.format({c: "{:.3f}" for c in show.columns if pd.api.types.is_numeric_dtype(show[c])})
                 .background_gradient(subset=["Test macro-F1"], cmap="Greens"),
                 hide_index=True, use_container_width=True)
    metric = st.selectbox("Metric", ["Test macro-F1", "Test accuracy", "Test balanced accuracy", "Test ROC-AUC (macro OvR)"])
    fig = px.bar(res, x=metric, y="Model", orientation="h", text_auto=".3f", color=metric,
                 color_continuous_scale="Greens", range_color=[0.2, 1])
    fig.update_layout(showlegend=False, coloraxis_showscale=False, height=400,
                      yaxis={"categoryorder": "total ascending", "title": ""}, xaxis=dict(range=[0, 1]))
    st.plotly_chart(fig, use_container_width=True)

    tab1, tab2 = st.tabs(["Cross-validation", "Per-class F1"])
    c1, c2 = tab1, tab2
    if cvf is not None:
        fig = px.box(cvf, x="Macro-F1", y="Model", points="all", title="5-fold cross-validation (training set)")
        fig.update_layout(height=420)
        c1.plotly_chart(fig, use_container_width=True)
    if perclass is not None:
        pv = perclass.pivot(index="Model", columns="Class", values="F1")[CLASSES].reindex(res["Model"]).dropna()
        fig = px.imshow(pv, text_auto=".2f", color_continuous_scale="YlGn", zmin=0, zmax=1,
                        title="Per-class F1 on the test set", aspect="auto")
        fig.update_layout(height=420)
        c2.plotly_chart(fig, use_container_width=True)
    if tuning is not None:
        with st.expander("Hyper-parameter tuning results (GridSearchCV, 5-fold)"):
            m = st.selectbox("Model", tuning["Model"].unique())
            st.dataframe(tuning[tuning["Model"] == m], hide_index=True, use_container_width=True)
    if (FIG / "14_best_roc_curves.png").exists():
        with st.expander("ROC curves of the best classical model"):
            st.image(str(FIG / "14_best_roc_curves.png"))

elif page == "🧪 Error analysis":
    st.title("Where do the models make mistakes?")
    preds = load_test_predictions()
    if not preds:
        st.warning("Test predictions not available yet.")
        st.stop()
    names = [k for k in preds if k != "y"]
    best = all_results()["Model"].iloc[0] if test is not None else names[0]
    m = st.selectbox("Model", names, index=names.index(best) if best in names else 0)
    norm = st.toggle("Normalise by true class (recall)", value=True)
    cm = confusion_matrix(preds["y"], preds[m], normalize="true" if norm else None)
    fig = px.imshow(cm, x=CLASSES, y=CLASSES, text_auto=".2f" if norm else "d", color_continuous_scale="Blues",
                    labels=dict(x="Predicted", y="True", color="Share" if norm else "Images"))
    fig.update_layout(height=480)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("Most errors are minority diseases being predicted as **CMD**, the majority class, and "
                "confusion between visually similar classes (CBB vs CBSD, CGM vs CMD). Kaggle also reports "
                "label noise in this dataset, which limits the maximum achievable accuracy.")

else:
    st.title("About & limitations")
    st.markdown("""
**Problem type:** supervised multi-class image classification (5 classes).

**Method.** Images were converted into numeric features using (a) 54 hand-crafted colour features and
(b) 1,280 deep features from EfficientNet-B0 pretrained on ImageNet (transfer learning). Seven classical models
(logistic regression, KNN, SVM, random forest, XGBoost) were tuned with 5-fold stratified grid search on an 80% training
split and evaluated once on a 20% held-out test set. An end-to-end fine-tuned EfficientNet-B0 was trained on a Kaggle GPU
on the same split for comparison.

**Limitations**
- Photos come from **Uganda**; performance on Rwandan fields, varieties and phones must be validated locally.
- Strong class imbalance (CMD = 61.5%) and known **label noise** limit accuracy on minority classes.
- Photos that are not cassava leaves are caught by an out-of-distribution check (deep k-nearest-neighbour distance to 5,000 training leaves): it accepted 98.9% of cassava test photos and rejected all 42 non-cassava test photos. Leaves of other plants may still pass, and some unusual cassava photos may be rejected.
- Predictions are screening suggestions; suspected cases should be confirmed by an agronomist (e.g. RAB extension staff).
""")
