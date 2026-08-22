# ♛ Femora AI — Frontend Web Application

Welcome to the frontend application for **Femora AI — The Neurochemical Digital Twin**, built for **Hack-4-Crown** by **Team Infinite Loop**.

This repository subfolder contains the single-page web application built using **React 19**, **Vite 6**, **React Router DOM v7**, and modern **Vanilla CSS** design tokens.

---

## ⚡ Quick Start Scripts

- `npm run dev`: Launch local Vite development server at `http://localhost:5173/`
- `npm run build`: Compile bundle into production assets in `dist/`
- `npm run preview`: Serve local preview of production build

---

## ✨ Key Frontend Components & Modules

### 1. 🎡 Infradian Cycle Wheel (`Dashboard.jsx`)
- Interactive SVG phase wheel supporting real-time toggling across **Menstrual**, **Follicular**, **Ovulation**, and **Luteal** phases.
- Dynamic indicator line, hormone curves (Estrogen, Progesterone, LH, FSH), and recommended executive task alignment.

### 2. 📊 Live Neuro-Biomarker Telemetry (`Sparkline.jsx`, `useAnimatedNumber.js`)
- Live animated counters for HRV (ms), Deep Sleep (%), Core Temperature (°C), and Typing Speed Cadence.
- Custom SVG sparkline rendering for 7-day trend analysis.

### 3. 🗓️ 5×5 Cognitive Capacity Matrix
- Mon-Fri hour-by-hour cognitive capacity heatmap grid.
- Dynamic color intensity scaling based on predicted focus levels.

### 4. 🤖 AI Neuro-Twin Advisor & Notification Drawer (`InsightsPanel.jsx`, `NotificationBell.jsx`)
- Contextual daily cognitive focus suggestions.
- Interactive notification center with category filter tabs and zero-knowledge cryptographic audit hashes.
- Direct simulated integrations: *"Sync to Slack"* and *"Calendar Dynamic Reschedule"*.

### 5. 🌐 Interactive Landing Page (`Hero.jsx`, `LandingComponents.jsx`)
- 3D perspective tilt card for AI Twin visualization.
- Interactive Cycle Simulator previewing phase shifts.
- Architecture visualizer highlighting 4-layer ZK pipeline.
- ROI statistics and problem breakdown.

---

## 🎨 Theme System & Design Architecture

- **Color Tokens**: CSS custom variables defined in `src/index.css` supporting phase-specific dynamic accent colors (`--phase-primary`, `--phase-glow`).
- **Glassmorphism**: Layered backdrop filters, translucent borders, ambient radial gradients.
- **Typography**: Responsive scalable typography utilizing Google Fonts `Outfit` and `Inter`.

---

## 📊 Dataset Reference

The neuro-endocrine telemetry models, cycle phase thresholds, and biomarker simulation data presented in the frontend components are powered by clinical data from:
- **[mcPHASES Dataset on PhysioNet](https://physionet.org/content/mcphases/1.0.0/)** (v1.0.0, DOI: [10.13026/zx6a-2c81](https://doi.org/10.13026/zx6a-2c81)) by Lin et al. (University of Toronto).

---

## 📖 Main Documentation

For complete architectural details, zero-knowledge privacy guarantees, problem background, and enterprise vision, visit the [Root README](../README.md).
