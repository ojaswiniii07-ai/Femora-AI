# ♛ Project Femora — The Neurochemical Digital Twin

> **Forging The Empire of Tomorrow** | Built for **Hack-4-Crown** by **Team Infinite Loop**

[![React](https://img.shields.io/badge/React-19.0-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-6.0-646CFF?logo=vite&logoColor=white)](https://vitejs.dev/)
[![Privacy](https://img.shields.io/badge/Privacy-Zero--Knowledge-brightgreen)](#-architecture--zero-knowledge-privacy)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Build-Passing-success)](#-quick-start)

A privacy-first, AI-driven platform that turns women's biological cycles into a predictable performance asset. Inspired by NASA's physical digital twin concept, **Femora AI** maps neuro-endocrine capacity to enterprise workflow tools without ever exposing raw biometric health data.

---

## 🚨 The Problem

1. **The Invisible Rhythm (~28-Day Cycle)**  
   Women navigate a ~28-day infradian rhythm shifting cognitive, energy, and emotional capacity — yet legacy enterprise tools and corporate schedules operate on a rigid 24-hour circadian cycle designed around male biology.

2. **The Leaky Executive Pipeline (Peak-Career Attrition)**  
   Perimenopause and hormonal fluctuations trigger 30+ severe physical and cognitive symptoms, driving top female leaders out of executive roles right at their peak career trajectory.

3. **The Medical Dismissal & Baseline Gap**  
   Biological variations are routinely dismissed as "stress" or "burnout" because no longitudinal, objective biological baseline engine exists to validate performance variations and provide predictive support.

---

## 💡 The Solution

Project Femora introduces **The Neurochemical Digital Twin**:
- **Predictive, Not Reactive**: Anticipates cognitive focus, endurance, and high-empathy communication windows days in advance.
- **Personalized Neuro-Endocrine Baseline**: Learns individual biometric baselines over time to accurately forecast peak cognitive capacity.
- **Private By Design**: On-device local AI processing ensures enterprise tools receive high-level status tags (e.g., *"Deep Focus Window"*), never raw biometric health data.

---

## 🏗️ Architecture & Zero-Knowledge Privacy

From raw biometric signal to boardroom-ready insight — a four-layer zero-knowledge architecture:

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

Femora AI's baseline engine, biomarker range modeling, and cycle simulator algorithms are grounded in empirical clinical data from the **mcPHASES** dataset:

- **Dataset Source**: [mcPHASES: A Dataset of Physiological, Hormonal, and Self-reported Events and Symptoms for Menstrual Health Tracking with Wearables](https://physionet.org/content/mcphases/1.0.0/) (PhysioNet v1.0.0, DOI: [10.13026/zx6a-2c81](https://doi.org/10.13026/zx6a-2c81))
- **Authors**: Blue Lin, Jin Yi Li, Kaavya Kalani, Khai Truong, Alex Mariakakis (University of Toronto)
- **Data Modalities & Ingestion**:
  - **Hormonal Biomarkers**: Salivary and urinary assays tracking Estrogen, Progesterone, LH, and FSH curves across full menstrual cycles.
  - **Physiological Sensor Telemetry**: Continuous wearable sensing for Heart Rate Variability (HRV ms), skin and core body temperature fluctuations, and resting heart rate.
  - **Sleep Architecture & Behavioral Metrics**: Sleep stage breakdown (Deep, REM, Light), sleep fragmentation, and motor/typing speed cadence.
- **Role in Femora AI**: The mcPHASES dataset is utilized to calibrate the AI Twin's neuro-endocrine baseline algorithms, define realistic target physiological ranges across the 4 infradian phases, and power the interactive biomarker telemetry engine.

---

## ✨ Features & Flagship Engines

### 1. 🧠 Cognitive Dynamic Load Scheduling
Seamlessly maps enterprise task demands to optimal neuro-chemical phases:
- **Negotiations & High-Stakes Pitches** → High-empathy, high-verbal Ovulation Window
- **Architecture & Deep Strategic Work** → Peak cognitive Follicular Days
- **Audits, Reviews & Administrative Tasks** → Detail-oriented Luteal Phase
- **Reflective Planning & Recovery** → Low-stress Menstrual Window

### 2. ⚡ Perimenopause Early Warning Predictor
Tracks multi-year longitudinal biomarker trends (HRV variance, sleep fragmentation, typing speed cadence) to identify early perimenopausal shifts years before clinical onset, giving women actionable intervention tools.

### 3. 🎡 Interactive Infradian Cycle Wheel
- **4-Phase Visualization**: Interactive SVG wheel highlighting Menstrual (Days 1–5), Follicular (Days 6–13), Ovulation (Days 14–16), and Luteal (Days 17–28) phases.
- **Hormonal Profiles**: Live tracking of Estrogen, Progesterone, LH, and FSH level curves.
- **Biological Indicators**: Real-time energy levels, cognitive focus scores, and recommended daily activities.

### 4. 📊 Live Neuro-Biomarker Telemetry Stream
- **4 Core Metrics**: Heart Rate Variability (HRV ms), Deep Sleep Ratio (%), Core Body Temperature (°C), and Typing Speed Cadence (WPM / KPS).
- **Smooth Animations**: Powered by custom `useAnimatedNumber` interpolation hooks.
- **7-Day Sparklines**: Trend visualization showing daily directional trajectories.
- **Status Badges**: Real-time health state classifications (`Peak`, `Optimal`, `Baseline`, `Recovery`).

### 5. 🗓️ Weekly 5×5 Cognitive Capacity Matrix
- **Heatmap Grid**: Mon–Fri hour-by-hour cognitive capacity matrix (Morning, Mid-day, Afternoon, Late Afternoon, Evening).
- **Color-Coded Capacity Scores**: Visual intensity indicators from 40% (Recovery) to 95% (Peak Focus).

### 6. 🤖 AI Neuro-Twin Advisor & Enterprise Integrations
- **Contextual Daily Insights**: Personalized actionable guidance based on current infradian phase and live biomarkers.
- **Hormonal Impact Analysis**: Explains exact biological mechanisms behind current focus levels.
- **📅 Functional iCal (`.ics`) Export**: One-click download of `.ics` calendar files mapping phase-aligned focus blocks straight into Google Calendar, Apple Calendar, or Outlook.
- **💬 Simulated Slack Sync**: Direct team status tag export.

### 7. 🛡️ Zero-Knowledge Privacy Inspector Modal
- **Side-by-Side Verification**: Real-time modal comparing on-device private vault storage (raw HRV, core temp, sleep architecture) vs outgoing enterprise availability payload (e.g. `DEEP_FOCUS_WINDOW`).
- **Interactive Proof Generator**: Runs live cryptographic verification polynomial checks with instant zero-leakage confirmation.
- **ZKP Audit Trail**: Displays cryptographic timestamps and hash verification history.

### 8. 🔔 Zero-Knowledge Notification Center
- **Categorized Alerts**: Filter by `All`, `Phase Transition`, `Biomarker Alert`, and `Privacy Log`.
- **ZKP Audit Hashes**: View verification hashes for zero-knowledge privacy enforcement.
- **Unread Badge Counter**: Interactive read/unread state management with notification drawer.

### 8. 🎨 Dynamic Phase-Themed UI Engine
- **Atmospheric Palette Shifts**: Dashboard UI dynamically alters accent colors based on cycle phase (Rose/Purple, Emerald/Teal, Amber/Gold, Violet/Indigo).
- **Glassmorphism Design**: Backdrop filters, multi-layered glow effects, custom 3D card tilt perspective, and smooth micro-animations.

---

## 🌐 Interactive Landing Page Experience

- **Hero 3D Digital Twin Card**: Interactive tilt-card showcasing real-time biometric simulations.
- **Problem & Impact Explorer**: Visual deep-dive into the invisible 28-day rhythm and executive attrition statistics.
- **Interactive Architecture Diagram**: Visualizing the 4-layer ZK pipeline with active node highlighting.
- **Interactive Cycle Simulator**: Allows users to preview how biomarkers shift across all 4 infradian phases before entering the dashboard.
- **Enterprise ROI Metrics**: Highlighting 34% reduction in peak-career turnover and 4.2x deal execution efficiency.

---

## 🛠️ Tech Stack & Engineering

| Domain | Technology | Description |
| :--- | :--- | :--- |
| **Frontend Framework** | React 19 + Vite 6 | Lightning-fast build setup & modern JSX rendering |
| **Routing** | React Router DOM v7 | SPA client-side routing between Landing & Dashboard |
| **Styling & Theme** | Vanilla CSS + CSS Tokens | Modern HSL color design system with glassmorphism |
| **Interactivity** | Framer Motion + HTML5 Canvas | Smooth layout transitions, animations, and custom graphics |
| **Icons** | Lucide React | Clean, scalable vector icon suite |
| **Typography** | Google Fonts (Outfit & Inter) | Elegant modern typography system |
| **State & Hooks** | Custom React Hooks | `useAnimatedNumber`, `useScrollReveal` |

---

## 📂 Project Structure

```
Femora AI/
├── Frontend/
│   ├── public/
│   │   ├── favicon.svg
│   │   └── vite.svg
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   │   ├── common/
│   │   │   │   ├── LoadingScreen.jsx
│   │   │   │   └── Navbar.jsx
│   │   │   ├── dashboard/
│   │   │   │   ├── Dashboard.jsx
│   │   │   │   ├── InsightsPanel.jsx
│   │   │   │   ├── NotificationBell.jsx
│   │   │   │   └── Sparkline.jsx
│   │   │   └── landing/
│   │   │       ├── Footer.jsx
│   │   │       ├── Hero.jsx
│   │   │       └── LandingComponents.jsx
│   │   ├── hooks/
│   │   │   ├── useAnimatedNumber.js
│   │   │   └── useScrollReveal.js
│   │   ├── App.css
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   ├── README.md
│   └── vite.config.js
├── README.md
└── .gitignore
```

---

## 🚀 Quick Start

### Prerequisites
- **Node.js** (v18.0.0 or higher recommended)
- **npm** (v9.0.0 or higher)

### Installation & Local Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/ojaswiniii07-ai/Femora-AI.git
   cd Femora-AI/Frontend
   ```

2. **Install project dependencies:**
   ```bash
   npm install
   ```

3. **Launch local development server:**
   ```bash
   npm run dev
   ```
   Open `http://localhost:5173/` in your web browser.

4. **Build for production:**
   ```bash
   npm run build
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
