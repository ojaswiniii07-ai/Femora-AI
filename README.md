# Femora AI 🌸

> **Perimenopause Predictor + Cognitive Dynamic Load Scheduler**  
> AI tools to support women in leadership through hormonal health intelligence.

Built on the [MCPhases Dataset](https://physionet.org/content/mcphases/1.0.0/) — physiological, hormonal, and self-reported data for menstrual health tracking with wearables (42 subjects, Fitbit + CGM + daily self-reports).

---

## 🎯 Project Goal

Two AI-powered tools:

### 1. 🔬 Perimenopause Risk Predictor
Flags early hormonal risk signals (elevated LH, low progesterone, estrogen variability) using wearable + hormonal data — years before menopause onset — enabling proactive health management.

### 2. 🧠 Cognitive Dynamic Load Scheduler
Generates a day-by-day **Leadership Performance Index (LPI)** based on menstrual phase, sleep quality, HRV, and self-reported stress. Identifies peak energy windows so women can schedule high-stakes leadership work on their best days — and are protected from unfair evaluation on low-energy days.

---

## 📊 Model Results

### Perimenopause Risk Predictor (Binary)
| Model | Accuracy | ROC-AUC |
|---|---|---|
| Logistic Regression | 86.5% | 0.872 |
| Random Forest | 91.1% | 0.929 |
| LightGBM | 94.4% | 0.968 |
| **XGBoost ✅ Best** | **94.7%** | **0.971** |

### Cognitive Dynamic Load Scheduler (3-class: Low / Medium / High)
| Model | Accuracy | ROC-AUC |
|---|---|---|
| Logistic Regression | 95.5% | 0.991 |
| Random Forest | 96.4% | 0.996 |
| XGBoost | 97.9% | 0.995 |
| **LightGBM ✅ Best** | **98.0%** | **0.997** |

---

## 🗓️ Leadership Performance Index (LPI) by Phase

| Phase | Avg LPI | Recommendation |
|---|---|---|
| 🟢 **Fertility** | 57.2 | ✅ Schedule board meetings, high-visibility work, key decisions |
| 🔵 **Follicular** | 42.2 | 🟡 Suitable for routine leadership & planning tasks |
| 🟠 **Luteal** | 32.7 | 🔴 Protect from critical performance evaluation |
| 🔴 **Menstrual** | 28.0 | 🔴 Recovery window — avoid high-stakes decisions |

---

## 📁 Repository Structure

```
Femora-AI/
├── 03_scripts/
│   ├── 01_preprocessing.py              ← Clean all 23 raw files
│   ├── 02_train_test_split.py           ← 80/20 stratified split
│   ├── 03_train_rf_models.py            ← Random Forest baseline
│   ├── 04_train_compare_models.py       ← LR + XGBoost + LightGBM
│   └── 05_menopause_leadership_predictor.py  ← Menopause age + LPI calendar
├── 04_models/
│   ├── perimenopause_xgboost.joblib     ← ✅ Best perimenopause model
│   ├── cognitive_load_lightgbm.joblib   ← ✅ Best cognitive load model
│   ├── *.joblib                         ← All 8 trained models
│   ├── comparison_perimenopause.png     ← Model comparison charts
│   ├── comparison_cognitive_load.png
│   └── evaluation_report.txt
├── 05_outputs/
│   ├── menopause_age_predictions.csv    ← Per-subject menopause age + CI
│   ├── leadership_calendar.csv          ← Per-day LPI scores (5,659 rows)
│   ├── leadership_summary.csv           ← Phase recommendations per subject
│   ├── lpi_phase_heatmap.png
│   ├── lpi_phase_distribution.png
│   ├── menopause_age_chart.png
│   └── leadership_calendar_sample.png
└── 06_docs/
    ├── README.txt                       ← Original dataset README
    └── LICENSE.txt
```

---

## 🚀 Quick Start

### 1. Get the Dataset
Download from PhysioNet: **https://physionet.org/content/mcphases/1.0.0/**

Place the extracted CSVs in `01_raw_data/`.

### 2. Install Dependencies
```bash
pip install pandas numpy scikit-learn xgboost lightgbm joblib matplotlib seaborn
```

### 3. Run the Pipeline
```bash
python 03_scripts/01_preprocessing.py
python 03_scripts/02_train_test_split.py
python 03_scripts/03_train_rf_models.py
python 03_scripts/04_train_compare_models.py
python 03_scripts/05_menopause_leadership_predictor.py
```

### 4. Use Pre-trained Models Directly
```python
import joblib

# Perimenopause Risk (XGBoost)
xgb_pm = joblib.load("04_models/perimenopause_xgboost.joblib")
risk_pred = xgb_pm.predict(X_new)         # 0=Low Risk, 1=High Risk
risk_prob = xgb_pm.predict_proba(X_new)   # probability scores

# Cognitive Load (LightGBM)
lgbm_cog = joblib.load("04_models/cognitive_load_lightgbm.joblib")
load_pred = lgbm_cog.predict(X_new)       # 0=Low, 1=Medium, 2=High
```

---

## 📦 Dataset Citation

MCPhases — A Dataset of Physiological, Hormonal, and Self-Reported Events and Symptoms for Menstrual Health Tracking with Wearables (v1.0.0)  
https://physionet.org/content/mcphases/1.0.0/

Goldberger, A., Amaral, L., Glass, L., Hausdorff, J., Ivanov, P. C., Mark, R., ... & Stanley, H. E. (2000). PhysioBank, PhysioToolkit, and PhysioNet. *Circulation*, 101(23), e215–e220.
