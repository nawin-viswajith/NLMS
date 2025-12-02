# generate_validation_report.py (Corrected Version)

import sqlite3
import pandas as pd
import joblib
from file_exporter import export_to_markdown

DB_FILE = "nlms.db"
MODELS_DIR = "models"

def create_user_anomaly_summary():
    """
    Finds anomalies and generates a summary report counting anomalies per customer.
    """
    model_path = f"{MODELS_DIR}/anomaly_model.pkl"

    print("--- Anomaly Validation Report Generator ---")
    try:
        # 1. Load Model
        print("Loading anomaly detection model...")
        anomaly_model = joblib.load(model_path)

        # 2. Fetch Data
        print("Fetching all usage logs...")
        with sqlite3.connect(DB_FILE) as conn:
            df = pd.read_sql_query("SELECT * FROM UsageLog", conn)

        if df.empty:
            print("No usage logs found to analyze.")
            return

        # 3. Prepare Data
        print("Preparing data for analysis...")
        df_prepared = df.copy()
        df_prepared['Timestamp'] = pd.to_datetime(df_prepared['Timestamp'])
        df_prepared['HourOfDay'] = df_prepared['Timestamp'].dt.hour
        features = ['DataUsed', 'CallDuration', 'SMSCount', 'HourOfDay']
        df_features = df_prepared[features].fillna(0)

        # 4. Predict Anomalies
        print("Scanning for anomalies...")
        predictions = anomaly_model.predict(df_features)
        df['Is_Anomaly'] = predictions
        
        # 5. Filter Anomalies
        anomalies_df = df[df['Is_Anomaly'] == -1]
        
        if anomalies_df.empty:
            print("No anomalies found in the dataset.")
            return
            
        print(f"Found {len(anomalies_df)} total anomalies. Generating summary...")

        # 6. Group and Count
        user_summary = anomalies_df.groupby('CustomerID').size().reset_index(name='AnomalyCount')
        user_summary_sorted = user_summary.sort_values(by='AnomalyCount', ascending=False)
        
        # --- NEW LINES TO FIX THE INDEX ---
        # Drop the old, messy index and create a new clean one
        user_summary_sorted = user_summary_sorted.reset_index(drop=True)
        # Start the new index from 1 instead of 0
        user_summary_sorted.index = user_summary_sorted.index + 1
        # Give the index column a proper name for the report header
        user_summary_sorted.index.name = "Index"
        # --- END OF NEW LINES ---
        
        # 7. Export the final summary
        export_to_markdown(user_summary_sorted, "user_anomaly_summary")

    except FileNotFoundError:
        print(f"❌ Error: Model file not found at {model_path}. Please run model_trainer.py first.")
    except Exception as e:
        print(f"❌ An error occurred: {e}")

if __name__ == "__main__":
    create_user_anomaly_summary()