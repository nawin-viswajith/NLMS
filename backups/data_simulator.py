# data_simulator.py (Updated for High-Traffic Geospatial Analysis)

import sqlite3
import random
from datetime import datetime, timedelta

DB_FILE = "nlms.db"
NUM_CUSTOMERS = 1000
SIMULATION_DAYS = 30

# Define a geographical bounding box for Chennai
CHENNAI_LAT_RANGE = (12.9, 13.2)
CHENNAI_LON_RANGE = (80.1, 80.3)

PLAN_TYPES = ["Prepaid-Basic", "Prepaid-Pro", "Postpaid-Silver", "Postpaid-Gold"]

def populate_towers():
    """
    Ensures the database has a set of default towers with geospatial data.
    """
    print("Populating default network towers with geospatial data...")
    towers = [
        ("TWR_01", "Chennai-T.Nagar"),
        ("TWR_02", "Chennai-Adyar"),
        ("TWR_03", "Chennai-Velachery"),
        ("TWR_04", "Chennai-Guindy"),
        ("TWR_05", "Chennai-Anna Nagar")
    ]
    towers_with_geo = []
    for tower_id, location in towers:
        lat = random.uniform(*CHENNAI_LAT_RANGE)
        lon = random.uniform(*CHENNAI_LON_RANGE)
        # --- NEW: Increased tower capacity to handle Gigabytes of traffic ---
        capacity = random.choice([150000.0, 200000.0]) # Capacity in MB/hr (e.g., ~150-200 GB/hr)
        radius_km = round(random.uniform(2.0, 5.0), 1)
        towers_with_geo.append((tower_id, location, lat, lon, capacity, radius_km, "Active"))

    try:
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM Tower")
            cursor.executemany("""
                INSERT INTO Tower (TowerID, Location, Latitude, Longitude, Capacity, CoverageRadiusKM, Status) 
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, towers_with_geo)
            conn.commit()
            print(f"✅ Success: {len(towers_with_geo)} high-capacity towers populated.")
    except sqlite3.Error as e:
        print(f"❌ Database error while populating towers: {e}")

def populate_customers():
    """Generates and inserts detailed dummy customer data with locations."""
    print(f"Generating {NUM_CUSTOMERS} detailed customer profiles with locations...")
    customers = []
    for i in range(1, NUM_CUSTOMERS + 1):
        name = f"Customer_{i:04d}"
        lat = random.uniform(*CHENNAI_LAT_RANGE)
        lon = random.uniform(*CHENNAI_LON_RANGE)
        plan_type = random.choice(PLAN_TYPES)
        customers.append((name, lat, lon, "Chennai", plan_type))

    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Customer")
        cursor.executemany("""
            INSERT INTO Customer (Name, Latitude, Longitude, Location, PlanType) 
            VALUES (?, ?, ?, ?, ?)
        """, customers)
        conn.commit()
    print(f"✅ Success: {NUM_CUSTOMERS} customers populated.")

def get_active_towers():
    """Fetches a list of active tower IDs from the database."""
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT TowerID FROM Tower WHERE Status = 'Active'")
        return [row[0] for row in cursor.fetchall()]

def simulate_usage_logs():
    """Generates realistic, high-traffic usage logs."""
    active_towers = get_active_towers()
    if not active_towers:
        print("❌ Error: No active towers found. Cannot simulate data.")
        return

    print(f"Simulating high-traffic usage logs for the past {SIMULATION_DAYS} days...")
    logs = []
    start_date = datetime.now() - timedelta(days=SIMULATION_DAYS)
    for day in range(SIMULATION_DAYS):
        current_date = start_date + timedelta(days=day)
        for hour in range(24):
            is_peak_hour = (7 <= hour <= 9) or (17 <= hour <= 23)
            num_logs_this_hour = random.randint(50, 100) if is_peak_hour else random.randint(10, 30)
            for _ in range(num_logs_this_hour):
                timestamp = current_date.replace(hour=hour, minute=random.randint(0, 59), second=random.randint(0,59))
                customer_id = random.randint(1, NUM_CUSTOMERS)
                tower_id = random.choice(active_towers)
                
                # --- NEW: Massively increased data usage values to simulate GBs of traffic ---
                if is_peak_hour:
                    call_duration = round(random.uniform(20, 300), 2)
                    # Average around 1.5 GB per log during peak hours
                    data_used = round(random.uniform(500, 2500), 2) # Values in MB
                else:
                    call_duration = round(random.uniform(5, 60), 2)
                    # Average around 0.5 GB per log during off-peak hours
                    data_used = round(random.uniform(100, 1000), 2) # Values in MB
                    
                sms_count = random.randint(0, 5)
                logs.append((customer_id, tower_id, call_duration, data_used, sms_count, timestamp.isoformat()))
    
    print(f"Generated {len(logs)} log entries. Now inserting into database...")
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM UsageLog")
        cursor.executemany("INSERT INTO UsageLog (CustomerID, TowerID, CallDuration, DataUsed, SMSCount, Timestamp) VALUES (?, ?, ?, ?, ?, ?)", logs)
        conn.commit()
    print(f"✅ Success: {len(logs)} high-traffic usage logs inserted.")

if __name__ == '__main__':
    print("--- 📊 Full Data Simulation Started (High-Traffic Geospatial Data) ---")
    populate_towers()
    populate_customers()
    simulate_usage_logs()
    print("--- 🏁 Full Data Simulation Complete ---")