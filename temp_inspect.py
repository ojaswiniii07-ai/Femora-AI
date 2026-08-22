import joblib
import numpy as np
import pandas as pd

m1 = joblib.load('04_models/cognitive_load_xgboost.joblib')
m2 = joblib.load('04_models/perimenopause_xgboost.joblib')

cols1 = getattr(m1, 'feature_names_in_', [])
cols2 = getattr(m2, 'feature_names_in_', [])

print("Cog Features:", len(cols1))
print("PM Features:", len(cols2))

df1 = pd.DataFrame(np.zeros((1, len(cols1))), columns=cols1)
df2 = pd.DataFrame(np.zeros((1, len(cols2))), columns=cols2)

# Set some dummy metrics
df1['age'] = 45.0
df1['hrv_rmssd'] = 45.0
df1['sl_overall_score'] = 75.0

df2['age'] = 45.0
df2['hrv_rmssd'] = 45.0
df2['sl_overall_score'] = 75.0

try:
    pred1 = m1.predict_proba(df1)[0]
    print("Cog XGBoost success! Classes:", m1.classes_, "Probs:", pred1)
except Exception as e:
    print("Cog XGBoost failed:", e)

try:
    pred2 = m2.predict_proba(df2)[0]
    print("PM XGBoost success! Classes:", m2.classes_, "Probs:", pred2)
except Exception as e:
    print("PM XGBoost failed:", e)
