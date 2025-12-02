# anomaly_engine.py (Loads a trained model to find unusual usage logs)

import os
import sqlite3
import pandas as pd
import joblib
from typing import Optional

DB_FILE = "nlms.db"
MODELS_DIR = "models"

def find_anomalies() -> Optional[pd.DataFrame]:
    """
    Loads the anomaly detection model and scans all usage logs for anomalies.
    
    Returns:
        A pandas DataFrame containing the anomalous log entries with a clean,
        sequential index, or None if a critical error occurs.
    """
    model_path = os.path.join(MODELS_DIR, "anomaly_model.pkl")

    if not os.path.exists(model_path):
        print("❌ Error: Anomaly detection model not found. Please train it first.")
        print("You can run 'model_trainer.py' or choose the 'Retrain All AI Models' option from the main menu.")
        return None

    try:
        # Load the pre-trained Isolation Forest model
        print("Loading anomaly detection model...")
        anomaly_model = joblib.load(model_path)

        # Fetch all usage log data from the database into a pandas DataFrame
        print("Fetching usage logs for scanning...")
        with sqlite3.connect(DB_FILE) as conn:
            df = pd.read_sql_query("SELECT * FROM UsageLog", conn)

        if df.empty:
            print("No usage logs found in the database to scan.")
            return pd.DataFrame() # Return an empty DataFrame

        # Prepare the data for prediction, ensuring it matches the training process
        print("Preparing data for analysis...")
        df_prepared = df.copy()
        df_prepared['Timestamp'] = pd.to_datetime(df_prepared['Timestamp'])
        df_prepared['HourOfDay'] = df_prepared['Timestamp'].dt.hour
        features = ['DataUsed', 'CallDuration', 'SMSCount', 'HourOfDay']
        df_features = df_prepared[features].fillna(0)

        # Use the model to predict which logs are anomalies (-1 for anomalies, 1 for normal)
        print("Scanning for anomalies...")
        predictions = anomaly_model.predict(df_features)
        
        # Filter the original DataFrame to find the rows marked as anomalies
        anomaly_indices = [i for i, p in enumerate(predictions) if p == -1]
        anomalies_df = df.iloc[anomaly_indices]

        print(f"Scan complete. Found {len(anomalies_df)} potential anomalies.")

        if anomalies_df.empty:
            return anomalies_df

        # Format the output for a clean report
        # Drop the old, messy index and create a new clean one
        anomalies_df = anomalies_df.reset_index(drop=True)
        # Start the new index from 1 instead of 0
        anomalies_df.index = anomalies_df.index + 1
        # Give the index column a proper name for the report header
        anomalies_df.index.name = "S. No."
        
        return anomalies_df

    except Exception as e:
        print(f"❌ Error during anomaly detection: {e}")
        return None

if __name__ == '__main__':
    # This block allows you to test this module independently
    print("--- Running Standalone Anomaly Engine Test ---")
    # Make sure you have trained the models first by running model_trainer.py
    anomalous_logs = find_anomalies()
    
    if anomalous_logs is not None and not anomalous_logs.empty:
        from tabulate import tabulate
        print("\n--- Detected Anomalies (Sample) ---")
        # Display the first 10 anomalies found
        print(tabulate(anomalous_logs.head(10), headers="keys", tablefmt="grid"))
    elif anomalous_logs is not None:
        print("✅ No significant anomalies found.")
