# model_trainer.py (Updated with Anomaly Detection)

import sqlite3
import pandas as pd
import statsmodels.api as sm
from sklearn.ensemble import IsolationForest # <-- New import for our model
import joblib
import os

DB_FILE = "nlms.db"
MODELS_DIR = "models"

def prepare_timeseries_data(tower_id):
    """Fetches and prepares the time-series data for a specific tower."""
    print(f"Preparing data for Tower {tower_id}...")
    try:
        with sqlite3.connect(DB_FILE) as conn:
            sql = "SELECT Timestamp, DataUsed FROM UsageLog WHERE TowerID = ?"
            df = pd.read_sql_query(sql, conn, params=(tower_id,))
            if df.empty:
                print(f"⚠️ Warning: No data found for Tower {tower_id}.")
                return None
            df['Timestamp'] = pd.to_datetime(df['Timestamp'])
            df.set_index('Timestamp', inplace=True)
            hourly_data = df['DataUsed'].resample('H').sum().fillna(method='ffill')
            return hourly_data
    except Exception as e:
        print(f"❌ Error preparing data for {tower_id}: {e}")
        return None

def train_and_save_forecasting_model(timeseries_data, tower_id):
    """Trains an ARIMA model and saves it to a file."""
    if timeseries_data is None or timeseries_data.empty:
        print(f"Skipping forecasting model for {tower_id} due to lack of data.")
        return
    print(f"Training ARIMA model for Tower {tower_id}. This may take a moment...")
    try:
        model = sm.tsa.ARIMA(timeseries_data, order=(5, 1, 0))
        model_fit = model.fit()
        model_path = os.path.join(MODELS_DIR, f"arima_model_{tower_id}.pkl")
        joblib.dump(model_fit, model_path)
        print(f"✅ Success: Forecasting model for {tower_id} saved.")
    except Exception as e:
        print(f"❌ Error training forecasting model for {tower_id}: {e}")

# --- NEW FUNCTION FOR ANOMALY DETECTION ---
def train_and_save_anomaly_model():
    """
    Fetches all usage data and trains an Isolation Forest model for anomaly detection.
    """
    print("\n--- Preparing data for Anomaly Detection Model ---")
    try:
        with sqlite3.connect(DB_FILE) as conn:
            # Fetch all usage logs into a pandas DataFrame
            sql = "SELECT Timestamp, DataUsed, CallDuration, SMSCount FROM UsageLog"
            df = pd.read_sql_query(sql, conn)

        if df.empty:
            print("⚠️ Warning: UsageLog table is empty. Skipping anomaly model training.")
            return

        print(f"Processing {len(df)} log entries...")
        # Feature Engineering: Extract the hour of the day from the timestamp
        df['Timestamp'] = pd.to_datetime(df['Timestamp'])
        df['HourOfDay'] = df['Timestamp'].dt.hour
        
        # We'll train the model on these features
        features = ['DataUsed', 'CallDuration', 'SMSCount', 'HourOfDay']
        # Fill any missing values with 0
        df_features = df[features].fillna(0)

        print("Training Isolation Forest model. This may take a moment...")
        # Initialize and train the model
        # contamination='auto' is a good default. random_state ensures reproducibility.
        anomaly_model = IsolationForest(contamination='auto', random_state=42)
        anomaly_model.fit(df_features)

        # Save the trained model
        model_path = os.path.join(MODELS_DIR, "anomaly_model.pkl")
        joblib.dump(anomaly_model, model_path)
        print(f"✅ Success: Anomaly detection model trained and saved to {model_path}")

    except Exception as e:
        print(f"❌ Error training anomaly detection model: {e}")

if __name__ == '__main__':
    print("--- 🤖 AI/ML Model Training Started ---")
    
    if not os.path.exists(MODELS_DIR):
        os.makedirs(MODELS_DIR)
        print(f"Created directory: {MODELS_DIR}")
        
    # --- Part 1: Train Forecasting Models ---
    try:
        with sqlite3.connect(DB_FILE) as conn:
            towers_to_train = [row[0] for row in conn.execute("SELECT TowerID FROM Tower WHERE Status = 'Active'")]
    except sqlite3.Error as e:
        print(f"❌ Database error fetching tower list: {e}")
        towers_to_train = []
    
    if not towers_to_train:
        print("No active towers to train forecasting models for.")
    else:

        for tower_id in towers_to_train:
            data = prepare_timeseries_data(tower_id)
            train_and_save_forecasting_model(data, tower_id)

    # --- Part 2: Train Anomaly Detection Model ---
    train_and_save_anomaly_model()
            
    print("\n--- 🏁 All Model Training Complete ---")