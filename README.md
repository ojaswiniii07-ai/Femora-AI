# Project Femora - Backend Service

FastAPI backend architecture with deep learning inference, data intelligence, and cryptographic pipelines.

---

## 📁 Directory Structure

```text
FEMORA/
├── app/
│   ├── __init__.py       # Package definition and metadata
│   ├── main.py           # FastAPI application entry point, routing & middleware
│   ├── models.py         # Pydantic schemas and validation models
│   └── services.py       # Domain services (Data, Inference, Cryptography)
├── data/                 # Raw and processed datasets
├── models/               # Serialized ML model weights (Torch, TensorFlow, CoreML)
├── tests/
│   ├── __init__.py
│   └── test_main.py      # Integration and unit tests
├── requirements.txt      # Project dependencies
├── .gitignore            # Git exclusion rules
└── README.md             # Documentation
```

---

## 🚀 Quickstart Guide

### 1. Activate Virtual Environment
On Windows PowerShell:
```powershell
.\venv\Scripts\Activate.ps1
```
Or Command Prompt:
```cmd
venv\Scripts\activate.bat
```

### 2. Run the Development Server
```bash
uvicorn app.main:app --reload --port 8000
```
Interactive Swagger API documentation: [http://localhost:8000/docs](http://localhost:8000/docs)  
Alternative ReDoc documentation: [http://localhost:8000/redoc](http://localhost:8000/redoc)

### 3. Run Test Suite
```bash
pytest
```
