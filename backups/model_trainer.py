# tower_management.py (Updated to automatically manage models)

import sqlite3
import os
from tabulate import tabulate
# --- NEW: Import the training function from the trainer ---
from model_trainer import train_forecasting_model_for_tower

DB_FILE = "nlms.db"
MODELS_DIR = "models"

def add_tower(tower_id, location, latitude, longitude, capacity, radius_km, status='Active'):
    """Adds a new tower and automatically trains a model if it's active."""
    try:
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            sql = """
                INSERT INTO Tower (TowerID, Location, Latitude, Longitude, Capacity, CoverageRadiusKM, Status) 
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """
            cursor.execute(sql, (tower_id, location, latitude, longitude, capacity, radius_km, status))
            conn.commit()
            print(f"✅ Success: Tower '{tower_id}' added.")
            
            # --- AUTOMATION: Automatically train a model for the new tower if it's active ---
            if status == 'Active':
                print("\n--- Auto-Training Model for New Active Tower ---")
                train_forecasting_model_for_tower(tower_id)
            return True
            
    except sqlite3.IntegrityError:
        print(f"⚠️ Error: Tower ID '{tower_id}' already exists.")
        return False
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return False

def view_all_towers():
    """Retrieves and returns all towers with their complete geospatial data."""
    try:
        with sqlite3.connect(DB_FILE) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            sql = "SELECT TowerID, Location, Latitude, Longitude, Capacity, CoverageRadiusKM, Status FROM Tower"
            cursor.execute(sql)
            results = cursor.fetchall()
            return [dict(row) for row in results]
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return []

def update_tower_status(tower_id, new_status):
    """Updates tower status and automatically trains or deletes the corresponding model."""
    if new_status not in ('Active', 'Maintenance'):
        print("❌ Error: Invalid status. Must be 'Active' or 'Maintenance'.")
        return False
        
    try:
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            # First, check if the tower exists and get its current status
            current_status_row = cursor.execute("SELECT Status FROM Tower WHERE TowerID = ?", (tower_id,)).fetchone()
            if not current_status_row:
                print(f"⚠️ Warning: No tower found with ID '{tower_id}'.")
                return False
            
            # If status is not changing, do nothing.
            if current_status_row[0] == new_status:
                print(f"✅ Info: Tower '{tower_id}' is already set to '{new_status}'. No changes made.")
                return True

            # Update the status in the database
            sql = "UPDATE Tower SET Status = ? WHERE TowerID = ?"
            cursor.execute(sql, (new_status, tower_id))
            conn.commit()
            print(f"✅ Success: Tower '{tower_id}' status updated to '{new_status}'.")

            # --- AUTOMATION: Model management logic ---
            model_path = os.path.join(MODELS_DIR, f"arima_model_{tower_id}.pkl")
            if new_status == 'Active':
                print("\n--- Auto-Training Model for Newly Activated Tower ---")
                train_forecasting_model_for_tower(tower_id)
            elif new_status == 'Maintenance':
                if os.path.exists(model_path):
                    os.remove(model_path)
                    print(f"✅ Success: Stale model for '{tower_id}' removed from /models directory.")
            return True
            
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return False

# You can run `python tower_management.py` to test this module independently.
if __name__ == '__main__':
    print("--- 🗼 Tower Management Demo (Smart Automation Version) ---")
    print("\n--- Current Towers in Network ---")
    print(tabulate(view_all_towers(), headers="keys", tablefmt="grid"))

