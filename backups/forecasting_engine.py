# forecasting_engine.py

import os
import joblib
import pandas as pd

MODELS_DIR = "models"

def predict_future_load(tower_id, hours_to_predict=24):
    """
    Loads a trained ARIMA model for a specific tower and predicts future load.
    
    Args:
        tower_id (str): The ID of the tower to forecast.
        hours_to_predict (int): The number of future hours to predict.
        
    Returns:
        A list of tuples (timestamp, predicted_load) or None if an error occurs.
    """
    model_path = os.path.join(MODELS_DIR, f"arima_model_{tower_id}.pkl")

    if not os.path.exists(model_path):
        print(f"❌ Error: No trained model found for Tower ID '{tower_id}'.")
        return None

    try:
        # Load the pre-trained model from the file
        print(f"Loading model from {model_path}...")
        trained_model = joblib.load(model_path)
        
        # Use the model's forecast() method to predict future values
        print(f"Generating forecast for the next {hours_to_predict} hours...")
        forecast = trained_model.forecast(steps=hours_to_predict)

        # The forecast is a pandas Series with timestamps as the index.
        # We'll format it into a more readable list.
        prediction_list = []
        for timestamp, value in forecast.items():
            # Format the timestamp and the predicted value
            formatted_time = timestamp.strftime('%Y-%m-%d %I:%M %p')
            predicted_value = f"{value:.2f}"
            prediction_list.append((formatted_time, predicted_value))
            
        return prediction_list

    except Exception as e:
        print(f"❌ Error during prediction for {tower_id}: {e}")
        return None