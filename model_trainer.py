# model_trainer.py

import sqlite3
import pandas as pd
import statsmodels.api as sm
from sklearn.ensemble import IsolationForest
import joblib
import os
from typing import Optional, List

DB_FILE = "nlms.db"
MODELS_DIR = "models"

def prepare_timeseries_data(tower_id: str) -> Optional[pd.Series]:
    """
    Fetches and prepares the time-series data for a specific tower by resampling usage to an hourly sum.
    """
    print(f"Preparing time-series data for Tower {tower_id}...")
    try:
        with sqlite3.connect(DB_FILE) as conn:
            sql = "SELECT Timestamp, DataUsed FROM UsageLog WHERE TowerID = ?"
            df = pd.read_sql_query(sql, conn, params=(tower_id,))
            
            if df.empty:
                print(f"⚠️ Warning: No data found for Tower {tower_id}.")
                return None
                
            df['Timestamp'] = pd.to_datetime(df['Timestamp'])
            df.set_index('Timestamp', inplace=True)
            # Resample data to hourly frequency and sum up the data for each hour
            hourly_data = df['DataUsed'].resample('H').sum()
            # Forward-fill any missing hours (hours with zero traffic) with the previous value
            return hourly_data.fillna(method='ffill')
            
    except Exception as e:
        print(f"❌ Error preparing data for {tower_id}: {e}")
        return None

def train_forecasting_model_for_tower(tower_id: str):
    """Prepares data and trains a single ARIMA model for a specific tower."""
    data = prepare_timeseries_data(tower_id)
    if data is None or data.empty:
        print(f"Skipping forecasting model for {tower_id} due to lack of data.")
        return
        
    print(f"Training ARIMA model for Tower {tower_id}. This may take a moment...")
    try:
        # ARIMA model with order (p,d,q)=(5,1,0) is a robust baseline for seasonal data
        model = sm.tsa.ARIMA(data, order=(5, 1, 0))
        model_fit = model.fit()
        
        model_path = os.path.join(MODELS_DIR, f"arima_model_{tower_id}.pkl")
        joblib.dump(model_fit, model_path)
        print(f"✅ Success: Forecasting model for {tower_id} trained and saved.")
    except Exception as e:
        print(f"❌ Error training forecasting model for {tower_id}: {e}")

def train_all_forecasting_models():
    """Loops through all active towers and trains a forecasting model for each."""
    print("\n--- Training Forecasting Models for All Active Towers ---")
    try:
        with sqlite3.connect(DB_FILE) as conn:
            towers_to_train: List[str] = [row[0] for row in conn.execute("SELECT TowerID FROM Tower WHERE Status = 'Active'")]
        
        if not towers_to_train:
            print("No active towers found to train forecasting models for.")
            return
            
        for tower_id in towers_to_train:
            train_forecasting_model_for_tower(tower_id)
    except sqlite3.Error as e:
        print(f"❌ Database error fetching tower list: {e}")

def train_anomaly_model():
    """Fetches all usage data and trains an Isolation Forest model for anomaly detection."""
    print("\n--- Training Anomaly Detection Model ---")
    try:
        with sqlite3.connect(DB_FILE) as conn:
            sql = "SELECT Timestamp, DataUsed, CallDuration, SMSCount FROM UsageLog"
            df = pd.read_sql_query(sql, conn)
            
        if df.empty:
            print("⚠️ Warning: UsageLog table is empty. Skipping anomaly model training.")
            return

        print(f"Processing {len(df)} log entries for anomaly training...")
        # Feature Engineering: Extract the hour of the day, as time is a critical factor for anomalies
        df['Timestamp'] = pd.to_datetime(df['Timestamp'])
        df['HourOfDay'] = df['Timestamp'].dt.hour
        
        features = ['DataUsed', 'CallDuration', 'SMSCount', 'HourOfDay']
        df_features = df[features].fillna(0)

        print("Training Isolation Forest model...")
        # contamination='auto' allows the model to determine the proportion of outliers automatically
        anomaly_model = IsolationForest(contamination='auto', random_state=42)
        anomaly_model.fit(df_features)

        model_path = os.path.join(MODELS_DIR, "anomaly_model.pkl")
        joblib.dump(anomaly_model, model_path)
        print(f"✅ Success: Anomaly detection model trained and saved.")
    except Exception as e:
        print(f"❌ Error training anomaly detection model: {e}")

if __name__ == '__main__':
    print("--- 🤖 Full AI/ML Model Retraining Started ---")
    if not os.path.exists(MODELS_DIR):
        os.makedirs(MODELS_DIR)
        print(f"Created directory: {MODELS_DIR}")
    
    train_all_forecasting_models()
    train_anomaly_model()
    
    print("\n--- 🏁 All Model Training Complete ---")

