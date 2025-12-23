import pandas as pd
import joblib
import numpy as np
import os

# ============ CONFIG ============
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(SCRIPT_DIR, "nslkdd_live_capture.csv")
MODELS = ["DoS", "Probe", "R2L", "U2R"]
# =================================

# Load dataset
print("[*] Loading captured features...")
df = pd.read_csv(DATA_FILE)

# Drop label column if present (it's the target, not a feature)
if 'label' in df.columns:
    df = df.drop('label', axis=1)

# Get categorical columns
categorical_columns = ['protocol_type', 'service', 'flag']
existing_categorical = [col for col in categorical_columns if col in df.columns]

if existing_categorical:
    print(f"[*] Processing categorical columns: {existing_categorical}")
    
    # One-hot encode categorical features to match training format
    # Protocol type: Protocol_type_icmp, Protocol_type_tcp, Protocol_type_udp
    if 'protocol_type' in existing_categorical:
        protocols = ['icmp', 'tcp', 'udp']
        for proto in protocols:
            df[f'Protocol_type_{proto}'] = (df['protocol_type'].str.lower() == proto.lower()).astype(int)
        df = df.drop('protocol_type', axis=1)
    
    # Service: service_* (dynamically based on what we see in data)
    if 'service' in existing_categorical:
        unique_services = df['service'].unique()
        for svc in unique_services:
            df[f'service_{svc}'] = (df['service'] == svc).astype(int)
        df = df.drop('service', axis=1)
    
    # Flag: flag_* (handle comma-separated values like "SA,SA")
    if 'flag' in existing_categorical:
        # Common NSL-KDD flag values (these match what the model expects)
        flag_values = ['OTH', 'REJ', 'RSTO', 'RSTOS0', 'RSTR', 'S0', 'S1', 'S2', 'S3', 'SF', 'SH']
        
        # Map flags from captured data
        def process_flag(flag_str):
            """Process flag string and return dict of flag columns"""
            flag_str = str(flag_str).upper()
            # Handle comma-separated flags (e.g., "SA,SA")
            flags = [f.strip() for f in flag_str.split(',')]
            result = {f'flag_{fv}': 0 for fv in flag_values}
            
            # Direct matches
            for flag in flags:
                if flag in flag_values:
                    result[f'flag_{flag}'] = 1
                # Map SA (SYN-ACK) to S1 which is common in NSL-KDD
                elif flag == 'SA' or 'SYN-ACK' in flag:
                    result['flag_S1'] = 1
            
            return result
        
        # Apply flag mapping and create columns
        flag_df = df['flag'].apply(process_flag).apply(pd.Series)
        df = pd.concat([df, flag_df], axis=1)
        df = df.drop('flag', axis=1)

# Drop other non-numeric columns
non_numeric = ["ip_src", "ip_dst", "ip_flags"]
df = df.drop(columns=[c for c in non_numeric if c in df.columns])

# Replace NaN/inf with 0
df.replace([np.inf, -np.inf], np.nan, inplace=True)
df.fillna(0, inplace=True)

# Ensure all remaining columns are numeric
for col in df.columns:
    if df[col].dtype == 'object':
        try:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        except:
            df = df.drop(col, axis=1)

results = {}

for name in MODELS:
    try:
        print(f"[>] Processing model: {name}")
        model = joblib.load(os.path.join(SCRIPT_DIR, f"clf_{name}.pkl"))
        scaler = joblib.load(os.path.join(SCRIPT_DIR, f"scaler_{name}.pkl"))
        
        # Get expected feature names from scaler
        if hasattr(scaler, 'feature_names_in_'):
            expected_features = scaler.feature_names_in_
        else:
            # Fallback: try to get from model
            expected_features = getattr(model, 'feature_names_in_', None)
            if expected_features is None:
                raise ValueError(f"Cannot determine expected features for {name} model")
        
        # Align columns to match expected features
        missing_features = set(expected_features) - set(df.columns)
        extra_features = set(df.columns) - set(expected_features)
        
        if missing_features:
            print(f"  [!] Adding {len(missing_features)} missing features")
            for feat in missing_features:
                df[feat] = 0
        
        if extra_features:
            print(f"  [!] Removing {len(extra_features)} extra features")
        
        # Reorder columns to match expected order and select only expected features
        df_aligned = df.reindex(columns=expected_features, fill_value=0)
        
        # Scale the data
        X_scaled = scaler.transform(df_aligned)

        # Predict
        y_pred = model.predict(X_scaled)
        y_prob = model.predict_proba(X_scaled)[:, 1] if hasattr(model, "predict_proba") else y_pred

        # Aggregate results
        attack_score = np.mean(y_prob)
        attack_ratio = np.mean(y_pred)

        results[name] = {
            "Attack Probability": attack_score,
            "Attack Packets (%)": round(attack_ratio * 100, 2)
        }
        print(f"  [OK] {name}: {results[name]['Attack Packets (%)']}% suspicious (prob: {results[name]['Attack Probability']:.3f})")

    except FileNotFoundError:
        print(f"[!] Model or scaler for {name} not found, skipping.")
    except Exception as e:
        print(f"[!] Error processing {name}: {e}")
        import traceback
        traceback.print_exc()

# ========== FINAL DECISION ==========
print("\n========= IDS SUMMARY =========")
for k, v in results.items():
    print(f"{k}: {v['Attack Packets (%)']}% packets suspicious "
          f"(avg probability {v['Attack Probability']:.3f})")

# Determine if anything is an attack
suspected = [k for k, v in results.items() if v["Attack Packets (%)"] > 10]
if suspected:
    print(f"\n[!] Detected possible attacks: {', '.join(suspected)}")
else:
    print("\n[OK] No major attack detected. Traffic appears normal.")