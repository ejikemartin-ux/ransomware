import xgboost as xgb
import pandas as pd
import numpy as np

# 1. Load the model
model = xgb.XGBClassifier()
model.load_model('C:/Lab/Tools/detection_model.json')

# 2. Live Data
# Example: 10 processes, 500 files, 100 deletions, 5 registry, 20 network calls
feature_names = ['proc_creation', 'file_creation', 'file_deletion', 'registry_event', 'network_event']
live_data = pd.DataFrame([[10, 500, 100, 5, 20]], columns=feature_names)

# 3. Perform Detection
prediction_prob = model.predict_proba(live_data)[0][1] 
prediction_label = model.predict(live_data)[0]

print("\n" + "="*40)
print("   RANSOMWARE REAL-TIME DETECTOR   ")
print("="*40)

if prediction_label == 1:
    print(f"STATUS: [!!! ALERT !!!] MALICIOUS PATTERN")
    print(f"THREAT CONFIDENCE: {prediction_prob * 100:.2f}%")
    print("\nRecommended Action: Isolate host and block C2 IPs.")
else:
    print("STATUS: [SAFE] SYSTEM NORMAL")
    print(f"Malicious Probability: {prediction_prob * 100:.2f}%")

print("="*40)