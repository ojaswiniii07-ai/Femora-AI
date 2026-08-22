import os
import sys
import ctypes

try:
    venv_dir = os.path.dirname(os.path.dirname(sys.executable))
    vcomp_path = os.path.join(venv_dir, "Lib", "site-packages", "sklearn", ".libs", "vcomp140.dll")
    if os.path.exists(vcomp_path):
        ctypes.CDLL(vcomp_path)
    sklearn_libs = os.path.join(venv_dir, "Lib", "site-packages", "sklearn", ".libs")
    if os.path.exists(sklearn_libs) and hasattr(os, "add_dll_directory"):
        os.add_dll_directory(sklearn_libs)
except Exception as e:
    print(f"DLL load notice: {e}")

import torch
import lightgbm as lgb

print(f"Torch version: {torch.__version__}")
print(f"LightGBM version: {lgb.__version__}")
