// Builds CassavaScan_Presentation.pptx from deck_data.json and the project figures.
// Run: ..\.venv\Scripts\python.exe export_data.py ; node build_deck.js
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const ROOT = path.resolve(__dirname, "..");
const FIG = path.join(ROOT, "outputs", "figures");
const D = JSON.parse(fs.readFileSync(path.join(__dirname, "deck_data.json"), "utf8"));
const OUT = path.join(__dirname, "CassavaScan_Presentation.pptx");

const THEME = {
  name: "CassavaScan",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1F2A24", lt1: "FFFFFF", dk2: "14452F", lt2: "EAF3E6",
    accent1: "2E7D32", accent2: "E9B949", accent3: "8D6E63", accent4: "7FB77E",
    accent5: "C0392B", accent6: "5D7A8C", hlink: "2E7D32", folHlink: "14452F",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
pres.title = "CassavaScan - Machine Learning PBL";
pres.author = "ML Group, University of Rwanda";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

// ------------------------------------------------------------- layouts
pres.defineSlideMaster({
  title: "DARK_TITLE",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.2, w: 9.2, h: 1.4, fontSize: 54,
        bold: true, color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.75, w: 9.2, h: 1.2, fontSize: 22,
        color: C.background2, valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.85, fontSize: 32,
        bold: true, color: C.text2, valign: "middle", margin: 0 }, text: "" } },
    { text: { text: "CassavaScan  |  Machine Learning PBL", options: { x: 0.6, y: 7.0, w: 6, h: 0.3, fontSize: 10,
        color: C.accent6, margin: 0 } } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent6, align: "right" },
});

// ------------------------------------------------------------- helpers
async function icon(name, hex, size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(fa[name], { color: "#" + hex, size: String(size) }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}
async function fitImage(slide, file, x, y, w, h, name) {
  const m = await sharp(file).metadata();
  const r = Math.min(w / m.width, h / m.height);
  const iw = m.width * r, ih = m.height * r;
  slide.addImage({ path: file, x: x + (w - iw) / 2, y: y + (h - ih) / 2, w: iw, h: ih, objectName: name,
    altText: name });
  return { x: x + (w - iw) / 2, y: y + (h - ih) / 2, w: iw, h: ih };
}
async function iconCircle(slide, name, x, y, d, fill, fg, objName) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill },
    objectName: objName + " circle" });
  slide.addImage({ data: await icon(name, fg), x: x + d * 0.25, y: y + d * 0.25, w: d * 0.5, h: d * 0.5,
    objectName: objName + " icon", altText: "" });
}
function card(slide, x, y, w, h, objName, fill = C.background2) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.12, fill: { color: fill },
    line: { color: fill }, objectName: objName });
}
const T = (slide, text, opts) => slide.addText(text, { isTextBox: true, margin: 0, ...opts });
const f3 = (v) => Number(v).toFixed(3);
const pct = (v) => (100 * Number(v)).toFixed(1) + "%";
const best = D.models[0];
const bpc = Object.fromEntries(D.best_perclass.map((r) => [r.Class, r]));
const SECTIONS = ["Introduction", "Data and method", "Results", "Demo and conclusion"];
const sec = {};
function newSlide(master, section) {
  if (!sec[section]) { pres.addSection({ title: section }); sec[section] = true; }
  return pres.addSlide({ masterName: master, sectionTitle: section });
}

