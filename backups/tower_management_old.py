import sqlite3

DB_FILE = "nlms.db"

# In tower_management.py

def add_tower(tower_id, location, latitude, longitude, capacity, radius, status='Active'):
    """Adds a new tower with geospatial data to the Tower table."""
    try:
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            sql = """
                INSERT INTO Tower (TowerID, Location, Latitude, Longitude, Capacity, CoverageRadiusKM, Status) 
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """
            cursor.execute(sql, (tower_id, location, latitude, longitude, capacity, radius, status))
            conn.commit()
            print(f"✅ Success: Tower '{tower_id}' added.")
            return True
    except sqlite3.IntegrityError:
        print(f"⚠️ Error: Tower ID '{tower_id}' already exists.")
        return False
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return False

def view_all_towers():
    """Retrieves and prints all towers from the Tower table."""
    try:
        with sqlite3.connect(DB_FILE) as conn:
            # Setting row_factory makes the output a list of dictionaries, which is easier to work with
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            sql = "SELECT TowerID, Location, Capacity, Status FROM Tower"
            cursor.execute(sql)
            results = cursor.fetchall()
            return [dict(row) for row in results] # Convert rows to a list of standard dicts
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return []

def update_tower_status(tower_id, new_status):
    """Updates the status of a specific tower."""
    # Validate the new status to ensure data integrity
    if new_status not in ('Active', 'Maintenance'):
        print("❌ Error: Invalid status. Must be 'Active' or 'Maintenance'.")
        return False
        
    try:
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            sql = "UPDATE Tower SET Status = ? WHERE TowerID = ?"
            cursor.execute(sql, (new_status, tower_id))
            # Check if any row was actually updated
            if cursor.rowcount == 0:
                print(f"⚠️ Warning: No tower found with ID '{tower_id}'.")
                return False
            conn.commit()
            print(f"✅ Success: Tower '{tower_id}' status updated to '{new_status}'.")
            return True
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return False

# This block demonstrates how to use the functions
if __name__ == '__main__':
    print("--- 🗼 Tower Management Demo ---")
    
    # 1. Add some sample towers
    add_tower("TWR_01", "Chennai-T.Nagar", 1000, "Active")
    add_tower("TWR_02", "Chennai-Adyar", 1200, "Active")
    add_tower("TWR_03", "Chennai-Velachery", 1000, "Active")
    # Try adding a duplicate
    add_tower("TWR_01", "Chennai-T.Nagar", 1000, "Active")

    # 2. View all towers
    print("\n--- Current Towers in Network ---")
    all_towers = view_all_towers()
    if all_towers:
        # Simple print for demonstration
        for tower in all_towers:
            print(f"ID: {tower['TowerID']}, Location: {tower['Location']}, Capacity: {tower['Capacity']} Mbps, Status: {tower['Status']}")
    else:
        print("No towers found.")

    # 3. Update a tower's status
    print("\n--- Performing Maintenance on TWR_03 ---")
    update_tower_status("TWR_03", "Maintenance")
    # Try updating a non-existent tower
    update_tower_status("TWR_99", "Active")

    # 4. View all towers again to see the change
    print("\n--- Towers in Network After Update ---")
    all_towers_updated = view_all_towers()
    if all_towers_updated:
        for tower in all_towers_updated:
            print(f"ID: {tower['TowerID']}, Location: {tower['Location']}, Capacity: {tower['Capacity']} Mbps, Status: {tower['Status']}")