# forecasting_engine.py (Loads a trained model to predict future load)

import os
import joblib
import pandas as pd
from typing import List, Tuple, Optional

MODELS_DIR = "models"

def predict_future_load(tower_id: str, hours_to_predict: int = 24) -> Optional[List[Tuple[str, str]]]:
    """
    Loads a trained ARIMA model for a specific tower and predicts future load.
    
    Args:
        tower_id (str): The ID of the tower to forecast (e.g., 'TWR_01').
        hours_to_predict (int): The number of future hours to predict.
        
    Returns:
        A list of tuples, where each tuple contains a formatted timestamp and the
        corresponding predicted load value, or None if an error occurs.
    """
    model_path = os.path.join(MODELS_DIR, f"arima_model_{tower_id}.pkl")

    if not os.path.exists(model_path):
        print(f"❌ Error: No trained model found for Tower ID '{tower_id}'.")
        print("Please run the 'model_trainer.py' script first, or choose the 'Retrain All AI Models' option from the main menu.")
        return None

    try:
        # Load the pre-trained model from the file
        print(f"Loading model from {model_path}...")
        trained_model = joblib.load(model_path)
        
        # Use the model's forecast() method to predict future values
        print(f"Generating forecast for the next {hours_to_predict} hours...")
        forecast: pd.Series = trained_model.forecast(steps=hours_to_predict)

        # The forecast result is a pandas Series with timestamps as the index.
        # We'll format it into a more readable list of tuples for the report.
        prediction_list: List[Tuple[str, str]] = []
        for timestamp, value in forecast.items():
            # Format the timestamp for better readability (e.g., "2025-09-19 04:00 PM")
            formatted_time = timestamp.strftime('%Y-%m-%d %I:%M %p')
            predicted_value = f"{value:.2f}"
            prediction_list.append((formatted_time, predicted_value))
            
        return prediction_list

    except Exception as e:
        print(f"❌ Error during prediction for {tower_id}: {e}")
        return None

if __name__ == '__main__':
    # This block allows you to test this module independently
    print("--- Running Standalone Forecasting Engine Test ---")
    # Make sure you have trained the models first by running model_trainer.py
    test_tower_id = "TWR_01"
    predictions = predict_future_load(test_tower_id, hours_to_predict=12)
    
    if predictions:
        from tabulate import tabulate
        print(f"\n--- Forecast for Tower {test_tower_id} ---")
        print(tabulate(predictions, headers=["Timestamp", "Predicted Load (MB/hr)"], tablefmt="grid"))