(async () => {
  // ============================================================ 1. Title
  let s = newSlide("DARK_TITLE", SECTIONS[0]);
  s.addText("CassavaScan", { placeholder: "title" });
  s.addText("Detecting cassava leaf diseases from smartphone photos with machine learning", { placeholder: "body" });
  T(s, "Machine Learning  |  Group Project-Based Learning  |  University of Rwanda", { x: 0.8, y: 5.6, w: 9, h: 0.4,
    fontSize: 16, color: C.accent2 });
  T(s, "Lecturer: Prof. Nzabanita Joseph  |  December 2026", { x: 0.8, y: 6.05, w: 9, h: 0.4, fontSize: 16,
    color: C.background2 });
  s.addShape(pres.shapes.OVAL, { x: 9.9, y: 1.6, w: 3.2, h: 3.2, fill: { color: HEX.accent1 }, line: { color: HEX.accent1 },
    objectName: "leaf circle" });
  s.addImage({ data: await icon("FaLeaf", HEX.accent2), x: 10.7, y: 2.4, w: 1.6, h: 1.6, objectName: "leaf icon", altText: "" });
  s.addNotes("Good morning. Our project is CassavaScan: a machine-learning system that recognises cassava leaf diseases " +
    "from an ordinary smartphone photo. We will present the problem, the data, our ML methodology, the results, and a " +
    "live demo of the web application.");

  // ============================================================ 2. Problem
  s = newSlide("CONTENT", SECTIONS[0]);
  s.addText("Cassava diseases threaten a key Rwandan staple", { placeholder: "title" });
  const stats = [
    ["3rd", "most consumed staple food in Rwanda", "[1]"],
    ["36%", "cassava loss to pests and diseases estimated by Rwandan farmers", "[2]"],
    ["13 / 13", "surveyed Rwandan districts had CBSD in 2019", "[1]"],
    ["70%", "of the harvest can be lost to CBSD in the worst-hit parts of Africa", "[3]"],
  ];
  for (let i = 0; i < 4; i++) {
    const x = 0.6 + i * 3.08;
    card(s, x, 1.55, 2.8, 2.9, "stat card " + (i + 1));
    T(s, stats[i][0], { x: x + 0.25, y: 1.8, w: 2.3, h: 1.0, fontSize: 40, bold: true, color: C.accent1,
      fontFace: THEME.headFontFace });
    T(s, stats[i][1], { x: x + 0.25, y: 2.85, w: 2.3, h: 1.1, fontSize: 15, color: C.text1, valign: "top" });
    T(s, stats[i][2], { x: x + 0.25, y: 3.95, w: 2.3, h: 0.3, fontSize: 10, color: C.accent6 });
  }
  await iconCircle(s, "FaUserMd", 0.6, 4.95, 0.9, HEX.accent2, HEX.dk2, "expert");
  T(s, [{ text: "The bottleneck is diagnosis. ", options: { bold: true, color: C.text2 } },
        { text: "Farmers must spot and remove infected plants and avoid replanting infected cuttings, but expert " +
          "extension staff are scarce and the diseases look alike to untrained eyes.", options: { color: C.text1 } }],
    { x: 1.75, y: 4.9, w: 10.9, h: 1.0, fontSize: 17, valign: "middle" });
  T(s, "Sources: [1] Nyirakanani et al., 2021; [2] Okonya et al., 2019; [3] Chikoti et al., 2022", { x: 0.6, y: 6.45,
    w: 12, h: 0.3, fontSize: 10, color: C.accent6 });
  s.addNotes("Cassava is the third most consumed staple in Rwanda. Farmers estimate that about a third of the crop is " +
    "lost to pests and diseases, and a 2019 survey found cassava brown streak disease in every district surveyed. " +
    "Control depends on early recognition, but experts are few. That is the gap we address.");

  // ============================================================ 3. ML framing
  s = newSlide("CONTENT", SECTIONS[0]);
  s.addText("From a field problem to a machine-learning problem", { placeholder: "title" });
  const framing = [
    ["FaMobileAlt", "Input", "An 800 x 600 smartphone photo of a cassava leaf"],
    ["FaProjectDiagram", "Task", "Supervised multi-class classification (5 classes)"],
    ["FaTags", "Output", "Probability of CBB, CBSD, CGM, CMD or Healthy"],
    ["FaBalanceScale", "Main metric", "Macro-F1: every disease counts equally, despite imbalance"],
  ];
  for (let i = 0; i < 4; i++) {
    const y = 1.5 + i * 1.3;
    await iconCircle(s, framing[i][0], 0.6, y, 0.95, HEX.accent1, "FFFFFF", framing[i][1]);
    T(s, framing[i][1], { x: 1.8, y: y, w: 5.2, h: 0.4, fontSize: 20, bold: true, color: C.text2 });
    T(s, framing[i][2], { x: 1.8, y: y + 0.42, w: 5.2, h: 0.6, fontSize: 16, color: C.text1, valign: "top" });
  }
  await fitImage(s, path.join(FIG, "02_sample_images.png"), 7.4, 1.3, 5.4, 5.55, "sample leaf images");
  s.addNotes("We translate the problem into supervised multi-class classification. The input is a leaf photo, the " +
    "output is a probability for each of the five classes. Because the classes are imbalanced, our main metric is " +
    "macro-F1, which gives the rare diseases the same weight as the common one. On the right are real examples.");

  // ============================================================ 4. Objectives
  s = newSlide("CONTENT", SECTIONS[0]);
  s.addText("Six measurable objectives", { placeholder: "title" });
  const objs = [
    ["FaSearch", "O1  Explore the data", "Check quality and class balance of 21,397 images"],
    ["FaCogs", "O2  Engineer features", "Compare colour features with deep CNN features"],
    ["FaSlidersH", "O3  Tune 5+ algorithms", "5-fold stratified CV, selection by macro-F1"],
    ["FaBullseye", "O4  Beat the baseline", "Far above macro-F1 0.15; ROC-AUC of at least 0.90"],
    ["FaBrain", "O5  Compare with a CNN", "Fine-tuned EfficientNet-B0 on the same test set"],
    ["FaLaptopCode", "O6  Deploy a web app", "Interactive CassavaScan dashboard"],
  ];
  for (let i = 0; i < 6; i++) {
    const col = i % 3, row = Math.floor(i / 3);
    const x = 0.6 + col * 4.1, y = 1.55 + row * 2.6;
    card(s, x, y, 3.8, 2.3, "objective " + (i + 1));
    await iconCircle(s, objs[i][0], x + 0.3, y + 0.3, 0.8, HEX.accent1, "FFFFFF", "objective " + (i + 1));
    T(s, objs[i][1], { x: x + 1.3, y: y + 0.3, w: 2.35, h: 0.8, fontSize: 18, bold: true, color: C.text2, valign: "middle" });
    T(s, objs[i][2], { x: x + 0.3, y: y + 1.25, w: 3.25, h: 0.85, fontSize: 15, color: C.text1, valign: "top" });
  }
  s.addNotes("These are our six objectives. Each one is measurable, and we come back to them in the conclusion.");

  // ============================================================ 5. Data
  s = newSlide("CONTENT", SECTIONS[1]);
  s.addText("21,397 labelled field photos, heavily imbalanced", { placeholder: "title" });
  s.addChart(pres.charts.BAR, [{ name: "Images", labels: D.classes.map((c) => c.code), values: D.classes.map((c) => c.Images) }], {
    x: 0.6, y: 1.4, w: 7.2, h: 5.0, barDir: "col", objectName: "class distribution chart",
    chartColors: [HEX.accent4, HEX.accent4, HEX.accent4, HEX.accent1, HEX.accent4],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 13, dataLabelColor: HEX.dk1, dataLabelFormatCode: "#,##0",
    dataLabelFontFace: "+mn-lt", catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", titleFontFace: "+mn-lt",
    catAxisLabelFontSize: 14, valAxisLabelFontSize: 12, catAxisLabelColor: HEX.dk1, valAxisLabelColor: HEX.accent6,
    valGridLine: { color: "D9E4DC", size: 0.5 }, catGridLine: { style: "none" }, showLegend: false,
    showTitle: true, title: "Images per class (CMD = 61.5%)", titleFontSize: 16, titleColor: HEX.dk2,
    valAxisLabelFormatCode: "#,##0",
  });
  const checks = [
    ["0", "missing labels"], ["0", "corrupt files"], ["0", "duplicate images (MD5)"], ["800 x 600", "every image"],
    ["12 : 1", "imbalance, CMD vs CBB"],
  ];
  for (let i = 0; i < checks.length; i++) {
    const y = 1.45 + i * 0.98;
    card(s, 8.3, y, 4.4, 0.82, "quality check " + (i + 1), i === 4 ? "FBF1D3" : C.background2);
    T(s, checks[i][0], { x: 8.5, y: y, w: 1.6, h: 0.82, fontSize: 22, bold: true, color: i === 4 ? C.accent3 : C.accent1,
      valign: "middle", fontFace: THEME.headFontFace });
    T(s, checks[i][1], { x: 10.15, y: y, w: 2.45, h: 0.82, fontSize: 15, color: C.text1, valign: "middle" });
  }
  T(s, "Source: Kaggle Cassava Leaf Disease Classification, Makerere University AI Lab (photos from Ugandan farms, " +
    "labelled by NaCRRI experts)", { x: 0.6, y: 6.5, w: 12.1, h: 0.35, fontSize: 11, color: C.accent6 });
  s.addNotes("Our data are 21,397 expert-labelled photos from the Kaggle Cassava Leaf Disease competition. The data " +
    "are clean: no missing labels, no corrupt files and no duplicates. The main challenge is imbalance: CMD is 61.5% " +
    "of images, twelve times more than CBB. A model that always says CMD would already be 61.5% accurate, which is " +
    "why accuracy alone is misleading here.");

  // ============================================================ 6. Pipeline
  s = newSlide("CONTENT", SECTIONS[1]);
  s.addText("Our machine-learning pipeline", { placeholder: "title" });
  const steps = [
    ["FaBroom", "EDA and cleaning", "Quality checks, colour statistics, outliers kept"],
    ["FaCogs", "Feature engineering", "54 colour + 1,280 deep features per image"],
    ["FaRandom", "Stratified split", "80% train (17,117) / 20% test (4,280)"],
    ["FaSlidersH", "Tuning", "GridSearchCV, 5-fold CV, macro-F1"],
    ["FaClipboardCheck", "Evaluation", "Test set used once: F1, ROC, confusion"],
    ["FaLaptopCode", "Deployment", "CassavaScan web dashboard"],
  ];
  for (let i = 0; i < 6; i++) {
    const x = 0.6 + i * 2.07;
    card(s, x, 1.7, 1.85, 4.3, "pipeline step " + (i + 1));
    T(s, String(i + 1), { x: x, y: 1.85, w: 1.85, h: 0.5, fontSize: 22, bold: true, color: C.accent2, align: "center",
      fontFace: THEME.headFontFace });
    await iconCircle(s, steps[i][0], x + 0.45, 2.45, 0.95, HEX.accent1, "FFFFFF", "step " + (i + 1));
    T(s, steps[i][1], { x: x + 0.12, y: 3.6, w: 1.61, h: 0.8, fontSize: 16, bold: true, color: C.text2, align: "center",
      valign: "top" });
    T(s, steps[i][2], { x: x + 0.12, y: 4.45, w: 1.61, h: 1.4, fontSize: 14, color: C.text1, align: "center", valign: "top" });
    if (i < 5) {
      s.addImage({ data: await icon("FaChevronRight", HEX.accent2), x: x + 1.87, y: 3.7, w: 0.18, h: 0.3,
        objectName: "arrow " + (i + 1), altText: "" });
    }
  }
  T(s, "All preprocessing (scaling, PCA) is fitted inside each training fold, so no test information leaks into training.",
    { x: 0.6, y: 6.25, w: 12.1, h: 0.45, fontSize: 15, italic: true, color: C.accent6 });
  s.addNotes("This is our end-to-end pipeline. The key design rule is that the test set is touched only once, at the " +
    "very end, and all preprocessing is fitted inside cross-validation folds, so our test results are honest.");

  // ============================================================ 7. Features
  s = newSlide("CONTENT", SECTIONS[1]);
  s.addText("Turning photos into numbers the models can learn from", { placeholder: "title" });
  const feats = [
    ["FaPalette", "Colour features (54)", ["16-bin histograms of hue, saturation, brightness", "Mean and spread of R, G, B",
      "Easy to interpret: yellow-green hues matter most"]],
    ["FaBrain", "Deep features (1,280)", ["EfficientNet-B0 pretrained on ImageNet", "Transfer learning: network not retrained",
      "PCA to 256 components (78% of variance) for SVM and XGBoost"]],
  ];
  for (let i = 0; i < 2; i++) {
    const x = 0.6 + i * 4.15;
    card(s, x, 1.5, 3.9, 4.0, "feature card " + (i + 1));
    await iconCircle(s, feats[i][0], x + 0.3, 1.75, 0.85, i ? HEX.accent1 : HEX.accent2, i ? "FFFFFF" : HEX.dk2, feats[i][1]);
    T(s, feats[i][1], { x: x + 1.3, y: 1.75, w: 2.5, h: 0.85, fontSize: 19, bold: true, color: C.text2, valign: "middle" });
    T(s, feats[i][2].map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < 2 } })),
      { x: x + 0.3, y: 2.85, w: 3.35, h: 2.5, fontSize: 15, color: C.text1, valign: "top", paraSpaceAfter: 10 });
  }
  card(s, 0.6, 5.75, 8.05, 0.9, "feature result", "FBF1D3");
  T(s, [{ text: "Result: ", options: { bold: true, color: C.text2 } },
        { text: "deep features lift the best macro-F1 from 0.35 (colour) to " + f3(best["Test macro-F1"]),
          options: { color: C.text1 } }], { x: 0.85, y: 5.75, w: 7.6, h: 0.9, fontSize: 16, valign: "middle" });
  await fitImage(s, path.join(FIG, "06_tsne_features.png"), 9.0, 1.45, 3.75, 4.3, "t-SNE map of deep features");
  T(s, "t-SNE of deep features: classes overlap, so the task is genuinely hard", { x: 9.0, y: 5.85, w: 3.75, h: 0.6,
    fontSize: 12, italic: true, color: C.accent6, align: "center" });
  s.addNotes("Classical algorithms need fixed-length numeric vectors, so we engineered two feature sets. Colour " +
    "features are simple and interpretable. Deep features come from EfficientNet-B0 pretrained on ImageNet: we use " +
    "the network as a feature extractor without retraining it. The t-SNE map shows the classes overlap a lot.");

  // ============================================================ 8. Models
  s = newSlide("CONTENT", SECTIONS[1]);
  s.addText("Five algorithms, tuned the same fair way", { placeholder: "title" });
  const algs = [
    ["Logistic Regression", "Linear baseline with L2 regularisation", "CNN + Logistic Regression"],
    ["K-Nearest Neighbours", "Similar leaves lie close in feature space", "CNN + KNN"],
    ["SVM (RBF kernel)", "Flexible non-linear margin", "CNN + SVM (RBF)"],
    ["Random Forest", "Bagged decision trees", "CNN + Random Forest"],
    ["XGBoost", "Gradient-boosted trees", "CNN + XGBoost"],
  ];
  const byName = Object.fromEntries(D.models.map((m) => [m.Model, m]));
  for (let i = 0; i < 5; i++) {
    const x = 0.6 + i * 2.47, m = byName[algs[i][2]];
    const isBest = algs[i][2] === D.best;
    card(s, x, 1.5, 2.25, 3.9, "algorithm " + (i + 1), isBest ? "FBF1D3" : C.background2);
    T(s, algs[i][0], { x: x + 0.18, y: 1.68, w: 1.9, h: 0.8, fontSize: 17, bold: true, color: C.text2, valign: "top" });
    T(s, algs[i][1], { x: x + 0.18, y: 2.5, w: 1.9, h: 0.85, fontSize: 14, color: C.text1, valign: "top" });
    T(s, "Selected", { x: x + 0.18, y: 3.4, w: 1.9, h: 0.3, fontSize: 11, color: C.accent6 });
    T(s, m["Best hyper-parameters"].replace(/, /g, "\n"), { x: x + 0.18, y: 3.7, w: 1.9, h: 0.6, fontSize: 12,
      color: C.text1, valign: "top", fontFace: "Calibri" });
    T(s, "CV macro-F1 " + f3(m["CV macro-F1"]), { x: x + 0.18, y: 4.85, w: 1.9, h: 0.35, fontSize: 14, bold: true,
      color: isBest ? C.accent3 : C.accent1 });
  }
  card(s, 0.6, 5.7, 12.1, 0.95, "tuning setup");
  await iconCircle(s, "FaSlidersH", 0.8, 5.83, 0.7, HEX.accent1, "FFFFFF", "tuning");
  T(s, "GridSearchCV  |  5-fold stratified cross-validation on 17,117 training images  |  scored by macro-F1  |  " +
    "class weights for imbalance  |  + 2 colour-feature baselines = 7 models", { x: 1.7, y: 5.7, w: 10.8, h: 0.95,
    fontSize: 15, color: C.text2, valign: "middle" });
  s.addNotes("We compared five algorithms from the course, each tuned with grid search and five-fold stratified " +
    "cross-validation, choosing the hyper-parameters with the best macro-F1. Imbalance was handled with class weights. " +
    "Together with two colour-feature baselines that gives seven models.");

  // ============================================================ 9. Results chart
  s = newSlide("CONTENT", SECTIONS[2]);
  s.addText("Deep features nearly double performance", { placeholder: "title" });
  const rows = D.models.map((m) => [m.Model, m["Test macro-F1"]]);
  if (D.cnn) rows.push(["Fine-tuned EfficientNet-B0", D.cnn.test_macro_f1]);
  rows.push(["Baseline: always CMD", 0.152]);
  rows.sort((a, b) => a[1] - b[1]);
  s.addChart(pres.charts.BAR, [{ name: "Test macro-F1", labels: rows.map((r) => r[0]), values: rows.map((r) => r[1]) }], {
    x: 0.6, y: 1.35, w: 8.0, h: 5.35, barDir: "bar", objectName: "model comparison chart",
    chartColors: rows.map((r) => r[0] === D.best ? HEX.accent2 : r[0].startsWith("Baseline") ? "B0BEC5" :
      r[0].startsWith("Colour") ? HEX.accent4 : HEX.accent1),
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 13, dataLabelColor: HEX.dk1, dataLabelFormatCode: "0.000",
    dataLabelFontFace: "+mn-lt", catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", titleFontFace: "+mn-lt",
    catAxisLabelFontSize: 13, valAxisLabelFontSize: 12, catAxisLabelColor: HEX.dk1, valAxisLabelColor: HEX.accent6,
    valAxisMinVal: 0, valAxisMaxVal: 1, valAxisMajorUnit: 0.2,
    valGridLine: { color: "D9E4DC", size: 0.5 }, catGridLine: { style: "none" }, showLegend: false,
    showTitle: true, title: "Macro-F1 on the held-out test set (4,280 images)", titleFontSize: 16, titleColor: HEX.dk2,
  });
  card(s, 9.0, 1.45, 3.7, 5.2, "best model callout");
  T(s, "Best classical model", { x: 9.25, y: 1.65, w: 3.2, h: 0.35, fontSize: 14, color: C.accent6 });
  T(s, D.best, { x: 9.25, y: 2.0, w: 3.2, h: 0.45, fontSize: 19, bold: true, color: C.text2 });
  const kpis = [[f3(best["Test macro-F1"]), "macro-F1"], [pct(best["Test accuracy"]), "accuracy"],
    [f3(best["Test ROC-AUC (macro OvR)"]), "macro ROC-AUC"]];
  for (let i = 0; i < 3; i++) {
    T(s, kpis[i][0], { x: 9.25, y: 2.65 + i * 1.12, w: 3.2, h: 0.7, fontSize: 36, bold: true, color: C.accent1,
      fontFace: THEME.headFontFace });
    T(s, kpis[i][1], { x: 9.25, y: 3.3 + i * 1.12, w: 3.2, h: 0.35, fontSize: 14, color: C.text1 });
  }
  T(s, "XGBoost, SVM and logistic regression are tied within CV noise (about 0.01)", { x: 9.25, y: 5.95, w: 3.2, h: 0.6,
    fontSize: 12, italic: true, color: C.accent6 });
  s.addNotes(`With colour features the best macro-F1 is only about 0.35. Deep features raise it to ${f3(best["Test macro-F1"])}. ` +
    "XGBoost, SVM and logistic regression are statistically tied; we selected XGBoost by our pre-defined rule, highest " +
    "cross-validation macro-F1. Random forest and KNN reach about 71% accuracy but under 0.49 macro-F1, because they " +
    "predict CMD for most images." + (D.cnn ? ` The fine-tuned CNN reaches ${f3(D.cnn.test_macro_f1)}.` : ""));

  // ============================================================ 10. Confusion
  s = newSlide("CONTENT", SECTIONS[2]);
  s.addText("CMD is recognised reliably; CBB and CBSD are hardest", { placeholder: "title" });
  await fitImage(s, path.join(FIG, "13_best_confusion_matrix.png"), 0.6, 1.35, 6.4, 5.4, "confusion matrix of best model");
  const order = ["CMD", "CGM", "CBSD", "Healthy", "CBB"];
  T(s, "F1 score per class (test set)", { x: 7.5, y: 1.45, w: 5.2, h: 0.4, fontSize: 16, bold: true, color: C.text2 });
  for (let i = 0; i < 5; i++) {
    const c = order[i], f = bpc[c].F1, y = 2.0 + i * 0.62;
    T(s, c, { x: 7.5, y, w: 1.1, h: 0.45, fontSize: 15, bold: true, color: C.text1, valign: "middle" });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.65, y: y + 0.08, w: 3.2, h: 0.3, rectRadius: 0.08,
      fill: { color: C.background2 }, line: { color: C.background2 }, objectName: c + " track" });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.65, y: y + 0.08, w: Math.max(0.2, 3.2 * f), h: 0.3, rectRadius: 0.08,
      fill: { color: f > 0.8 ? HEX.accent1 : f > 0.5 ? HEX.accent4 : HEX.accent2 }, line: { type: "none" },
      objectName: c + " bar" });
    T(s, f.toFixed(2), { x: 11.95, y, w: 0.75, h: 0.45, fontSize: 15, color: C.text1, valign: "middle", align: "right" });
  }
  card(s, 7.5, 5.2, 5.2, 1.45, "insight");
  T(s, [{ text: "Why: ", options: { bold: true, color: C.text2 } },
        { text: "CBB has the fewest images, and 25% of CBB leaves were called Healthy. CGM is confused with CMD (22%) " +
          "because both cause yellow mottling.", options: { color: C.text1 } }],
    { x: 7.7, y: 5.25, w: 4.85, h: 1.35, fontSize: 14, valign: "middle" });
  s.addNotes("The confusion matrix shows where the model succeeds and fails. CMD, the most common disease, has an F1 " +
    "near 0.89. CBB is hardest: it is the rarest class and is often confused with healthy leaves or CBSD.");

  // ============================================================ 11. Validation
  s = newSlide("CONTENT", SECTIONS[2]);
  s.addText("The results are stable and generalise to unseen photos", { placeholder: "title" });
  const val = [
    ["FaSyncAlt", `${f3(best["CV macro-F1"])} ± ${D.best_cv_sd.toFixed(3)}`, "5-fold cross-validation macro-F1"],
    ["FaCheckCircle", f3(best["Test macro-F1"]), `test macro-F1: only ${Math.abs(best["CV macro-F1"] - best["Test macro-F1"]).toFixed(3)} below CV, so no over-fitting`],
    ["FaChartLine", "0.89 - 0.93", "ROC-AUC per class (one-vs-rest)"],
  ];
  for (let i = 0; i < 3; i++) {
    const y = 1.5 + i * 1.75;
    card(s, 0.6, y, 6.2, 1.5, "validation " + (i + 1));
    await iconCircle(s, val[i][0], 0.85, y + 0.32, 0.85, HEX.accent1, "FFFFFF", "validation " + (i + 1));
    T(s, val[i][1], { x: 1.95, y: y + 0.12, w: 4.7, h: 0.7, fontSize: 30, bold: true, color: C.text2,
      fontFace: THEME.headFontFace, valign: "middle" });
    T(s, val[i][2], { x: 1.95, y: y + 0.8, w: 4.7, h: 0.6, fontSize: 14, color: C.text1, valign: "top" });
  }
  await fitImage(s, path.join(FIG, "14_best_roc_curves.png"), 7.2, 1.4, 5.5, 5.3, "ROC curves of best model");
  s.addNotes("We validated in three ways: the five cross-validation folds agree closely, the test score is within " +
    "about one standard deviation of the CV estimate, and the ROC curves show strong ranking for every class.");

  // ============================================================ 12. CNN (optional)
  if (D.cnn) {
    s = newSlide("CONTENT", SECTIONS[2]);
    s.addText("Fine-tuning the CNN end-to-end goes further", { placeholder: "title" });
    const cmp = [["Macro-F1", best["Test macro-F1"], D.cnn.test_macro_f1], ["Accuracy", best["Test accuracy"], D.cnn.test_accuracy],
      ["Balanced accuracy", best["Test balanced accuracy"], D.cnn.test_balanced_accuracy],
      ["ROC-AUC", best["Test ROC-AUC (macro OvR)"], D.cnn.test_roc_auc_macro_ovr]];
    s.addChart(pres.charts.BAR, [
      { name: D.best, labels: cmp.map((r) => r[0]), values: cmp.map((r) => r[1]) },
      { name: "Fine-tuned EfficientNet-B0", labels: cmp.map((r) => r[0]), values: cmp.map((r) => r[2]) }], {
      x: 0.6, y: 1.35, w: 8.0, h: 5.3, barDir: "col", barGrouping: "clustered", objectName: "cnn comparison chart",
      chartColors: [HEX.accent4, HEX.accent1], showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 12,
      dataLabelColor: HEX.dk1, dataLabelFormatCode: "0.000", dataLabelFontFace: "+mn-lt", catAxisLabelFontFace: "+mn-lt",
      valAxisLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt", titleFontFace: "+mn-lt", catAxisLabelFontSize: 14,
      valAxisLabelFontSize: 12, catAxisLabelColor: HEX.dk1, valAxisLabelColor: HEX.accent6, valAxisMinVal: 0,
      valAxisMaxVal: 1, valGridLine: { color: "D9E4DC", size: 0.5 }, catGridLine: { style: "none" },
      showLegend: true, legendPos: "b", legendFontSize: 13, showTitle: true, title: "Same 4,280 test images",
      titleFontSize: 16, titleColor: HEX.dk2 });
    card(s, 9.0, 1.45, 3.7, 5.2, "cnn notes");
    T(s, [{ text: "Trade-off", options: { bold: true, color: C.text2, breakLine: true } },
          { text: "Fine-tuning adapts the filters to cassava symptoms but needs a GPU (about 1 hour on Kaggle). The " +
            "classical models train in minutes on a laptop CPU.", options: { color: C.text1 } }],
      { x: 9.25, y: 1.7, w: 3.2, h: 4.7, fontSize: 15, valign: "top", paraSpaceAfter: 8 });
    s.addNotes("For comparison we fine-tuned EfficientNet-B0 end-to-end on a Kaggle GPU, on exactly the same test images.");
  }

  // ============================================================ 13. Demo
  s = newSlide("CONTENT", SECTIONS[3]);
  s.addText("Live demo: the CassavaScan web app", { placeholder: "title" });
  const shot = path.join(ROOT, "report", "dashboard_screenshot.jpg");
  const box = await fitImage(s, shot, 0.6, 1.4, 7.6, 4.9, "CassavaScan screenshot");
  const demo = [["FaUpload", "Upload a leaf photo"], ["FaStethoscope", "See the disease and confidence"],
    ["FaInfoCircle", "Read practical advice"], ["FaChartBar", "Explore data, models and errors"]];
  for (let i = 0; i < 4; i++) {
    const y = 1.5 + i * 1.05;
    await iconCircle(s, demo[i][0], 8.7, y, 0.75, HEX.accent1, "FFFFFF", "demo " + (i + 1));
    T(s, demo[i][1], { x: 9.65, y, w: 3.1, h: 0.75, fontSize: 17, color: C.text1, valign: "middle" });
  }
  card(s, 8.7, 5.85, 4.0, 0.85, "url card", "FBF1D3");
  T(s, D.app_url ? [{ text: D.app_url, options: { hyperlink: { url: D.app_url }, color: C.text2, bold: true } }]
      : "Run locally: streamlit run app.py", { x: 8.85, y: 5.85, w: 3.7, h: 0.85, fontSize: 14, valign: "middle",
      color: C.text2, bold: true });
  s.addNotes("Now a live demo. We upload a leaf photo, the app predicts the disease with a confidence bar and gives " +
    "advice. Other pages let you explore the data, compare models and inspect the confusion matrix of any model.");

  // ============================================================ 14. Impact & limitations
  s = newSlide("CONTENT", SECTIONS[3]);
  s.addText("What it means for Rwanda, and its limits", { placeholder: "title" });
  const cols = [
    ["FaSeedling", "Potential impact", HEX.accent1, [
      `Screens CMD reliably (${pct(bpc.CMD.Recall)} recall) from a phone photo`,
      "Helps RAB extension staff prioritise plants to remove or test",
      "Supports the use of clean planting material",
      "Runs on a laptop: no GPU needed for the classical model"]],
    ["FaExclamationTriangle", "Limitations", HEX.accent2, [
      "Photos are from Uganda; must be validated on Rwandan fields",
      `CBSD recall only ${pct(bpc.CBSD.Recall)}: a screening tool, not a diagnosis`,
      "Some labels are noisy or ambiguous",
      "No 'not a cassava leaf' class yet"]],
  ];
  for (let i = 0; i < 2; i++) {
    const x = 0.6 + i * 6.2;
    card(s, x, 1.5, 5.9, 4.05, cols[i][1]);
    await iconCircle(s, cols[i][0], x + 0.3, 1.75, 0.85, cols[i][2], i ? HEX.dk2 : "FFFFFF", cols[i][1]);
    T(s, cols[i][1], { x: x + 1.35, y: 1.75, w: 4.3, h: 0.85, fontSize: 22, bold: true, color: C.text2, valign: "middle" });
    T(s, cols[i][3].map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < 3 } })),
      { x: x + 0.35, y: 2.9, w: 5.25, h: 2.55, fontSize: 16, color: C.text1, valign: "top", paraSpaceAfter: 12 });
  }
  card(s, 0.6, 5.8, 12.1, 0.85, "key message", "FBF1D3");
  T(s, [{ text: "Key message: ", options: { bold: true, color: C.text2 } },
        { text: "use CassavaScan to flag plants for an expert, never to declare a plant healthy.",
          options: { color: C.text1 } }], { x: 0.85, y: 5.8, w: 11.6, h: 0.85, fontSize: 17, valign: "middle" });
  s.addNotes("The tool could help extension services screen plants quickly, especially for CMD. But we are honest " +
    "about the limits: the data come from Uganda, CBSD recall is low, so the app should flag plants for experts, not " +
    "declare them healthy.");

  // ============================================================ 15. Conclusion
  s = newSlide("DARK_TITLE", SECTIONS[3]);
  s.addText("Conclusions", { placeholder: "title" });
  s.addText("Transfer-learned features + classical ML give a useful, honest screening tool", { placeholder: "body" });
  const take = [
    `Deep features nearly double macro-F1 versus colour features (0.35 to ${f3(best["Test macro-F1"])})`,
    "Macro-F1, not accuracy, reveals which models really detect minority diseases",
    "Next: Rwandan field photos, per-class thresholds for CBSD/CBB, offline mobile version",
  ];
  T(s, take.map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < 2 } })),
    { x: 0.8, y: 5.0, w: 9.2, h: 1.7, fontSize: 16, color: C.background1, valign: "top", paraSpaceAfter: 6 });
  T(s, "Thank you - questions?", { x: 9.9, y: 6.2, w: 3.0, h: 0.5, fontSize: 18, bold: true, color: C.accent2,
    align: "right" });
  s.addNotes("To conclude: transfer learning plus classical machine learning gives a useful screening tool, macro-F1 " +
    "was essential to judge models fairly, and the next step is validation with Rwandan field photos. Thank you; we " +
    "welcome your questions.");

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("Saved", OUT);
})().catch((e) => { console.error(e); process.exit(1); });
