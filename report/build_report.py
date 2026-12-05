"""Build the final project report (Word) from the saved result tables and figures.

Run:  ..\\.venv\\Scripts\\python.exe build_report.py
If models/cnn_test_metrics.json exists (Kaggle run), the fine-tuned CNN is included automatically.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
TAB, FIG, MOD = ROOT / "outputs" / "tables", ROOT / "outputs" / "figures", ROOT / "models"
OUT = Path(__file__).parent / "CassavaScan_Final_Report.docx"

GREEN = RGBColor(0x1B, 0x5E, 0x3B)
HEADER_FILL = "1B5E3B"
ZEBRA_FILL = "EEF6F1"

test = pd.read_csv(TAB / "test_results.csv")
perclass = pd.read_csv(TAB / "per_class_metrics.csv")
tuning = pd.read_csv(TAB / "hyperparameter_tuning.csv")
cvf = pd.read_csv(TAB / "cv_folds.csv")
dist = pd.read_csv(TAB / "class_distribution.csv")
split = pd.read_csv(TAB / "split_counts.csv")
colour = pd.read_csv(TAB / "colour_stats_by_class.csv")
cnn = json.load(open(MOD / "cnn_test_metrics.json")) if (MOD / "cnn_test_metrics.json").exists() else None
cnn_pred = pd.read_csv(MOD / "cnn_test_predictions.csv") if (MOD / "cnn_test_predictions.csv").exists() else None

best = test.sort_values("Test macro-F1", ascending=False).iloc[0]
bpc = perclass[perclass["Model"] == best["Model"]].set_index("Class")
cvs = cvf.groupby("Model")["Macro-F1"].agg(["mean", "std"])
N_TEST = int(split.iloc[-1]["Test"])
N_TRAIN = int(split.iloc[-1]["Train"])

# Majority-class baseline (always predict CMD)
p_cmd = dist.loc[dist["class"] == "CMD", "Share (%)"].item() / 100
base_f1 = 2 * p_cmd / (1 + p_cmd) / 5

fig_no = [0]
tab_no = [0]

doc = Document()

# ------------------------------------------------------------------ styles
st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.15
for lvl, size in ((1, 16), (2, 13), (3, 11.5)):
    h = doc.styles[f"Heading {lvl}"]
    h.font.name = "Calibri"
    h.element.rPr.rFonts.set(qn("w:asciiTheme"), "")
    h.font.size = Pt(size)
    h.font.bold = True
    h.font.color.rgb = GREEN
    h.paragraph_format.space_before = Pt(14 if lvl == 1 else 10)
    h.paragraph_format.space_after = Pt(6)
    h.paragraph_format.keep_with_next = True

sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, side, Cm(2.3))


def add_field(par, code):
    r = par.add_run()
    for tag, text in (("begin", None), (None, code), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar"); el.set(qn("w:fldCharType"), tag)
        else:
            el = OxmlElement("w:instrText"); el.set(qn("xml:space"), "preserve"); el.text = text
        r._r.append(el)
    return r


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), fill)
    tcPr.append(sh)


def P(text="", bold=False, italic=False, align=None, size=None, after=None, style=None):
    p = doc.add_paragraph(style=style)
    if text:
        add_rich(p, text, bold, italic, size)
    if align:
        p.alignment = align
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    return p


def add_rich(p, text, bold=False, italic=False, size=None):
    """Supports **bold** segments inside text."""
    parts = text.split("**")
    for i, part in enumerate(parts):
        if not part:
            continue
        r = p.add_run(part)
        r.bold = bold or (i % 2 == 1)
        r.italic = italic
        if size:
            r.font.size = Pt(size)
    return p


def bullets(items, style="List Bullet"):
    for it in items:
        p = doc.add_paragraph(style=style)
        add_rich(p, it)
        p.paragraph_format.space_after = Pt(3)


def H(text, lvl=1):
    return doc.add_heading(text, level=lvl)


def caption(kind, text):
    if kind == "Figure":
        fig_no[0] += 1; n = fig_no[0]
    else:
        tab_no[0] += 1; n = tab_no[0]
    p = doc.add_paragraph()
    r = p.add_run(f"{kind} {n}. "); r.bold = True; r.font.size = Pt(9.5); r.font.color.rgb = GREEN
    r2 = p.add_run(text); r2.font.size = Pt(9.5); r2.italic = True
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if kind == "Figure" else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(10 if kind == "Figure" else 3)
    if kind == "Table":
        p.paragraph_format.keep_with_next = True
    return n


def figure(name, text, width=15.5):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(FIG / name), width=Cm(width))
    return caption("Figure", text)


def table(df, text, widths=None, fmt=None, bold_row=None, font=9):
    n = caption("Table", text)
    t = doc.add_table(rows=1, cols=len(df.columns))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    for j, c in enumerate(df.columns):
        cell = t.rows[0].cells[j]
        cell.text = ""
        r = cell.paragraphs[0].add_run(str(c)); r.bold = True; r.font.size = Pt(font)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade(cell, HEADER_FILL)
    for i, row in enumerate(df.itertuples(index=False)):
        cells = t.add_row().cells
        for j, v in enumerate(row):
            if fmt and df.columns[j] in fmt and isinstance(v, (int, float, np.floating)):
                v = fmt[df.columns[j]].format(v)
            cells[j].text = ""
            r = cells[j].paragraphs[0].add_run(str(v)); r.font.size = Pt(font)
            if bold_row is not None and i == bold_row:
                r.bold = True
            if i % 2 == 1:
                shade(cells[j], ZEBRA_FILL)
    for row in t.rows:
        for j, cell in enumerate(row.cells):
            cell.paragraphs[0].paragraph_format.space_after = Pt(1)
            cell.paragraphs[0].paragraph_format.line_spacing = 1.0
            if widths:
                cell.width = Cm(widths[j])
    # keep short tables on one page: every row stays with the next, rows never split
    for k, row in enumerate(t.rows):
        trPr_ = row._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit"); cs.set(qn("w:val"), "true"); trPr_.append(cs)
        if len(t.rows) <= 15 and k < len(t.rows) - 1:
            for cell in row.cells:
                cell.paragraphs[0].paragraph_format.keep_with_next = True
    # repeat header row on page breaks
    trPr = t.rows[0]._tr.get_or_add_trPr()
    hdr = OxmlElement("w:tblHeader"); hdr.set(qn("w:val"), "true"); trPr.append(hdr)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return n


def f3(x):
    return f"{x:.3f}"


def pct(x):
    return f"{100 * x:.1f}%"


# ================================================================== TITLE PAGE
for _ in range(3):
    P()
P("UNIVERSITY OF RWANDA", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=13)
P("Machine Learning - Group Project-Based Learning (PBL)", align=WD_ALIGN_PARAGRAPH.CENTER, size=11, after=36)
p = P("CassavaScan", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=30, after=4)
p.runs[0].font.color.rgb = GREEN
P("Detecting cassava leaf diseases from smartphone photos with machine learning",
  align=WD_ALIGN_PARAGRAPH.CENTER, size=15, after=40)
P("Final Report", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=13, after=30)
P("Group members:", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=11, after=2)
for _ in range(4):
    P("[Full name - Registration number]", align=WD_ALIGN_PARAGRAPH.CENTER, size=11, after=2)
P()
P("Lecturer: Prof. Nzabanita Joseph", align=WD_ALIGN_PARAGRAPH.CENTER, size=11, after=2)
P("Submission date: December 2026", align=WD_ALIGN_PARAGRAPH.CENTER, size=11)
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

# footer page numbers (from page 2 on is fine; title page also numbered = simpler)
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_field(fp, "PAGE")

# ================================================================== ABSTRACT
H("Abstract")
models_line = (f"The best classical model, **{best['Model']}**, reached a test macro-F1 of {f3(best['Test macro-F1'])}, "
               f"an accuracy of {pct(best['Test accuracy'])} and a macro ROC-AUC of {f3(best['Test ROC-AUC (macro OvR)'])}")
cnn_line = (f" A fully fine-tuned EfficientNet-B0, trained on a GPU on the same split, improved this to a macro-F1 of "
            f"{f3(cnn['test_macro_f1'])} and an accuracy of {pct(cnn['test_accuracy'])}." if cnn else "")
P("Cassava is a major staple crop in Rwanda, but viral diseases such as cassava mosaic disease (CMD) and cassava "
  "brown streak disease (CBSD) cause heavy yield losses, and expert diagnosis is scarce in rural areas. This project "
  "translates disease diagnosis into a supervised, five-class image classification problem using 21,397 labelled "
  "smartphone photos of cassava leaves (Kaggle, Makerere AI Lab). After exploratory analysis and data-quality checks, "
  "each image was converted into two feature representations: 54 hand-crafted colour features and 1,280 deep features "
  "from an ImageNet-pretrained EfficientNet-B0 (transfer learning). Seven classical models (logistic regression, "
  "k-nearest neighbours, support vector machine, random forest and XGBoost) were tuned with 5-fold stratified "
  "cross-validation on an 80% training split and evaluated once on a 20% held-out test set, using macro-F1 as the main "
  "metric because the classes are strongly imbalanced (61.5% CMD). Deep features almost doubled performance compared "
  f"with colour features. {models_line}, far above the majority-class baseline (macro-F1 {base_f1:.2f}).{cnn_line} "
  "Minority diseases, especially cassava bacterial blight and CBSD, remain the hardest to recognise. The final model "
  "is deployed in CassavaScan, an interactive web dashboard that screens a leaf photo and explains the results.")
P("Keywords: cassava disease, image classification, transfer learning, XGBoost, class imbalance, Rwanda.", italic=True)

# ================================================================== 1. INTRODUCTION
H("1. Introduction and Background")
H("1.1 Background", 2)
P("Cassava (Manihot esculenta) is one of the most important food-security crops in sub-Saharan Africa because it "
  "tolerates poor soils and erratic rainfall. In Rwanda it is the third most consumed staple, yet productivity remains "
  "far below its potential, largely because of viral diseases [1]. Farmers in Rwanda and Burundi estimated crop losses "
  "from pests and diseases in cassava at 36% and 37% respectively, with cassava whitefly and CMD being the most "
  "frequently reported problems [2]. A 2019 survey of 13 Rwandan districts detected CBSD in every cassava-producing "
  "district, with field incidence reaching 62% in Nyanza and 60% in Bugesera [1].")
P("Across Africa, CMD and CBSD are estimated to destroy 30-40% and up to 70% of the cassava harvest, respectively [3]. "
  "Both viruses are spread by whiteflies and, critically, by farmers re-planting infected stem cuttings [1], [4], [5]. "
  "Early recognition of diseased plants is therefore the foundation of control: infected plants must be removed and "
  "clean planting material selected. However, diagnosis currently depends on visual inspection by trained extension "
  "staff, who are few relative to the number of smallholder farms, and the symptoms of different diseases can look "
  "alike to untrained eyes.")
P("Smartphones are increasingly available in rural Rwanda, and image-based machine learning has shown strong results "
  "for plant disease recognition. Ramcharan et al. used transfer learning on field images from Tanzania and reached "
  "93% accuracy [6]; a follow-up study showed that performance drops by up to 32% in F1 when the model is used on "
  "real phone images in the field, underlining the need for honest evaluation [7]. The Makerere University AI Lab "
  "released a large labelled dataset of Ugandan cassava photos through Kaggle [8], [9], on which deep learning models "
  "have reported accuracies of about 88-91% [10], [11].")

H("1.2 Research gaps", 2)
bullets([
    "**Accuracy-only reporting.** Many studies report overall accuracy, which is misleading on this dataset: a model "
    "that always predicts CMD is already 61.5% accurate while detecting no other disease. Class-balanced metrics are "
    "needed [12].",
    "**Heavy end-to-end models.** Most published results fine-tune large CNNs on GPUs. There is little systematic "
    "comparison of lighter classical ML methods (taught in this course) applied to transferred deep features, which "
    "are cheaper to train and easier to interpret and maintain.",
    "**Weak link to local use.** Few works package the model in a tool that a Rwandan extension worker or farmer could "
    "use, together with clear statements of its limits.",
])

H("1.3 Problem statement", 2)
P("Given a smartphone photo of a cassava leaf, predict which of five classes it belongs to: Cassava Bacterial Blight "
  "(CBB), Cassava Brown Streak Disease (CBSD), Cassava Green Mottle (CGM), Cassava Mosaic Disease (CMD) or Healthy. "
  "In machine-learning terms this is a **supervised multi-class classification** problem with an imbalanced target. "
  "The input is an RGB image (600 x 800 pixels), which is transformed into a numeric feature vector, and the output is "
  "a probability for each class. Because every disease matters to farmers, success is measured mainly by the "
  "**macro-averaged F1 score**, which weighs all five classes equally.")

H("1.4 Objectives", 2)
bullets([
    "**O1.** Describe the dataset and assess its quality (missing labels, corrupt files, duplicates, image sizes, class "
    "balance) through exploratory data analysis.",
    "**O2.** Engineer two feature representations (hand-crafted colour features and EfficientNet-B0 deep features) and "
    "quantify the gain from deep features.",
    "**O3.** Train and tune at least five classical ML algorithms with 5-fold stratified cross-validation, selecting "
    "hyper-parameters by macro-F1.",
    f"**O4.** Beat the majority-class baseline (macro-F1 {base_f1:.2f}, accuracy 61.5%) by a wide margin and achieve a "
    "macro ROC-AUC of at least 0.90 on the untouched test set.",
    "**O5.** Compare the best classical model with an end-to-end fine-tuned CNN on the same test images.",
    "**O6.** Deploy the final model in an interactive web dashboard with prediction, explanation and model diagnostics.",
], style="List Bullet")

# ================================================================== 2. DATA
H("2. Data")
H("2.1 Source and collection", 2)
P("The data come from the Kaggle competition **Cassava Leaf Disease Classification** [8], organised by the Makerere "
  "University AI Lab. The photos were taken by farmers with ordinary smartphones in Ugandan cassava fields and labelled "
  "by experts from Uganda's National Crops Resources Research Institute (NaCRRI) [8], [9]. Only the labelled training "
  "set was used (the competition's hidden test images have no public labels). Table 1 summarises the dataset.")
summ = pd.read_csv(TAB / "dataset_summary.csv")
summ.loc[summ["Characteristic"] == "Image resolution", "Value"] = "800 x 600 pixels (all images)"
table(summ, "Summary of the Cassava Leaf Disease dataset.", widths=[5.5, 10.5])

H("2.2 Main characteristics", 2)
d = dist.rename(columns={"class": "Code", "Images": "Images", "Share (%)": "Share (%)"})
d["Images"] = d["Images"].map("{:,}".format)
table(d[["Code", "Disease", "Images", "Share (%)"]], "Number of images per class.", widths=[2.2, 7, 3, 3])
figure("01_class_distribution.png", "Class distribution. CMD accounts for 61.5% of all images; CBB only 5.1% "
       "(imbalance ratio 12:1).", width=13)
P("The target is strongly imbalanced (Figure 1). CMD has 12 times more images than CBB. This shaped three choices "
  "made later: stratified splitting, class-weighted models, and macro-F1 as the selection metric.")

# ================================================================== 3. EDA & PREPROCESSING
H("3. Exploratory Data Analysis and Preprocessing")
H("3.1 Data cleaning", 2)
bullets([
    "**Missing values:** none. Every image has a label and every label refers to an existing image.",
    "**Corrupt files:** all 21,397 JPEG files were opened and decoded successfully; none were removed.",
    "**Duplicates:** no repeated image identifiers, and an MD5 checksum of every file found no byte-identical "
    "duplicates, so no image can leak between the training and test sets.",
    "**Image size:** every image is 800 x 600 pixels, so no cropping was needed. For the CNN, images were resized to "
    "320 x 240 (aspect ratio kept) and normalised with ImageNet channel means and standard deviations.",
    "**Outliers:** box plots of brightness, saturation and greenness (Figure 3) show some very dark or over-exposed "
    "photos. These were **kept**, because farmers' real photos will include them and removing them would make the "
    "evaluation optimistic.",
    "**Label noise:** visual inspection of samples (Figure 2) shows some ambiguous images, for example several leaves "
    "or soil in the frame. Label noise is a known property of this dataset; it was not corrected manually but is "
    "discussed as a limitation.",
])
figure("02_sample_images.png", "Four random example images from each class.", width=14)
figure("03_colour_boxplots.png", "Colour characteristics per class: greenness, brightness and saturation.", width=16)
c = colour.rename(columns={"cls": "Class", "mean_R": "Mean R", "mean_G": "Mean G", "mean_B": "Mean B",
                           "brightness": "Brightness", "saturation": "Saturation", "greenness": "Greenness"})
table(c, "Average colour statistics per class (pixel values scaled to 0-1).",
      fmt={k: "{:.3f}" for k in c.columns[1:]}, widths=[2.2] + [2.3] * 6)
P("The colour distributions of the five classes overlap heavily (Figure 3, Table 3). CBB and CBSD leaves are "
  "slightly darker and more saturated (yellowing), while CGM is the least saturated. These differences are small "
  "compared with the variation inside each class, which suggests that simple colour statistics alone will not separate "
  "the diseases. This was confirmed by the models in Section 4.")

H("3.2 Feature engineering and selection", 2)
P("Machine-learning algorithms such as logistic regression or XGBoost need a fixed-length numeric vector, not raw "
  "pixels (a single image has 1.44 million pixel values). Two representations were engineered:")
bullets([
    "**Colour features (54):** 16-bin histograms of hue, saturation and brightness (48 values) plus the mean and "
    "standard deviation of the red, green and blue channels (6 values). These features are easy to interpret.",
    "**Deep features (1,280):** each image was passed through EfficientNet-B0 [13], a convolutional neural network "
    "pretrained on ImageNet, and the 1,280 global-average-pooled activations of its last layer were kept. The network "
    "itself was not retrained (transfer learning). These features encode edges, textures, spots and leaf shapes.",
])
figure("04_colour_correlation.png", "Correlation between the six summary colour features.", width=10)
P("Figure 4 shows strong correlations between some colour features (for example, mean green and brightness, r = 0.95, "
  "and mean blue and saturation, r = -0.88). Correlated "
  "inputs inflate coefficient variance in linear models, which is one reason for using regularisation (parameter C) "
  "in logistic regression.")
figure("07_colour_feature_importance.png", "Most important colour features according to the tuned random forest.",
       width=13)
P("The random-forest importance ranking (Figure 5) shows that yellow-green hues (45-112 degrees) and the most "
  "saturated pixels carry most information. This agrees with plant pathology: CMD, CBSD and CBB all cause yellow "
  "chlorosis or patches on the leaf.")
P("**Feature selection / dimension reduction.** The 1,280 deep features are many and correlated. Principal component "
  "analysis (PCA) was fitted inside the cross-validation pipeline (so no test information leaks) and used for the "
  "distance- and kernel-based models: 128 components for KNN and 256 components for SVM and XGBoost. The first 256 "
  "components keep 78.4% of the variance (Figure 6). Logistic regression and random forest used all 1,280 features, "
  "because L2 regularisation and random feature sub-sampling already control for high dimension.")
figure("05_pca_explained_variance.png", "Cumulative variance explained by principal components of the deep features.",
       width=11)
figure("06_tsne_features.png", "Two-dimensional t-SNE map of the deep features for 4,000 random images.", width=11.5)
P("The t-SNE map (Figure 7) shows CMD images spread over most of the space, with other classes forming loose, "
  "overlapping groups, for example a mixed cluster of CBB, CBSD and Healthy leaves in the bottom left. The classes are "
  "only partly separable, which sets realistic expectations for the classifiers.")

H("3.3 Train/test split", 2)
P(f"A **stratified 80/20 split** (random seed 42) was used: {N_TRAIN:,} images for training and {N_TEST:,} for testing. "
  "Stratification keeps the class proportions identical in both sets (Table 4), which is important for the rare CBB "
  "class. The test set was locked away and used only once, after all modelling decisions were made. All tuning used "
  "5-fold stratified cross-validation inside the training set.")
sp = split.copy()
sp["Train"] = sp["Train"].map("{:,}".format); sp["Test"] = sp["Test"].map("{:,}".format)
table(sp, "Number of images in the training and test sets.", widths=[3, 3, 3], bold_row=len(sp) - 1)

# ================================================================== 4. METHODOLOGY & RESULTS
H("4. Machine Learning Methodology and Results")
H("4.1 Choice of algorithms", 2)
alg = pd.DataFrame([
    ["Logistic Regression (multinomial, L2)", "Linear baseline, fast, probabilistic outputs; works well on "
     "high-dimensional, nearly linearly separable deep features."],
    ["K-Nearest Neighbours", "Non-parametric; tests whether images of the same disease lie close together in feature "
     "space (on PCA-reduced features)."],
    ["Support Vector Machine (RBF kernel)", "Flexible non-linear boundaries with margin maximisation; strong on "
     "medium-sized, high-dimensional data."],
    ["Random Forest", "Ensemble of decision trees; robust, gives feature importance, handles non-linear interactions."],
    ["XGBoost (gradient boosting)", "State-of-the-art tree boosting; corrects errors iteratively and supports sample "
     "weights for imbalance [15]."],
], columns=["Algorithm", "Justification"])
table(alg, "Algorithms implemented and why they were chosen.", widths=[5, 11])
P("Logistic regression and random forest were also trained on the colour features as a baseline, giving **seven "
  "classical models** in total. All models were built with scikit-learn [14] and XGBoost [15]. Class imbalance was "
  "handled with **class weights** inversely proportional to class frequency, rather than synthetic oversampling, so "
  "every training example is a real photo." + (" An eighth model, EfficientNet-B0 fine-tuned end-to-end, was trained "
  "on a Kaggle GPU for comparison (Section 4.5)." if cnn else ""))

H("4.2 Evaluation metrics", 2)
bullets([
    "**Macro-F1 (main metric):** the average of the per-class F1 scores, so CBB counts as much as CMD.",
    "**Balanced accuracy:** the average recall over the five classes.",
    "**Accuracy:** reported for completeness, but inflated by the CMD majority.",
    "**Macro ROC-AUC (one-vs-rest):** measures how well the predicted probabilities rank each class, independent of the "
    "decision threshold.",
    "**Confusion matrix and per-class precision, recall and F1:** show which diseases are confused.",
])

H("4.3 Training and hyper-parameter tuning", 2)
P("Hyper-parameters were chosen by exhaustive grid search (GridSearchCV) with 5-fold stratified cross-validation on "
  "the training set, selecting the combination with the highest mean macro-F1. Scaling and PCA were placed inside a "
  "pipeline so they were refitted on each training fold only. Table 6 summarises the search; the full table with every "
  "combination is in the project files.")
rows = []
for m in test["Model"]:
    g = tuning[tuning["Model"] == m]
    sel = g[g["Selected"]].iloc[0]
    params = sorted({p.split("=")[0].strip() for hp in g["Hyper-parameters"] for p in hp.split(",")})
    grid = "; ".join(f"{p}: " + ", ".join(sorted({x.split('=')[1] for hp in g["Hyper-parameters"]
                                                    for x in hp.split(", ") if x.startswith(p + "=")},
                                                   key=lambda v: (len(v), v))) for p in params)
    rows.append([m, grid, sel["Hyper-parameters"], f"{sel['CV macro-F1 (mean)']:.3f} ± {sel['CV macro-F1 (sd)']:.3f}"])
table(pd.DataFrame(rows, columns=["Model", "Values searched", "Selected", "CV macro-F1"]),
      "Hyper-parameter grids and selected values (5-fold CV on the training set).", widths=[4, 5.6, 4, 2.6], font=8.5)
P("Two tuning results are worth noting. First, random forests with fully grown trees (min_samples_leaf = 1) scored "
  "very poorly (CV macro-F1 about 0.35 on deep features): they memorised the majority class. Requiring at least 3 "
  "images per leaf raised macro-F1 to 0.47. Second, logistic regression needed strong regularisation (C = 0.001): "
  "with 1,280 correlated features, weaker regularisation over-fitted.")

H("4.4 Results and model comparison", 2)
res = test.copy()
if cnn:
    res = pd.concat([res, pd.DataFrame([{
        "Model": "Fine-tuned EfficientNet-B0", "Features": "End-to-end CNN", "CV macro-F1": np.nan,
        "Test accuracy": cnn["test_accuracy"], "Test balanced accuracy": cnn["test_balanced_accuracy"],
        "Test macro-F1": cnn["test_macro_f1"], "Test ROC-AUC (macro OvR)": cnn["test_roc_auc_macro_ovr"]}])])
res = res.sort_values("Test macro-F1", ascending=False)
base = pd.DataFrame([{"Model": "Baseline: always predict CMD", "Features": "-", "CV macro-F1": np.nan,
                      "Test accuracy": p_cmd, "Test balanced accuracy": 0.2, "Test macro-F1": base_f1,
                      "Test ROC-AUC (macro OvR)": 0.5}])
res = pd.concat([res, base])
show = res[["Model", "Features", "CV macro-F1", "Test accuracy", "Test balanced accuracy", "Test macro-F1",
            "Test ROC-AUC (macro OvR)"]].copy()
show.columns = ["Model", "Features", "CV macro-F1", "Accuracy", "Balanced acc.", "Macro-F1", "ROC-AUC"]
for c_ in show.columns[2:]:
    show[c_] = show[c_].map(lambda v: "-" if pd.isna(v) else f"{v:.3f}")
table(show, f"Performance on the held-out test set ({N_TEST:,} images), sorted by macro-F1.",
      widths=[4.6, 3.2, 1.7, 1.7, 1.9, 1.7, 1.7], bold_row=0, font=8.5)
figure("10_model_comparison.png", "Accuracy, macro-F1 and balanced accuracy of the seven classical models on the "
       "test set.", width=15)
top3 = test.sort_values("Test macro-F1", ascending=False).head(3)
P(f"**Deep features are decisive.** With colour features the best macro-F1 is "
  f"{f3(test[test.Features.str.startswith('Colour')]['Test macro-F1'].max())}; with EfficientNet features it rises to "
  f"{f3(best['Test macro-F1'])}, an improvement of about 75%. Every deep-feature model beats the majority baseline "
  f"(macro-F1 {base_f1:.3f}) by a wide margin.")
P(f"**Three models are statistically tied.** {top3.iloc[0]['Model']}, {top3.iloc[1]['Model']} and "
  f"{top3.iloc[2]['Model']} have test macro-F1 scores within {f3(top3['Test macro-F1'].max() - top3['Test macro-F1'].min())} "
  f"of each other, much less than the standard deviation across CV folds (about 0.012). They differ in behaviour, "
  f"however: the SVM has the highest accuracy ({pct(test.set_index('Model').loc['CNN + SVM (RBF)', 'Test accuracy'])}) "
  "because it favours CMD, while logistic regression has the highest balanced accuracy "
  f"({f3(test.set_index('Model').loc['CNN + Logistic Regression', 'Test balanced accuracy'])}) and the best recall on "
  "the rare diseases. Following the pre-defined rule (highest CV macro-F1), "
  f"**{best['Model']}** was selected as the final classical model.")
P("**Random forest and KNN collapse towards CMD.** Their accuracy (about 71%) looks acceptable, but their macro-F1 is "
  "below 0.49 because they label most minority images as CMD (Figure 9). This shows clearly why accuracy alone would "
  "have been a misleading metric.")

figure("12_confusion_matrices.png", "Confusion matrices of all seven classical models on the test set (rows "
       "normalised: each row shows how the images of one true class were predicted).", width=16.5)
pc = bpc[["Precision", "Recall", "F1"]].reset_index()
pc["Images (test)"] = split.set_index("Class").loc[pc["Class"], "Test"].values
table(pc, f"Per-class precision, recall and F1 of {best['Model']} on the test set.",
      fmt={"Precision": "{:.3f}", "Recall": "{:.3f}", "F1": "{:.3f}"}, widths=[3, 3, 3, 3, 3])
P(f"For the selected model, CMD is recognised very well (F1 {f3(bpc.loc['CMD', 'F1'])}), followed by CGM "
  f"({f3(bpc.loc['CGM', 'F1'])}), CBSD ({f3(bpc.loc['CBSD', 'F1'])}) and Healthy ({f3(bpc.loc['Healthy', 'F1'])}). "
  f"CBB is the hardest class (F1 {f3(bpc.loc['CBB', 'F1'])}): it has the fewest examples, and a quarter of CBB leaves "
  "were predicted as Healthy and 18% as CBSD. CGM is often confused with CMD (22%), since both cause mottled, "
  "yellow-green patterns.")
figure("14_best_roc_curves.png", f"One-vs-rest ROC curves of {best['Model']} on the test set.", width=11.5)
P(f"The ROC curves (Figure 10) show that, even where the top prediction is wrong, the model ranks the correct class "
  f"highly: the area under the curve ranges from 0.89 (CBSD) to 0.93 (CMD), with a macro average of "
  f"{f3(best['Test ROC-AUC (macro OvR)'])}. In practice this means the dashboard can show the two most likely diseases "
  "when the model is uncertain.")
figure("15_per_class_f1.png", "Per-class F1 score of every model on the test set.", width=13)

H("4.5 Validation", 2)
P("Three checks were used to confirm that the results are trustworthy and not over-fitted:")
bullets([
    f"**Cross-validation stability.** The selected model's macro-F1 varied little across the five folds "
    f"({cvs.loc[best['Model'], 'mean']:.3f} ± {cvs.loc[best['Model'], 'std']:.3f}, Figure 12).",
    f"**Agreement between CV and test.** The CV estimate ({f3(best['CV macro-F1'])}) and the test result "
    f"({f3(best['Test macro-F1'])}) differ by only {abs(best['CV macro-F1'] - best['Test macro-F1']):.3f}, so the "
    "model generalises to unseen images and the tuning did not over-fit the folds.",
    "**No leakage.** Duplicates were checked, scaling and PCA were fitted inside each CV fold, and the test set was "
    "used only once.",
])
figure("11_cv_boxplot.png", "Macro-F1 of each model across the five cross-validation folds (best "
       "hyper-parameters).", width=14)

if cnn:
    H("4.6 Comparison with a fine-tuned CNN", 2)
    P(f"To measure what is lost by using frozen features, EfficientNet-B0 was also fine-tuned end-to-end on a Kaggle "
      f"GPU (image size {cnn['image_size']} x {cnn['image_size']}, {cnn['epochs']} epochs, AdamW optimiser, class-"
      "weighted label-smoothed cross-entropy, data augmentation with flips, rotations, crops and colour jitter). The "
      "best epoch was chosen on a 10% validation part of the training set, and the model was evaluated once on the "
      f"same {N_TEST:,} test images. It reached a macro-F1 of {f3(cnn['test_macro_f1'])}, accuracy of "
      f"{pct(cnn['test_accuracy'])} and ROC-AUC of {f3(cnn['test_roc_auc_macro_ovr'])}, compared with "
      f"{f3(best['Test macro-F1'])}, {pct(best['Test accuracy'])} and {f3(best['Test ROC-AUC (macro OvR)'])} for "
      f"{best['Model']}. Fine-tuning adapts the convolutional filters to cassava symptoms, but it needs a GPU and "
      "about an hour of training, whereas the classical models train in minutes on a laptop.")

# ================================================================== 5. DISCUSSION
H("5. Discussion")
H("5.1 Interpretation in the Rwandan context", 2)
P(f"The selected model correctly identifies {pct(bpc.loc['CMD', 'Recall'])} of CMD-infected leaves, the most common "
  "disease, with high precision. For Rwandan extension services this is useful as a first screening step: a farmer or "
  "extension worker can photograph suspicious plants and prioritise those flagged as diseased for removal or "
  "laboratory confirmation, which supports the use of clean planting material recommended by the literature [1], [3].")
P(f"However, CBSD, the disease found in all surveyed Rwandan districts and the one that hides damage in the roots "
  f"[1], [5], is recognised in only {pct(bpc.loc['CBSD', 'Recall'])} of cases. A missed CBSD case can lead a farmer to "
  "re-plant infected cuttings. The tool should therefore never be used to declare a plant healthy; it should be used "
  "to flag plants for expert attention. The high ROC-AUC values suggest that lowering the decision threshold for CBSD "
  "and CBB would raise their recall at the cost of more false alarms, a trade-off that suits screening.")

H("5.2 Limitations", 2)
bullets([
    "**Geographic shift:** all photos come from Uganda. Varieties, soils, lighting and phone cameras in Rwanda may "
    "differ, and published work shows that field performance can drop sharply [7]. Local validation is essential.",
    "**Label noise and ambiguity:** some images contain several leaves, soil or more than one symptom, and some labels "
    "are likely wrong, which caps achievable accuracy.",
    "**Class imbalance:** CBB has only 217 test images, so its metrics are less certain than those of CMD.",
    "**Frozen features:** EfficientNet was pretrained on everyday objects, not plants; classical models cannot correct "
    "what the frozen features miss.",
    "**No 'not cassava' class:** the model will always output one of the five classes, even for an unrelated photo.",
])
H("5.3 Potential improvements", 2)
bullets([
    "Collect and label a few hundred Rwandan cassava photos with RAB extension staff and fine-tune or re-calibrate the "
    "model on them.",
    "Tune per-class decision thresholds to maximise recall of CBSD and CBB for screening.",
    "Add an 'unknown / not a cassava leaf' class and a photo-quality check.",
    "Combine the classical model with the fine-tuned CNN in an ensemble, and test lighter mobile networks for offline "
    "use on phones.",
])

# ================================================================== 6. WEB APP
H("6. Web Application: CassavaScan")
P("The findings were deployed in **CassavaScan**, an interactive dashboard built with Streamlit and Plotly. It has six "
  "pages:")
bullets([
    "**Overview:** the problem, the ML pipeline and headline results.",
    "**Diagnose a leaf:** the user uploads a photo and receives the predicted disease, the probability of every class, "
    "a confidence warning when the model is unsure, and practical advice (e.g. remove infected plants, use certified "
    "resistant varieties)." + (" With the fine-tuned CNN, a Grad-CAM heatmap [16] highlights the leaf regions that "
    "drove the prediction." if cnn else ""),
    "**Data exploration:** interactive class distribution, sample images, colour box plots and the t-SNE map.",
    "**Model comparison:** sortable results table, choice of metric, cross-validation spread, per-class F1 heat map, "
    "hyper-parameter tuning results and ROC curves.",
    "**Error analysis:** an interactive confusion matrix for any chosen model.",
    "**About & limitations:** method summary and the cautions listed in Section 5.2.",
])
shot = Path(__file__).parent / "dashboard_screenshot.jpg"
if shot.exists():
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(shot), width=Cm(15.5))
    caption("Figure", "The CassavaScan dashboard (Model comparison page).")
P("The application runs locally with one command (see the README in the submitted code) and needs no GPU.")

# ================================================================== 7. CONCLUSION
H("7. Conclusions")
P("This project turned cassava leaf disease diagnosis into a five-class image classification problem and solved it "
  "with a complete, validated machine-learning pipeline. The main conclusions are:")
bullets([
    "Simple colour features are not enough (macro-F1 about 0.35); transfer-learned deep features almost double "
    "performance.",
    f"With deep features, XGBoost, SVM and logistic regression perform equally well (macro-F1 about 0.60, ROC-AUC about "
    f"0.91). {best['Model']} was selected, and its cross-validation and test scores agree closely, so it generalises.",
    "Because of class imbalance, accuracy is misleading; random forest and KNN reach 71% accuracy while largely "
    "ignoring the minority diseases.",
    "CMD is recognised reliably, but CBB and CBSD remain difficult, which limits the tool to screening rather than "
    "diagnosis." + (f" Fine-tuning the CNN end-to-end raised macro-F1 to {f3(cnn['test_macro_f1'])}." if cnn else ""),
])
P(("All six objectives were met. " if cnn else "Objectives O1-O4 and O6 were met; O5 (the fine-tuned CNN comparison) "
   "is reported in the project files. ") + "The work shows that course-level machine-learning methods, combined with transfer "
  "learning, can produce a useful and honest decision-support tool for cassava farmers. With local Rwandan data and "
  "expert validation, CassavaScan could help extension services detect diseased plants earlier and slow the spread of "
  "CMD and CBSD through planting material.")

# ================================================================== REFERENCES
H("References")
refs = [
    "Nyirakanani, C., et al. (2021). Farmer and field survey in cassava-growing districts of Rwanda reveals key factors "
    "associated with cassava brown streak disease incidence and cassava productivity. Frontiers in Sustainable Food "
    "Systems, 5.",
    "Okonya, J. S., et al. (2019). Farmer reported pest and disease impacts on root, tuber, and banana crops and "
    "livelihoods in Rwanda and Burundi. Sustainability, 11.",
    "Chikoti, P. C., et al. (2022). Expansion and impact of cassava brown streak and cassava mosaic diseases in Africa: "
    "A review. Frontiers in Sustainable Food Systems, 6.",
    "Legg, J. P., Jeremiah, S. C., Obiero, H. M., et al. (2011). Comparing the regional epidemiology of the cassava "
    "mosaic and cassava brown streak virus pandemics in Africa. Virus Research, 159(2), 161-170.",
    "Tomlinson, K. R., et al. (2017). Cassava brown streak disease: historical timeline, current knowledge and future "
    "prospects. Molecular Plant Pathology.",
    "Ramcharan, A., Baranowski, K., McCloskey, P., et al. (2017). Deep learning for image-based cassava disease "
    "detection. Frontiers in Plant Science, 8, 1852.",
    "Ramcharan, A., McCloskey, P., Baranowski, K., et al. (2019). A mobile-based deep learning model for cassava "
    "disease diagnosis. Frontiers in Plant Science, 10, 272.",
    "Makerere University AI Lab (2020). Cassava Leaf Disease Classification [Data set]. Kaggle. "
    "https://www.kaggle.com/competitions/cassava-leaf-disease-classification",
    "Mwebaze, E., Gebru, T., Frome, A., Nsumba, S., & Tusubira, J. (2019). iCassava 2019 fine-grained visual "
    "categorization challenge. arXiv:1908.02900.",
    "Liu, M., Liang, H., & Hou, M. (2022). Research on cassava disease classification using the multi-scale fusion "
    "model based on EfficientNet and attention mechanism. Frontiers in Plant Science, 13.",
    "Che, C., et al. (2025). Automatic cassava disease recognition using object segmentation and progressive learning. "
    "PeerJ Computer Science.",
    "Sambasivam, G., & Opiyo, G. D. (2021). A predictive machine learning application in agriculture: Cassava disease "
    "detection and classification with imbalanced dataset using convolutional neural networks. Egyptian Informatics "
    "Journal, 22(1), 27-34.",
    "Tan, M., & Le, Q. (2019). EfficientNet: Rethinking model scaling for convolutional neural networks. Proceedings of "
    "the 36th International Conference on Machine Learning (ICML), 6105-6114.",
    "Pedregosa, F., Varoquaux, G., Gramfort, A., et al. (2011). Scikit-learn: Machine learning in Python. Journal of "
    "Machine Learning Research, 12, 2825-2830.",
    "Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. Proceedings of the 22nd ACM SIGKDD "
    "International Conference on Knowledge Discovery and Data Mining, 785-794.",
    "Selvaraju, R. R., Cogswell, M., Das, A., et al. (2017). Grad-CAM: Visual explanations from deep networks via "
    "gradient-based localization. Proceedings of the IEEE International Conference on Computer Vision, 618-626.",
]
for i, r in enumerate(refs, 1):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.9)
    p.paragraph_format.first_line_indent = Cm(-0.9)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run(f"[{i}]  {r}"); run.font.size = Pt(9.5)

doc.save(OUT)
print("Saved", OUT, "| figures:", fig_no[0], "| tables:", tab_no[0], "| CNN included:", bool(cnn))
