# ♛ Project Femora — The Neurochemical Digital Twin 🌸

> **Perimenopause Predictor + Cognitive Dynamic Load Scheduler**  
> **Forging The Empire of Tomorrow** | Built for **Hack-4-Crown** by **Team Infinite Loop**

[![React](https://img.shields.io/badge/React-19.0-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-6.0-646CFF?logo=vite&logoColor=white)](https://vitejs.dev/)
[![ML-Accuracy](https://img.shields.io/badge/XGBoost-94.7%25%20ROC--AUC-success)](#-model-results)
[![Privacy](https://img.shields.io/badge/Privacy-Zero--Knowledge-brightgreen)](#-architecture--zero-knowledge-privacy)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A privacy-first, AI-driven platform that turns women's biological cycles into a predictable performance asset. Inspired by NASA's physical digital twin concept, **Femora AI** maps neuro-endocrine capacity to enterprise workflow tools without ever exposing raw biometric health data.

Grounded in clinical data from the [mcPHASES Dataset (PhysioNet v1.0.0)](https://physionet.org/content/mcphases/1.0.0/) — tracking physiological, hormonal, and self-reported metrics across 42 subjects.

---

## 🎯 Flagship AI Engines & Model Results

### 1. 🔬 Perimenopause Risk Predictor
Tracks multi-year longitudinal biomarker trends (HRV variance, sleep fragmentation, temperature shifts) to flag early hormonal risk signals years before clinical menopause onset.

| Model | Accuracy | ROC-AUC |
| :--- | :--- | :--- |
| Logistic Regression | 86.5% | 0.872 |
| Random Forest | 91.1% | 0.929 |
| LightGBM | 94.4% | 0.968 |
| **XGBoost ✅ Best** | **94.7%** | **0.971** |

### 2. 🧠 Cognitive Dynamic Load Scheduler
Generates a day-by-day **Leadership Performance Index (LPI)** and 3-class focus window predictions (Low / Medium / High) to map high-stakes leadership tasks to optimal biological capacity.

| Model | Accuracy | ROC-AUC |
| :--- | :--- | :--- |
| Logistic Regression | 95.5% | 0.991 |
| Random Forest | 96.4% | 0.996 |
| XGBoost | 97.9% | 0.995 |
| **LightGBM ✅ Best** | **98.0%** | **0.997** |

---

## 🗓️ Leadership Performance Index (LPI) by Phase

| Phase | Avg LPI | Recommendation |
| :--- | :--- | :--- |
| 🟢 **Ovulation / Fertility** | 57.2 | ✅ Board meetings, high-stakes pitches & key executive decisions |
| 🔵 **Follicular** | 42.2 | 🟡 Strategic architecture, planning & deep cognitive building |
| 🟠 **Luteal** | 32.7 | 🔴 Detail-oriented audits, reviews & process optimization |
| 🔴 **Menstrual** | 28.0 | 🔴 Recovery window — inward reflection & low-stress task alignment |

---

## 🏗️ Architecture & Zero-Knowledge Privacy

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. Data Ingestion Layer                                         │
│    HRV (ms), Sleep Architecture, Core Temp (°C), Speed Cadence  │
└───────────────────────────────┬─────────────────────────────────┘
                                │
┌───────────────────────────────▼─────────────────────────────────┐
│ 2. Local AI Twin Engine (On-Device)                             │
│    Neuro-endocrine baseline modeling & phase prediction         │
└───────────────────────────────┬─────────────────────────────────┘
                                │
┌───────────────────────────────▼─────────────────────────────────┐
│ 3. Zero-Knowledge Cryptographic Shield Layer                    │
│    Raw biological telemetry NEVER leaves local device storage   │
└───────────────────────────────┬─────────────────────────────────┘
                                │
┌───────────────────────────────▼─────────────────────────────────┐
│ 4. Actionable Enterprise Output                                 │
│    Enterprise tools get status tags only (e.g. "Deep Focus")   │
└─────────────────────────────────────────────────────────────────┘
```

> 🔒 **Privacy Guarantee:** Enterprise integrations (Slack, Microsoft Teams, Google Calendar) receive high-level availability & load tags only — raw biological telemetry remains strictly encrypted and on-device.

---

## 🔬 Dataset & Scientific Validation

Femora AI's baseline engine, biomarker range modeling, and ML predictions are grounded in empirical clinical data from the **mcPHASES** dataset:

- **Dataset Source**: [mcPHASES: A Dataset of Physiological, Hormonal, and Self-reported Events and Symptoms for Menstrual Health Tracking with Wearables](https://physionet.org/content/mcphases/1.0.0/) (PhysioNet v1.0.0, DOI: [10.13026/zx6a-2c81](https://doi.org/10.13026/zx6a-2c81))
- **Authors**: Blue Lin, Jin Yi Li, Kaavya Kalani, Khai Truong, Alex Mariakakis (University of Toronto)

---

## ✨ Web Application & Dashboard Features

1. **🎡 Interactive Infradian Cycle Wheel**: 4-Phase SVG wheel displaying live Estrogen, Progesterone, LH, and FSH curves.
2. **📊 Live Neuro-Biomarker Stream**: Animated gauges for HRV, Sleep Score, Core Temp, and Typing Cadence with 7-day sparklines.
3. **🗓️ Weekly 5×5 Cognitive Heatmap**: Mon–Fri hour-by-hour cognitive capacity matrix.
4. **📅 Functional iCal (`.ics`) Export**: One-click download of `.ics` calendar files mapping phase-aligned focus blocks to Google Calendar & Outlook.
5. **🛡️ ZK Privacy Inspector Modal**: Live side-by-side verification comparing local on-device vault telemetry (AES-256 encrypted) vs outgoing enterprise status tags.
6. **⚙️ System & Vault Settings Panel**: Manage on-device encryption, cycle parameters, and webhook triggers.

---

## 📂 Repository Structure

```text
Femora AI/
├── app/                                      ← FastAPI Backend Service
│   ├── main.py                               ← API entry point & routing
│   ├── models.py                             ← Pydantic schemas
│   └── services.py                           ← Inference & cryptography services
├── 03_scripts/                               ← ML Training Pipeline
│   ├── 01_preprocessing.py                   ← Data cleaning pipeline
│   ├── 02_train_test_split.py                ← Stratified 80/20 train/test split
│   ├── 03_train_rf_models.py                 ← Random Forest baselines
│   ├── 04_train_compare_models.py            ← LR + XGBoost + LightGBM comparison
│   └── 05_menopause_leadership_predictor.py   ← Menopause age & LPI calendar generator
├── 04_models/                                ← Serialized Model Weights
│   ├── perimenopause_xgboost.joblib          ← ✅ Best perimenopause model (AUC 0.971)
│   ├── cognitive_load_lightgbm.joblib        ← ✅ Best cognitive load model (AUC 0.997)
│   └── *.joblib                              ← Trained model artifacts
├── 05_outputs/                               ← Predictions & Charts
│   ├── menopause_age_predictions.csv         ← Subject age predictions & 95% CI
│   ├── leadership_calendar.csv               ← Day-by-day LPI scores
│   └── *.png                                 ← Evaluation charts & heatmaps
├── Frontend/                                 ← React 19 + Vite Frontend App
│   ├── src/
│   │   ├── components/
│   │   │   ├── dashboard/
│   │   │   │   ├── Dashboard.jsx             ← Main interactive dashboard
│   │   │   │   ├── InsightsPanel.jsx         ← AI recommendations & iCal export
│   │   │   │   ├── PrivacyInspectorModal.jsx ← ZK Privacy Inspector Modal
│   │   │   │   └── SettingsPanel.jsx         ← System & vault settings
│   │   │   ├── landing/                      ← Interactive landing page & 3D twin card
│   │   │   └── common/                       ← Navbar & loading screen
│   │   ├── utils/
│   │   │   └── icsExport.js                  ← iCal .ics download generator
│   │   └── App.jsx
│   ├── package.json
│   └── README.md
├── README.md
└── .gitignore
```

---

## 🚀 Quick Start

### 1. Launch Web Application (Frontend)
```bash
cd Frontend
npm install
npm run dev
```
Open `http://localhost:5173/` in your browser.

### 2. Launch FastAPI Backend Service
```bash
uvicorn app.main:app --reload --port 8000
```
Interactive Swagger Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

### 3. Run ML Training Pipeline (Python)
```bash
pip install pandas numpy scikit-learn xgboost lightgbm joblib matplotlib seaborn
python 03_scripts/01_preprocessing.py
python 03_scripts/04_train_compare_models.py
python 03_scripts/05_menopause_leadership_predictor.py
```

---

## 👥 Team Infinite Loop

- **Ojaswini**
- **Anany Pratyush**
- **Prachi Batra**
- **Sanyam Aggarwal**

---

<p align="center">
  <i>Built with ❤️ for <b>Hack-4-Crown</b> — Empowering Women's Health & Leadership through AI</i>
</p>
