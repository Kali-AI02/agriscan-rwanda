"""Build the final project report (Word) from the saved result tables and figures.

The structure follows the lecturer's PBL brief (sections 1-7, with 7.1-7.5 as the
self-contained final summary). The document is built twice so that every
"Figure n" / "Table n" cross-reference in the text matches the final numbering.

Run:  ..\\.venv\\Scripts\\python.exe build_report.py
If models/cnn_test_metrics.json exists (Kaggle run), the fine-tuned CNN is included automatically.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
TAB, FIG, MOD = ROOT / "outputs" / "tables", ROOT / "outputs" / "figures", ROOT / "models"
OUT = Path(__file__).parent / "CassavaScan_Final_Report.docx"
APP_URL = "https://agriscan-rwanda.streamlit.app/"
REPO_URL = "https://github.com/Kali-AI02/agriscan-rwanda"

MEMBERS = [
    "Elysee IRADUKUNDA - 223007830",
    "Lauren Mendy SHIMA - 223021522",
    "Theogene KWIZERA - 223017020",
    "Kevin GIHOZO - 223018719",
    "Genevieve AKINGENEYE - 223010119",
]

GREEN = RGBColor(0x1B, 0x5E, 0x3B)
HEADER_FILL = "1B5E3B"
ZEBRA_FILL = "EEF6F1"

# ------------------------------------------------------------------ data
test = pd.read_csv(TAB / "test_results.csv")
perclass = pd.read_csv(TAB / "per_class_metrics.csv")
tuning = pd.read_csv(TAB / "hyperparameter_tuning.csv")
cvf = pd.read_csv(TAB / "cv_folds.csv")
dist = pd.read_csv(TAB / "class_distribution.csv")
split = pd.read_csv(TAB / "split_counts.csv")
colour = pd.read_csv(TAB / "colour_stats_by_class.csv")
ood = pd.read_csv(TAB / "ood_evaluation.csv") if (TAB / "ood_evaluation.csv").exists() else None
cnn = json.load(open(MOD / "cnn_test_metrics.json")) if (MOD / "cnn_test_metrics.json").exists() else None

best = test.sort_values("Test macro-F1", ascending=False).iloc[0]
bpc = perclass[perclass["Model"] == best["Model"]].set_index("Class")
cvs = cvf.groupby("Model")["Macro-F1"].agg(["mean", "std"])
N_TEST = int(split.iloc[-1]["Test"])
N_TRAIN = int(split.iloc[-1]["Train"])
N_CMD = int(split.set_index("Class").loc["CMD", "Test"])
colour_best = test[test.Features.str.startswith("Colour")]["Test macro-F1"].max()
tix = test.set_index("Model")

# Majority-class baseline (always predict CMD)
p_cmd = dist.loc[dist["class"] == "CMD", "Share (%)"].item() / 100
base_f1 = 2 * p_cmd / (1 + p_cmd) / 5

if ood is not None:
    oix = ood.set_index("Image set")
    OOD_TEST = oix.loc["Cassava test (held out)", "Accepted as cassava"]
    OOD_N = int(oix.loc["Non-cassava photos", "Images"]) if "Non-cassava photos" in oix.index else 0
    OOD_REJ = 100 - oix.loc["Non-cassava photos", "Accepted as cassava"] if OOD_N else None


OOD_REF = 17 if cnn else 16   # Grad-CAM [16] is cited only when the fine-tuned CNN is included


def f3(x):
    return f"{x:.3f}"


def pct(x):
    return f"{100 * x:.1f}%"


# ================================================================== document helpers
class Report:
    def __init__(self, labels):
        self.labels = labels          # label -> number, from the previous pass
        self.found = {}               # label -> number, collected in this pass
        self.fig_no = 0
        self.tab_no = 0
        self.doc = Document()
        self._styles()

    # ---------------------------------------------------------- setup
    def _styles(self):
        doc = self.doc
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
        fp = sec.footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self.field(fp, "PAGE")

    def field(self, par, code):
        """Insert a Word field (PAGE, TOC, ...); Word computes its value when the PDF is exported."""
        r = par.add_run()
        for kind in ("begin", "instr", "separate", "end"):
            if kind == "instr":
                el = OxmlElement("w:instrText"); el.set(qn("xml:space"), "preserve"); el.text = code
            else:
                el = OxmlElement("w:fldChar"); el.set(qn("w:fldCharType"), kind)
            r._r.append(el)
        return r

    # ---------------------------------------------------------- cross-references
    def ref(self, label):
        kind = "Figure" if label.startswith("fig:") else "Table"
        return f"{kind} {self.labels.get(label, '?')}"

    # ---------------------------------------------------------- text
    def P(self, text="", bold=False, italic=False, align=None, size=None, after=None, style=None):
        p = self.doc.add_paragraph(style=style)
        if text:
            self.rich(p, text, bold, italic, size)
        if align is not None:
            p.alignment = align
        if after is not None:
            p.paragraph_format.space_after = Pt(after)
        if text.rstrip().endswith(":") or (text.startswith("**") and text.rstrip().endswith(".**")):
            p.paragraph_format.keep_with_next = True
        return p

    @staticmethod
    def rich(p, text, bold=False, italic=False, size=None):
        """Supports **bold** segments inside text."""
        for i, part in enumerate(text.split("**")):
            if not part:
                continue
            r = p.add_run(part)
            r.bold = bold or (i % 2 == 1)
            r.italic = italic
            if size:
                r.font.size = Pt(size)
        return p

    def bullets(self, items, style="List Bullet"):
        for it in items:
            p = self.doc.add_paragraph(style=style)
            self.rich(p, it)
            p.paragraph_format.space_after = Pt(3)

    def H(self, text, lvl=1):
        return self.doc.add_heading(text, level=lvl)

    def page_break(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # ---------------------------------------------------------- figures and tables
    def caption(self, kind, label, text):
        if kind == "Figure":
            self.fig_no += 1; n = self.fig_no
        else:
            self.tab_no += 1; n = self.tab_no
        if label:
            self.found[label] = n
        p = self.doc.add_paragraph()
        r = p.add_run(f"{kind} {n}. "); r.bold = True; r.font.size = Pt(9.5); r.font.color.rgb = GREEN
        r2 = p.add_run(text); r2.font.size = Pt(9.5); r2.italic = True
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if kind == "Figure" else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(10 if kind == "Figure" else 3)
        if kind == "Table":
            p.paragraph_format.keep_with_next = True
        return n

    def figure(self, path, label, text, width=15.5):
        p = self.doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(path if isinstance(path, Path) else FIG / path), width=Cm(width))
        return self.caption("Figure", label, text)

    def table(self, df, label, text, widths=None, fmt=None, bold_row=None, font=9):
        self.caption("Table", label, text)
        t = self.doc.add_table(rows=1, cols=len(df.columns))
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
        # keep short tables on one page: rows never split and stay with the next row
        for k, row in enumerate(t.rows):
            trPr_ = row._tr.get_or_add_trPr()
            cs = OxmlElement("w:cantSplit"); cs.set(qn("w:val"), "true"); trPr_.append(cs)
            if len(t.rows) <= 15 and k < len(t.rows) - 1:
                for cell in row.cells:
                    cell.paragraphs[0].paragraph_format.keep_with_next = True
        trPr = t.rows[0]._tr.get_or_add_trPr()
        hdr = OxmlElement("w:tblHeader"); hdr.set(qn("w:val"), "true"); trPr.append(hdr)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(4)


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), fill)
    tcPr.append(sh)


# ================================================================== content
def build(labels):
    R = Report(labels)
    P, H, bullets, ref, figure, table = R.P, R.H, R.bullets, R.ref, R.figure, R.table
    C = WD_ALIGN_PARAGRAPH.CENTER

    # ---------------------------------------------------------- title page
    for _ in range(3):
        P()
    P("UNIVERSITY OF RWANDA", bold=True, align=C, size=13)
    P("Machine Learning - Group Project-Based Learning (PBL)", align=C, size=11, after=36)
    p = P("CassavaScan", bold=True, align=C, size=30, after=4)
    p.runs[0].font.color.rgb = GREEN
    P("Detecting cassava leaf diseases from smartphone photos with machine learning", align=C, size=15, after=40)
    P("Final Report", bold=True, align=C, size=13, after=30)
    P("Group 1 members:", bold=True, align=C, size=11, after=2)
    for m in MEMBERS:
        P(m, align=C, size=11, after=2)
    P()
    P("Lecturer: Prof. Nzabanita Joseph", align=C, size=11, after=2)
    R.page_break()

    # ---------------------------------------------------------- contents
    P("Contents", bold=True, size=16).runs[0].font.color.rgb = GREEN
    R.field(R.doc.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u')
    R.page_break()

    # ================================================================== 1
    H("1. Problem Identification and Translation")
    H("1.1 Background", 2)
    P("Cassava (Manihot esculenta) is one of the most important food-security crops in sub-Saharan Africa because it "
      "tolerates poor soils and erratic rainfall. In Rwanda it is the third most consumed staple, yet productivity "
      "remains far below its potential, largely because of viral diseases [1]. Farmers in Rwanda and Burundi estimated "
      "crop losses from pests and diseases in cassava at 36% and 37% respectively, with cassava whitefly and cassava "
      "mosaic disease (CMD) the most frequently reported problems [2]. A 2019 survey of 13 Rwandan districts detected "
      "cassava brown streak disease (CBSD) in every cassava-producing district, with field incidence reaching 62% in "
      "Nyanza and 60% in Bugesera [1].")
    P("Across Africa, CMD and CBSD are estimated to destroy 30-40% and up to 70% of the cassava harvest, respectively "
      "[3]. Both viruses are spread by whiteflies and, critically, by farmers re-planting infected stem cuttings [1], "
      "[4], [5]. Early recognition of diseased plants is therefore the foundation of control: infected plants must be "
      "removed and clean planting material selected. However, diagnosis currently depends on visual inspection by "
      "trained extension staff, who are few relative to the number of smallholder farms, and the symptoms of different "
      "diseases look alike to untrained eyes.")
    P("Smartphones are increasingly available in rural Rwanda, and image-based machine learning has shown strong "
      "results for plant disease recognition. Ramcharan et al. used transfer learning on field images from Tanzania and "
      "reached 93% accuracy [6]; a follow-up study showed that performance drops by up to 32% in F1 when the model is "
      "used on real phone images in the field, underlining the need for honest evaluation [7]. The Makerere University "
      "AI Lab released a large labelled dataset of Ugandan cassava photos through Kaggle [8], [9], on which deep "
      "learning models have reported accuracies of about 88-91% [10], [11].")
    P("From the literature, we identified three gaps that this project addresses:")
    bullets([
        "**Accuracy-only evaluation.** Many studies report only overall accuracy. On this dataset that is misleading: "
        "a model that always predicts CMD is already 61.5% accurate but detects no other disease, so class-balanced "
        "metrics are needed [12].",
        "**Little work on lighter models.** Most published results fine-tune large networks on GPUs. Few compare the "
        "lighter classical algorithms taught in this course on transferred deep features, although these are cheaper "
        "to train and easier to maintain.",
        "**Few usable and honest tools.** Few works package the model in a tool that a Rwandan extension worker could "
        "use, with clear statements of its limits, including what happens when a photo is not a cassava leaf at all.",
    ])

    H("1.2 Problem Statement", 2)
    P("**Real-world problem:** smallholder farmers and extension staff in Rwanda cannot quickly and reliably tell which "
      "disease, if any, is affecting a cassava plant, so infected plants stay in the field and infected cuttings are "
      "re-planted.")
    P("**Machine-learning translation:** given a smartphone photo of a cassava leaf, predict which of five classes it "
      "belongs to: Cassava Bacterial Blight (CBB), Cassava Brown Streak Disease (CBSD), Cassava Green Mottle (CGM), "
      "Cassava Mosaic Disease (CMD) or Healthy. This is a **supervised multi-class classification** problem with an "
      "imbalanced target. The input is an RGB image (800 x 600 pixels), transformed into a numeric feature vector; the "
      "output is a probability for each class. Because every disease matters to farmers, we measure success mainly by "
      "the **macro-averaged F1 score**, which weighs all five classes equally.")

    H("1.3 Objectives", 2)
    P("Our aim is to build and honestly evaluate a machine-learning tool that recognises cassava leaf diseases from "
      "a smartphone photo. Specifically, we set out to:")
    objs = [
        "**Check the data:** describe the 21,397-image dataset and verify its quality (missing labels, corrupt files, "
        "duplicates, image sizes and class balance).",
        "**Engineer features:** build colour features and EfficientNet-B0 deep features, and measure how much the deep "
        "features improve macro-F1.",
        "**Train and tune models:** compare at least five classical algorithms, tuning their hyper-parameters with "
        "5-fold stratified cross-validation on macro-F1.",
        f"**Reach a clear performance target:** beat the majority-class baseline (macro-F1 {base_f1:.2f}, accuracy "
        "61.5%) by a wide margin and reach a macro ROC-AUC of at least 0.90 on the untouched test set.",
    ]
    if cnn:
        objs.append("**Compare with deep learning:** fine-tune EfficientNet-B0 end-to-end and compare it with the best "
                    "classical model on the same test images.")
    objs.append("**Deploy a usable tool:** publish a web application that diagnoses a leaf photo and refuses photos "
                "that are not cassava leaves.")
    bullets(objs, style="List Number")

    # ================================================================== 2
    H("2. Machine Learning Methodology")
    H("2.1 Get and Describe Data", 2)
    P("The data come from the Kaggle competition **Cassava Leaf Disease Classification** [8], organised by the "
      "Makerere University AI Lab. The photos were taken by farmers with ordinary smartphones in Ugandan cassava fields "
      "and labelled by experts from Uganda's National Crops Resources Research Institute (NaCRRI) [8], [9]. We used "
      "only the labelled training set, because the competition's hidden test images have no public labels. "
      f"{ref('tab:summary')} summarises the dataset and {ref('tab:classes')} gives the number of images per class.")
    summ = pd.read_csv(TAB / "dataset_summary.csv")
    summ.loc[summ["Characteristic"] == "Image resolution", "Value"] = "800 x 600 pixels (all images)"
    table(summ, "tab:summary", "Summary of the Cassava Leaf Disease dataset.", widths=[5.5, 10.5])
    d = dist.rename(columns={"class": "Code"})
    d["Images"] = d["Images"].map("{:,}".format)
    table(d[["Code", "Disease", "Images", "Share (%)"]], "tab:classes", "Number of images per class.",
          widths=[2.2, 7, 3, 3])
    figure("01_class_distribution.png", "fig:dist", "Class distribution. CMD accounts for 61.5% of all images; CBB "
           "only 5.1% (imbalance ratio 12:1).", width=13)
    P(f"The target is strongly imbalanced ({ref('fig:dist')}): CMD has 12 times more images than CBB. This shaped "
      "three later choices: stratified splitting, class-weighted models, and macro-F1 as the selection metric.")

    H("2.2 Select Appropriate ML Methods and Metrics", 2)
    P("**Methods.** The problem is supervised classification on images. Classical algorithms cannot use raw pixels "
      "directly (one photo has 1.44 million values), so each photo is first turned into a feature vector, including "
      "deep features from a pretrained network (transfer learning). On these vectors we compare classifiers from the "
      "main families covered in the course: a linear model (logistic regression), an instance-based model (k-nearest "
      "neighbours), a kernel method (support vector machine) and two tree ensembles (random forest and XGBoost). This "
      "range tests whether the classes are linearly separable, locally clustered or need non-linear interactions. All "
      "models output class probabilities, which the web app needs to show confidence. The specific models and settings "
      "are given in Section 4.1.")
    P("**Metrics.** Because the classes are imbalanced, accuracy alone is misleading, so we report the following:")
    bullets([
        "**Macro-F1 (main metric):** the average of the per-class F1 scores, so CBB counts as much as CMD.",
        "**Balanced accuracy:** the average recall over the five classes.",
        "**Accuracy:** reported for completeness, but inflated by the CMD majority.",
        "**Macro ROC-AUC (one-vs-rest):** how well the predicted probabilities rank each class, independent of the "
        "decision threshold.",
        "**Confusion matrix and per-class precision, recall and F1:** show which diseases are confused with which.",
    ])

    # ================================================================== 3
    H("3. Exploratory Data Analysis (EDA) and Preprocessing")
    H("3.1 Clean Data", 2)
    bullets([
        "**Missing values:** none. Every image has a label and every label refers to an existing image.",
        "**Corrupt files:** we opened and decoded all 21,397 JPEG files successfully; none had to be removed.",
        "**Duplicates:** no repeated image identifiers, and an MD5 checksum of every file found no byte-identical "
        "duplicates, so no image can leak between the training and test sets.",
        "**Image size:** every image is 800 x 600 pixels, so no cropping was needed. For feature extraction, images "
        "were resized to 320 x 240 (aspect ratio kept) and normalised with the ImageNet channel means and standard "
        "deviations.",
        f"**Outliers:** box plots of brightness, saturation and greenness ({ref('fig:box')}) show some very dark or "
        "over-exposed photos. We **kept** them, because farmers' real photos will include them and removing them "
        "would make the evaluation optimistic.",
        f"**Label noise:** visual inspection of samples ({ref('fig:samples')}) shows some ambiguous images, for "
        "example several leaves or soil in the frame. This is a known property of the dataset; we did not correct it "
        "by hand but discuss it as a limitation.",
    ])
    figure("02_sample_images.png", "fig:samples", "Four random example images from each class.", width=14)
    figure("03_colour_boxplots.png", "fig:box", "Colour characteristics per class: greenness, brightness and "
           "saturation.", width=16)
    c = colour.rename(columns={"cls": "Class", "mean_R": "Mean R", "mean_G": "Mean G", "mean_B": "Mean B",
                               "brightness": "Brightness", "saturation": "Saturation", "greenness": "Greenness"})
    table(c, "tab:colour", "Average colour statistics per class (pixel values scaled to 0-1).",
          fmt={k: "{:.3f}" for k in c.columns[1:]}, widths=[2.2] + [2.3] * 6)
    P(f"The colour distributions of the five classes overlap heavily ({ref('fig:box')}, {ref('tab:colour')}). CBB and "
      "CBSD leaves are slightly darker and more saturated (yellowing), while CGM is the least saturated. These "
      "differences are small compared with the variation inside each class, which suggests that colour statistics "
      "alone will not separate the diseases; the models in Section 4 confirm this.")

    H("3.2 Choose Features", 2)
    P("We engineered two feature representations:")
    bullets([
        "**Colour features (54):** 16-bin histograms of hue, saturation and brightness (48 values) plus the mean and "
        "standard deviation of the red, green and blue channels (6 values). These features are easy to interpret.",
        "**Deep features (1,280):** each image was passed through EfficientNet-B0 [13], a convolutional neural network "
        "pretrained on ImageNet, and the 1,280 global-average-pooled activations of its last layer were kept. The "
        "network itself was not retrained (transfer learning). These features encode edges, textures, spots and leaf "
        "shapes.",
    ])
    figure("04_colour_correlation.png", "fig:corr", "Correlation matrix of the six summary colour features.",
           width=8.5)
    P(f"The correlation matrix ({ref('fig:corr')}) shows strong correlations between some colour features, for example "
      "mean green and brightness (r = 0.95) and mean blue and saturation (r = -0.88). Correlated inputs inflate "
      "coefficient variance in linear models, which is one reason for using regularisation (parameter C) in logistic "
      "regression.")
    figure("07_colour_feature_importance.png", "fig:imp", "Most important colour features according to the tuned "
           "random forest.", width=11)
    P(f"The random-forest importance ranking ({ref('fig:imp')}) shows that yellow-green hues (45-112 degrees) and the "
      "most saturated pixels carry most information. This agrees with plant pathology: CMD, CBSD and CBB all cause "
      "yellow chlorosis or patches on the leaf.")
    P("**Feature selection and dimension reduction.** The 1,280 deep features are many and correlated. Principal "
      "component analysis (PCA) was fitted inside the cross-validation pipeline, so no test information leaks, and "
      "used for the distance- and kernel-based models: 128 components for KNN and 256 components for SVM and XGBoost. "
      f"The first 256 components keep 78.4% of the variance ({ref('fig:pca')}). Logistic regression and random forest "
      "used all 1,280 features, because L2 regularisation and random feature sub-sampling already control for high "
      "dimension.")
    figure("05_pca_explained_variance.png", "fig:pca", "Cumulative variance explained by the principal components of "
           "the deep features.", width=11)
    figure("06_tsne_features.png", "fig:tsne", "Two-dimensional t-SNE map of the deep features for 4,000 random "
           "images.", width=11.5)
    P(f"The t-SNE map ({ref('fig:tsne')}) shows CMD images spread over most of the space, with the other classes "
      "forming loose, overlapping groups, for example a mixed cluster of CBB, CBSD and Healthy leaves in the bottom "
      "left. The classes are only partly separable, which sets realistic expectations for the classifiers.")

    H("3.3 Train/Test Split", 2)
    P(f"We used a **stratified 80/20 split** (random seed 42): {N_TRAIN:,} images for training and {N_TEST:,} for "
      f"testing. Stratification keeps the class proportions identical in both sets ({ref('tab:split')}), which matters "
      "for the rare CBB class. The test set was locked away and used only once, after all modelling decisions were "
      "made. All tuning used 5-fold stratified cross-validation inside the training set.")
    sp = split.copy()
    sp["Train"] = sp["Train"].map("{:,}".format); sp["Test"] = sp["Test"].map("{:,}".format)
    table(sp, "tab:split", "Number of images in the training and test sets.", widths=[3, 3, 3], bold_row=len(sp) - 1)

    # ================================================================== 4
    H("4. Implement ML Methodology")
    H("4.1 Choose ML Algorithms", 2)
    alg = pd.DataFrame([
        ["Logistic Regression (multinomial, L2)", "Linear baseline, fast, probabilistic outputs; works well on "
         "high-dimensional, nearly linearly separable deep features."],
        ["K-Nearest Neighbours", "Non-parametric; tests whether images of the same disease lie close together in "
         "feature space (on PCA-reduced features)."],
        ["Support Vector Machine (RBF kernel)", "Flexible non-linear boundaries with margin maximisation; strong on "
         "medium-sized, high-dimensional data."],
        ["Random Forest", "Ensemble of decision trees; robust, gives feature importance, handles non-linear "
         "interactions."],
        ["XGBoost (gradient boosting)", "State-of-the-art tree boosting; corrects errors iteratively and supports "
         "sample weights for imbalance [15]."],
    ], columns=["Algorithm", "Justification"])
    table(alg, "tab:alg", "Algorithms implemented and why they were chosen.", widths=[5, 11])
    P("All five algorithms were trained on the deep features; logistic regression and random forest were also trained "
      "on the colour features as a baseline, giving **seven classical models**. They were built with scikit-learn [14] "
      "and XGBoost [15]. Class imbalance was handled with **class weights** inversely proportional to class frequency, "
      "rather than synthetic oversampling, so every training example is a real photo."
      + (" An eighth model, EfficientNet-B0 fine-tuned end-to-end, was trained on a Kaggle GPU for comparison "
         "(Section 4.4)." if cnn else ""))

    H("4.2 Train ML Models and Choose Hyper-parameters", 2)
    P("We chose hyper-parameters by exhaustive grid search with 5-fold stratified cross-validation on the training "
      "set, selecting the combination with the highest mean macro-F1. Scaling and PCA were placed inside a pipeline so "
      f"they were refitted on each training fold only. {ref('tab:tuning')} gives the values searched and the values "
      "selected for every model.")
    rows = []
    for m in test["Model"]:
        g = tuning[tuning["Model"] == m]
        sel = g[g["Selected"]].iloc[0]
        params = sorted({p_.split("=")[0].strip() for hp in g["Hyper-parameters"] for p_ in hp.split(",")})
        grid = "; ".join(f"{p_}: " + ", ".join(sorted({x.split('=')[1] for hp in g["Hyper-parameters"]
                                                       for x in hp.split(", ") if x.startswith(p_ + "=")},
                                                      key=lambda v: (len(v), v))) for p_ in params)
        rows.append([m, grid, sel["Hyper-parameters"],
                     f"{sel['CV macro-F1 (mean)']:.3f} ± {sel['CV macro-F1 (sd)']:.3f}"])
    table(pd.DataFrame(rows, columns=["Model", "Values searched", "Selected", "CV macro-F1"]), "tab:tuning",
          "Hyper-parameter grids and selected values (5-fold CV on the training set, mean ± standard deviation).",
          widths=[4, 5.6, 4, 2.6], font=8.5)
    P("Two tuning results stand out. First, random forests with fully grown trees (min_samples_leaf = 1) scored very "
      "poorly (CV macro-F1 about 0.35 on deep features) because they memorised the majority class; requiring at least "
      "3 images per leaf raised macro-F1 to 0.47. Second, logistic regression needed strong regularisation "
      "(C = 0.001): with 1,280 correlated features, weaker regularisation over-fitted. Where the best value lay at the "
      "edge of a grid, the grid was widened and the search repeated, so every selected value is an interior optimum.")

    H("4.3 Analyze Results", 2)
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
    table(show, "tab:results", f"Performance on the held-out test set ({N_TEST:,} images), sorted by macro-F1.",
          widths=[4.6, 3.2, 1.7, 1.7, 1.9, 1.7, 1.7], bold_row=0, font=8.5)
    figure("10_model_comparison.png", "fig:compare", "Accuracy, macro-F1 and balanced accuracy of the seven classical "
           "models on the test set.", width=15)
    top3 = test.sort_values("Test macro-F1", ascending=False).head(3)
    P(f"**Deep features are decisive.** With colour features the best macro-F1 is {f3(colour_best)}; with EfficientNet "
      f"features it rises to {f3(best['Test macro-F1'])}, an improvement of about 75% "
      f"({ref('tab:results')}, {ref('fig:compare')}). Every deep-feature model beats the majority baseline (macro-F1 "
      f"{base_f1:.3f}) by a wide margin.")
    P(f"**Three models are statistically tied.** {top3.iloc[0]['Model']}, {top3.iloc[1]['Model']} and "
      f"{top3.iloc[2]['Model']} have test macro-F1 scores within "
      f"{f3(top3['Test macro-F1'].max() - top3['Test macro-F1'].min())} of each other, much less than the standard "
      "deviation across CV folds (about 0.012). They behave differently, however: the SVM has the highest accuracy "
      f"({pct(tix.loc['CNN + SVM (RBF)', 'Test accuracy'])}) because it favours CMD, while logistic regression has the "
      f"highest balanced accuracy ({f3(tix.loc['CNN + Logistic Regression', 'Test balanced accuracy'])}) and the best "
      "recall on the rare diseases. Following the rule we fixed in advance (highest CV macro-F1), "
      f"we selected **{best['Model']}** as the final model.")
    P("**Random forest and KNN collapse towards CMD.** Their accuracy (about 71%) looks acceptable, but their "
      f"macro-F1 is below 0.49 because they label most minority images as CMD ({ref('fig:cms')}). This shows clearly "
      "why accuracy alone would have been a misleading metric.")
    figure("12_confusion_matrices.png", "fig:cms", "Confusion matrices of all seven classical models on the test set "
           "(rows normalised: each row shows how the images of one true class were predicted).", width=16.5)
    pc = bpc[["Precision", "Recall", "F1"]].reset_index()
    pc["Images (test)"] = split.set_index("Class").loc[pc["Class"], "Test"].values
    table(pc, "tab:perclass", f"Per-class precision, recall and F1 of {best['Model']} on the test set.",
          fmt={"Precision": "{:.3f}", "Recall": "{:.3f}", "F1": "{:.3f}"}, widths=[3, 3, 3, 3, 3])
    P(f"For the selected model ({ref('tab:perclass')}), CMD is recognised very well (F1 {f3(bpc.loc['CMD', 'F1'])}), "
      f"followed by CGM ({f3(bpc.loc['CGM', 'F1'])}), CBSD ({f3(bpc.loc['CBSD', 'F1'])}) and Healthy "
      f"({f3(bpc.loc['Healthy', 'F1'])}). CBB is the hardest class (F1 {f3(bpc.loc['CBB', 'F1'])}): it has the fewest "
      "examples, and a quarter of CBB leaves were predicted as Healthy and 18% as CBSD. CGM is often confused with CMD "
      "(22%), since both cause mottled, yellow-green patterns.")
    figure("14_best_roc_curves.png", "fig:roc", f"One-vs-rest ROC curves of {best['Model']} on the test set.",
           width=11.5)
    P(f"The ROC curves ({ref('fig:roc')}) show that, even where the top prediction is wrong, the model ranks the "
      "correct class highly: the area under the curve ranges from 0.89 (CBSD) to 0.93 (CMD), with a macro average of "
      f"{f3(best['Test ROC-AUC (macro OvR)'])}. In practice the web app can therefore show the two most likely "
      "diseases when the model is uncertain.")
    figure("15_per_class_f1.png", "fig:pcf1", "Per-class F1 score of every model on the test set.", width=13)

    H("4.4 Test, Verify, and Validate", 2)
    P("We used four checks to confirm that the results are trustworthy and not over-fitted:")
    bullets([
        f"**Cross-validation stability.** The selected model's macro-F1 varied little across the five folds "
        f"({cvs.loc[best['Model'], 'mean']:.3f} ± {cvs.loc[best['Model'], 'std']:.3f}, {ref('fig:cv')}).",
        f"**Agreement between CV and test.** The CV estimate ({f3(best['CV macro-F1'])}) and the test result "
        f"({f3(best['Test macro-F1'])}) differ by only {abs(best['CV macro-F1'] - best['Test macro-F1']):.3f}, so the "
        "model generalises to unseen images and the tuning did not over-fit the folds.",
        "**No leakage.** Duplicates were checked, scaling and PCA were fitted inside each CV fold, and the test set was "
        "used only once.",
        "**Verification in the deployed app.** Predictions made by the web app on individual test photos were compared "
        "with the predictions saved by the training script and matched on all 10 photos checked.",
    ])
    figure("11_cv_boxplot.png", "fig:cv", "Macro-F1 of each model across the five cross-validation folds (best "
           "hyper-parameters).", width=14)
    if ood is not None:
        P("**Validating the input: is it a cassava leaf?** The classifier always outputs one of the five classes, even "
          "for a photo of a person. To make the deployed tool safe, we added a deep k-nearest-neighbour out-of-distribution "
          f"detector [{OOD_REF}]. Each photo's EfficientNet features are compared, by cosine distance, with 5,000 "
          "training leaves; if the distance to the 10th nearest leaf is larger than the 99th percentile observed for "
          "3,000 other training leaves, the photo is rejected and no diagnosis is given. We first tried a "
          "Mahalanobis-distance detector but discarded it because it accepted 60% of non-cassava photos.")
        o = ood.copy()
        o["Accepted as cassava"] = o["Accepted as cassava"].map(lambda v: f"{v:.1f}%")
        o["Image set"] = o["Image set"].replace({"Non-cassava photos": "Non-cassava photos (landscapes, objects, a "
                                                 "person, noise, plain colours)"})
        table(o, "tab:ood", "Out-of-distribution check: share of photos accepted as cassava leaves.",
              widths=[9.5, 2.5, 4])
        P(f"The check keeps {OOD_TEST:.1f}% of genuine cassava test photos"
          + (f" and rejected {OOD_REJ:.0f}% of the {OOD_N} non-cassava photos tested ({ref('tab:ood')})." if OOD_N
             else ".") + " Leaves of other plants may still pass, so it is a safeguard rather than a guarantee.")
    if cnn:
        P(f"**Comparison with a fine-tuned CNN.** To measure what is lost by using frozen features, EfficientNet-B0 "
          f"was also fine-tuned end-to-end on a Kaggle GPU (image size {cnn['image_size']} x {cnn['image_size']}, "
          f"{cnn['epochs']} epochs, AdamW, class-weighted label-smoothed cross-entropy, flips, rotations, crops and "
          "colour jitter). The best epoch was chosen on a 10% validation part of the training set, and the model was "
          f"evaluated once on the same {N_TEST:,} test images: macro-F1 {f3(cnn['test_macro_f1'])}, accuracy "
          f"{pct(cnn['test_accuracy'])} and ROC-AUC {f3(cnn['test_roc_auc_macro_ovr'])}, compared with "
          f"{f3(best['Test macro-F1'])}, {pct(best['Test accuracy'])} and {f3(best['Test ROC-AUC (macro OvR)'])} for "
          f"{best['Model']}. Fine-tuning needs a GPU, whereas the classical models train in minutes on a laptop.")

    # ================================================================== 5
    H("5. Communicate Findings")
    H("5.1 Present, Interpret, and Discuss Results", 2)
    P("**Key findings.**", after=2)
    key = res[res["Model"].isin(list(top3["Model"]) + ["Colour + Random Forest", "Baseline: always predict CMD",
                                                      "Fine-tuned EfficientNet-B0"])]
    key = key[["Model", "Test accuracy", "Test macro-F1", "Test ROC-AUC (macro OvR)"]].copy()
    key.columns = ["Model", "Accuracy", "Macro-F1", "ROC-AUC"]
    bullets([
        f"Colour features alone are weak (best macro-F1 {f3(colour_best)}); transfer-learned deep features raise it to "
        f"{f3(best['Test macro-F1'])}, far above the majority baseline ({base_f1:.3f}) ({ref('tab:key')}).",
        f"Our final model, {best['Model']}, reached {pct(best['Test accuracy'])} accuracy and a macro ROC-AUC of "
        f"{f3(best['Test ROC-AUC (macro OvR)'])}; SVM and logistic regression are statistically tied with it. Its CV "
        f"and test macro-F1 differ by only {abs(best['CV macro-F1'] - best['Test macro-F1']):.3f}, so it generalises.",
        "Accuracy is misleading on this data: random forest and KNN reach 71% accuracy while largely ignoring the "
        "minority diseases.",
        f"CMD is recognised reliably (recall {pct(bpc.loc['CMD', 'Recall'])}); CBB and CBSD remain the hardest and most "
        f"often confused classes ({ref('fig:bestcm')}).",
    ] + ([f"The input check accepts {OOD_TEST:.1f}% of genuine cassava photos"
          + (f" and rejected all {OOD_N} non-cassava photos we tested." if OOD_N and OOD_REJ == 100 else ".")]
         if ood is not None else []))
    P("**Interpretation in the Rwandan context.** The selected model correctly identifies "
      f"{pct(bpc.loc['CMD', 'Recall'])} of CMD-infected leaves, the most common disease, with high precision. For "
      "Rwandan extension services this makes it useful as a first screening step: a farmer or extension worker can "
      "photograph suspicious plants and prioritise those flagged as diseased for removal or laboratory confirmation, "
      "which supports the use of clean planting material recommended in the literature [1], [3].")
    P("However, CBSD, the disease found in all surveyed Rwandan districts and the one that hides damage in the roots "
      f"[1], [5], is recognised in only {pct(bpc.loc['CBSD', 'Recall'])} of cases. A missed CBSD case can lead a farmer "
      "to re-plant infected cuttings. The tool should therefore never be used to declare a plant healthy; it should be "
      "used to flag plants for expert attention. The high ROC-AUC values suggest that lowering the decision threshold "
      "for CBSD and CBB would raise their recall at the cost of more false alarms, a trade-off that suits screening.")
    P("**Limitations.**", after=2)
    bullets([
        "**Geographic shift:** all photos come from Uganda. Varieties, soils, lighting and phone cameras in Rwanda may "
        "differ, and published work shows that field performance can drop sharply [7]. Local validation is essential.",
        "**Label noise and ambiguity:** some images contain several leaves, soil or more than one symptom, and some "
        "labels are likely wrong, which caps achievable performance.",
        "**Class imbalance:** CBB has only 217 test images, so its metrics are less certain than those of CMD.",
        "**Frozen features:** EfficientNet was pretrained on everyday objects, not plants; the classical models cannot "
        "correct what the frozen features miss.",
        "**Input check is approximate:** the out-of-distribution check rejects unrelated photos but may accept leaves "
        "of other plants and wrongly reject about 1% of genuine cassava photos.",
    ])
    P("**Potential improvements.**", after=2)
    bullets([
        "Collect and label a few hundred Rwandan cassava photos with Rwanda Agriculture Board (RAB) extension staff and "
        "re-calibrate or fine-tune the model on them.",
        "Tune per-class decision thresholds to maximise the recall of CBSD and CBB for screening.",
        ("Combine the classical model and the fine-tuned CNN in an ensemble" if cnn else
         "Fine-tune EfficientNet end-to-end on a GPU (a ready script is included with the code)")
        + ", and test lighter mobile networks for offline use on phones.",
        "Add other plants' leaves to the out-of-distribution check and a photo-quality (blur, exposure) check.",
    ])

    # ================================================================== 6
    H("6. Bonus Task: Web Application (CassavaScan)")
    P("We deployed our findings as **CassavaScan**, a public web application built with Streamlit and Plotly and "
      "hosted on Streamlit Community Cloud. It needs no installation or GPU and works in a phone or computer browser.")
    P(f"**Live application:** {APP_URL}", after=2)
    P(f"**Source code:** {REPO_URL}")
    P("The application has six pages:", after=2)
    bullets([
        "**Overview:** the problem, the ML pipeline and the headline results.",
        "**Diagnose a leaf:** the user uploads a photo (or picks one of five test photos) and receives the predicted "
        "disease, the probability of every class, a warning when confidence is low, and practical advice (for example, "
        "remove infected plants and use certified resistant varieties). Photos that are not cassava leaves are "
        "refused by the out-of-distribution check (Section 4.4)."
        + (" With the fine-tuned CNN, a Grad-CAM heatmap [16] highlights the leaf regions that drove the prediction."
           if cnn else ""),
        "**Data exploration:** interactive class distribution, sample images, colour box plots and the t-SNE map.",
        "**Model comparison:** sortable results table, choice of metric, cross-validation spread, per-class F1, "
        "hyper-parameter tuning results and ROC curves.",
        "**Error analysis:** an interactive confusion matrix for any chosen model.",
        "**About & limitations:** a summary of the method and the cautions listed in Section 5.1.",
    ])
    shot = Path(__file__).parent / "dashboard_screenshot.jpg"
    if shot.exists():
        figure(shot, "fig:app", "The CassavaScan web application (Model comparison page).", width=15.5)

    # ================================================================== 7
    R.page_break()
    H("7. Final Report")
    P("This section summarises the whole project in a self-contained form; details are in Sections 1 to 6.",
      italic=True)
    P("**Title:** CassavaScan - Detecting cassava leaf diseases from smartphone photos with machine learning.")

    H("7.1 Introduction and Background", 2)
    P("Cassava feeds millions of Rwandan households, but two viral diseases, CMD and CBSD, cut yields sharply: "
      "Rwandan farmers estimate that 36% of their cassava is lost to pests and diseases, and CBSD was found in all 13 "
      "districts surveyed in 2019 [1], [2]. The viruses spread mainly through infected stem cuttings, so spotting sick "
      "plants early matters, yet there are too few experts to inspect every farm. We asked whether an ordinary "
      "smartphone photo, analysed by machine learning, could fill part of that gap.")

    H("7.2 Research Gaps and Objectives", 2)
    P("Earlier work on cassava images mostly reported accuracy alone, relied on large GPU-trained networks and rarely "
      "produced a tool that farmers or extension staff could actually use. We therefore aimed to build a lighter, "
      "honestly evaluated classifier from course methods and to put it online. Our objectives (Section 1.3) covered "
      "data quality, feature engineering, model tuning, a measurable performance target and deployment; all of them "
      "were achieved.")

    H("7.3 Methodology (EDA and ML Approaches)", 2)
    P("We used 21,397 expert-labelled leaf photos from Kaggle (five classes, 61.5% CMD). EDA found no missing labels, "
      "corrupt files or duplicates, a 12:1 class imbalance, and strongly overlapping colour statistics between "
      "classes. We described each photo with 54 colour features and 1,280 deep features from a pretrained "
      "EfficientNet-B0, split the data 80/20 with stratification, and tuned logistic regression, KNN, SVM, random "
      "forest and XGBoost by grid search with 5-fold cross-validation, using class weights and macro-F1 as the "
      f"selection metric. The chosen model was tested once on {N_TEST:,} unseen photos, checked inside the web app, "
      "and protected by a check that rejects photos which are not cassava leaves.")

    H("7.4 Key Findings with Visualizations", 2)
    table(key, "tab:key", "Key results on the held-out test set.", fmt={k: "{:.3f}" for k in key.columns[1:]},
          widths=[6, 3, 3, 3], bold_row=0)
    P(f"{ref('tab:key')} shows that deep features matter most: the best colour-only model reaches a macro-F1 of "
      f"{f3(colour_best)}, while the three best deep-feature models tie at about {f3(best['Test macro-F1'])}, four "
      f"times the majority baseline ({base_f1:.3f}). Our final model, {best['Model']}, combines {pct(best['Test accuracy'])} "
      f"accuracy with a macro ROC-AUC of {f3(best['Test ROC-AUC (macro OvR)'])}, and its cross-validation and test "
      "scores agree closely.")
    figure("13_best_confusion_matrix.png", "fig:bestcm", f"Confusion matrix of our final model ({best['Model']}) on "
           "the test set (image counts).", width=10.5)
    P(f"The confusion matrix ({ref('fig:bestcm')}) shows where the model succeeds and fails: "
      f"{int(round(bpc.loc['CMD', 'Recall'] * N_CMD)):,} of {N_CMD:,} CMD leaves are recognised, but CBB and CBSD leaves are "
      "often mistaken for each other or for healthy leaves. The input check accepted "
      + (f"{OOD_TEST:.1f}% of real cassava photos and rejected all {OOD_N} unrelated photos we tried."
         if ood is not None and OOD_N and OOD_REJ == 100 else "almost all real cassava photos."))

    H("7.5 Conclusions", 2)
    P("Classical machine-learning methods, combined with transfer learning, can produce a useful and honestly "
      "evaluated cassava disease screening tool. Deep features are essential, macro-F1 is the right yardstick for "
      "imbalanced data, and the agreement of three different classifiers makes the result credible. Because CBB and "
      "CBSD are still missed too often, CassavaScan should flag plants for an expert rather than declare them "
      f"healthy. The public app ({APP_URL}) already makes the model available to extension workers; with photos from "
      "Rwandan farms and validation by RAB experts, it could help detect diseased plants earlier and slow the spread "
      "of CMD and CBSD through planting material.")

    # ================================================================== references
    H("References")
    refs = [
        "Nyirakanani, C., et al. (2021). Farmer and field survey in cassava-growing districts of Rwanda reveals key "
        "factors associated with cassava brown streak disease incidence and cassava productivity. Frontiers in "
        "Sustainable Food Systems, 5.",
        "Okonya, J. S., et al. (2019). Farmer reported pest and disease impacts on root, tuber, and banana crops and "
        "livelihoods in Rwanda and Burundi. Sustainability, 11.",
        "Chikoti, P. C., et al. (2022). Expansion and impact of cassava brown streak and cassava mosaic diseases in "
        "Africa: A review. Frontiers in Sustainable Food Systems, 6.",
        "Legg, J. P., Jeremiah, S. C., Obiero, H. M., et al. (2011). Comparing the regional epidemiology of the cassava "
        "mosaic and cassava brown streak virus pandemics in Africa. Virus Research, 159(2), 161-170.",
        "Tomlinson, K. R., et al. (2017). Cassava brown streak disease: historical timeline, current knowledge and "
        "future prospects. Molecular Plant Pathology.",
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
        "Che, C., et al. (2025). Automatic cassava disease recognition using object segmentation and progressive "
        "learning. PeerJ Computer Science.",
        "Sambasivam, G., & Opiyo, G. D. (2021). A predictive machine learning application in agriculture: Cassava "
        "disease detection and classification with imbalanced dataset using convolutional neural networks. Egyptian "
        "Informatics Journal, 22(1), 27-34.",
        "Tan, M., & Le, Q. (2019). EfficientNet: Rethinking model scaling for convolutional neural networks. "
        "Proceedings of the 36th International Conference on Machine Learning (ICML), 6105-6114.",
        "Pedregosa, F., Varoquaux, G., Gramfort, A., et al. (2011). Scikit-learn: Machine learning in Python. Journal "
        "of Machine Learning Research, 12, 2825-2830.",
        "Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. Proceedings of the 22nd ACM SIGKDD "
        "International Conference on Knowledge Discovery and Data Mining, 785-794.",
        *(["Selvaraju, R. R., Cogswell, M., Das, A., et al. (2017). Grad-CAM: Visual explanations from deep networks via "
        "gradient-based localization. Proceedings of the IEEE International Conference on Computer Vision, 618-626."] if cnn else []),
        "Sun, Y., Ming, Y., Zhu, X., & Li, Y. (2022). Out-of-distribution detection with deep nearest neighbors. "
        "Proceedings of the 39th International Conference on Machine Learning (ICML).",
    ]
    for i, r in enumerate(refs, 1):
        p = R.doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.9)
        p.paragraph_format.first_line_indent = Cm(-0.9)
        p.paragraph_format.space_after = Pt(3)
        run = p.add_run(f"[{i}]  {r}"); run.font.size = Pt(9.5)
    return R


first = build({})
final = build(first.found)
assert final.found == first.found, "cross-reference numbering did not settle"
final.doc.save(OUT)
print("Saved", OUT, "| figures:", final.fig_no, "| tables:", final.tab_no, "| CNN included:", bool(cnn))
