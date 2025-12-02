# anomaly_engine.py (Corrected Version)

import os
import sqlite3
import pandas as pd
import joblib

MODELS_DIR = "models"
DB_FILE = "nlms.db"

def find_anomalies():
    """
    Loads the anomaly detection model and scans all usage logs for anomalies.
    Returns a DataFrame with a clean, sequential index starting from 1.
    """
    model_path = os.path.join(MODELS_DIR, "anomaly_model.pkl")

    if not os.path.exists(model_path):
        print("❌ Error: Anomaly detection model not found. Please train it first.")
        return None

    try:
        print("Loading anomaly detection model...")
        anomaly_model = joblib.load(model_path)

        print("Fetching usage logs for scanning...")
        with sqlite3.connect(DB_FILE) as conn:
            df = pd.read_sql_query("SELECT * FROM UsageLog", conn)

        if df.empty:
            return pd.DataFrame()

        print("Preparing data for analysis...")
        df_prepared = df.copy()
        df_prepared['Timestamp'] = pd.to_datetime(df_prepared['Timestamp'])
        df_prepared['HourOfDay'] = df_prepared['Timestamp'].dt.hour
        features = ['DataUsed', 'CallDuration', 'SMSCount', 'HourOfDay']
        df_features = df_prepared[features].fillna(0)

        print("Scanning for anomalies...")
        predictions = anomaly_model.predict(df_features)
        
        anomaly_indices = [i for i, p in enumerate(predictions) if p == -1]
        anomalies_df = df.iloc[anomaly_indices]

        print(f"Scan complete. Found {len(anomalies_df)} anomalies.")

        if anomalies_df.empty:
            return anomalies_df

        # --- NEW LINES TO FIX THE INDEX ---
        # Drop the old index and create a new clean one
        anomalies_df = anomalies_df.reset_index(drop=True)
        # Start the new index from 1
        anomalies_df.index = anomalies_df.index + 1
        # Give the index column a proper name
        anomalies_df.index.name = "S. No."
        # --- END OF NEW LINES ---
        
        return anomalies_df

    except Exception as e:
        print(f"❌ Error during anomaly detection: {e}")
        return None