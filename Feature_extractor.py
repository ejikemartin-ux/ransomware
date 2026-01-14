import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import re

def clean_and_parse_logs(file_path, label, window_size=10):
    print(f"Reading {file_path}...")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except:
        with open(file_path, 'r', encoding='utf-16') as f:
            content = f.read()

    # Use Regular Expressions to find Event IDs
    event_ids = re.findall(r'<EventID>(\d+)</EventID>', content)
    
    if not event_ids:
        print(f"Warning: No events found in {file_path}")
        return []

    windows = []
    # Loop through the event IDs in chunks
    for i in range(0, len(event_ids), window_size):
        chunk = event_ids[i:i + window_size]
        
        # Features
        features = {
            'proc_creation': chunk.count('1'),
            'file_creation': chunk.count('11'),
            'file_deletion': chunk.count('23') + chunk.count('26'),
            'registry_event': chunk.count('12') + chunk.count('13') + chunk.count('14'),
            'network_event': chunk.count('3'),
            'label': label
        }
        windows.append(features)
    
    return windows

# Load and Label Data
baseline = clean_and_parse_logs('C:/Lab/Logs/baseline_raw.xml', label=0)
malicious = clean_and_parse_logs('C:/Lab/Logs/ransim_malicious_logs.xml', label=1)

data = baseline + malicious

if len(data) < 5:
    print("FATAL ERROR: Not enough data points to train the model.")
    print("Check your XML files in C:/Lab/Logs/ to ensure they contain data.")
else:
    df = pd.DataFrame(data)
    print(f"Dataset created with {len(df)} monitoring windows.")

    # XGBoost Detection Engine
    X = df.drop('label', axis=1)
    y = df['label']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Building the classifier
    clf = xgb.XGBClassifier(n_estimators=100, max_depth=5, learning_rate=0.1)
    clf.fit(X_train, y_train)

    # Results and Metrics
    y_pred = clf.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    
    print("\n" + "*"*40)
    print(f" DETECTION SYSTEM ACCURACY: {acc * 100:.2f}%")
    print("*"*40)

    print("\nTop Ransomware Attack Indicators Found:")
    importances = pd.Series(clf.feature_importances_, index=X.columns)
    print(importances.sort_values(ascending=False))

    clf.get_booster().save_model('C:/Lab/Tools/detection_model.json')
    print("\n[SUCCESS] Model saved successfully to C:/Lab/Tools/detection_model.json")