# tower_management.py 

import sqlite3
from tabulate import tabulate

DB_FILE = "nlms.db"

def add_tower(tower_id, location, latitude, longitude, capacity, radius_km, status='Active'):
    """
    Adds a new tower with full geospatial data to the Tower table.
    """
    try:
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            # Updated SQL query to include all new columns
            sql = """
                INSERT INTO Tower (TowerID, Location, Latitude, Longitude, Capacity, CoverageRadiusKM, Status) 
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """
            cursor.execute(sql, (tower_id, location, latitude, longitude, capacity, radius_km, status))
            conn.commit()
            print(f"✅ Success: Tower '{tower_id}' at location ({latitude}, {longitude}) added.")
            return True
    except sqlite3.IntegrityError:
        print(f"⚠️ Error: Tower ID '{tower_id}' already exists.")
        return False
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return False

def view_all_towers():
    """
    Retrieves and returns all towers with their complete geospatial data.
    """
    try:
        with sqlite3.connect(DB_FILE) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            # Updated SQL query to select all relevant columns for the report
            sql = "SELECT TowerID, Location, Latitude, Longitude, Capacity, CoverageRadiusKM, Status FROM Tower"
            cursor.execute(sql)
            results = cursor.fetchall()
            # Convert the database rows into a standard list of dictionaries
            return [dict(row) for row in results]
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return []

def update_tower_status(tower_id, new_status):
    """
    Updates the operational status of a specific tower.
    (This function's core logic remains the same as it only targets the Status column).
    """
    if new_status not in ('Active', 'Maintenance'):
        print("❌ Error: Invalid status. Must be 'Active' or 'Maintenance'.")
        return False
        
    try:
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            sql = "UPDATE Tower SET Status = ? WHERE TowerID = ?"
            cursor.execute(sql, (new_status, tower_id))
            if cursor.rowcount == 0:
                print(f"⚠️ Warning: No tower found with ID '{tower_id}'.")
                return False
            conn.commit()
            print(f"✅ Success: Tower '{tower_id}' status updated to '{new_status}'.")
            return True
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return False

# This block demonstrates how to use the updated functions.
# You can run `python tower_management.py` to test this module independently.
if __name__ == '__main__':
    print("--- 🗼 Tower Management Demo (Geospatial Version) ---")
    
    # 1. View all towers populated by the simulator
    print("\n--- Current Towers in Network (from simulator) ---")
    all_towers = view_all_towers()
    if all_towers:
        print(tabulate(all_towers, headers="keys", tablefmt="grid"))
    else:
        print("No towers found. Run data_simulator.py first.")

    # 2. Add a new tower with full geospatial details
    # Using coordinates for a location in Chennai (e.g., Nungambakkam)
    print("\n--- Adding a New Tower in Nungambakkam ---")
    add_tower("TWR_06", "Chennai-Nungambakkam", 13.0610, 80.2449, 1500.0, 3.5, "Active")
    
    # 3. Update a tower's status
    print("\n--- Performing Maintenance on TWR_02 ---")
    update_tower_status("TWR_02", "Maintenance")

    # 4. View all towers again to see the changes
    print("\n--- Towers in Network After Updates ---")
    all_towers_updated = view_all_towers()
    if all_towers_updated:
        print(tabulate(all_towers_updated, headers="keys", tablefmt="grid"))
