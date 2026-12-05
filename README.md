# Cassava Leaf Disease Detection with Machine Learning

Group PBL project, Machine Learning, Year 4 (due 11 December 2026).

**Problem:** classify a smartphone photo of a cassava leaf into one of 5 classes:
Cassava Bacterial Blight (CBB), Cassava Brown Streak Disease (CBSD),
Cassava Green Mottle (CGM), Cassava Mosaic Disease (CMD) or Healthy.
This is a supervised multi-class image classification problem.

**Data:** Kaggle *Cassava Leaf Disease Classification* (Makerere AI Lab): 21,397 labelled
images from Ugandan farms. The images are read from
`C:\Users\Cyiza\Desktop\Data_Duo\data\cassava` (set in `scripts/config.py`).

## Pipeline

| Step | Script | Where it runs | What it does |
|---|---|---|---|
| 1 | `scripts/01_eda.py` | laptop | Class balance, sample images, size, duplicate and corrupt-file checks, colour statistics |
| 2 | `scripts/02_extract_features.py` | laptop (about 35 min on CPU) | Feature engineering: 54 colour features and 1,280 EfficientNet-B0 features per image |
| 3 | `scripts/03_train_models.py` | laptop | Stratified 80/20 split, GridSearchCV with 5-fold CV, 7 models, test metrics and figures |
| 4 | `scripts/04_save_test_predictions.py` | laptop | Saves every model's test predictions for the dashboard |
| 5 | `kaggle/05_finetune_cnn_kaggle.py` | Kaggle GPU | Fine-tunes EfficientNet-B0 end-to-end on the same split |

## Run

```powershell
.\.venv\Scripts\python.exe scripts\01_eda.py
.\.venv\Scripts\python.exe scripts\02_extract_features.py
.\.venv\Scripts\python.exe scripts\03_train_models.py
```

Outputs are written to `outputs/figures`, `outputs/tables` and `models/`.

## Report

`report/build_report.py` writes `report/CassavaScan_Final_Report.docx` from the result tables and figures.
`report/make_report.ps1` rebuilds it and exports the PDF with Microsoft Word. If the Kaggle CNN files are in
`models/`, the CNN results are included automatically.

```powershell
powershell -ExecutionPolicy Bypass -File report\make_report.ps1
```

## Dashboard

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

