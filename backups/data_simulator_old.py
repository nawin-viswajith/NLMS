# data_simulator.py (Final, Corrected Version)

import sqlite3
import random
from datetime import datetime, timedelta

DB_FILE = "nlms.db"
NUM_CUSTOMERS = 500
SIMULATION_DAYS = 30

LOCATIONS = ["Chennai-T.Nagar", "Chennai-Adyar", "Chennai-Velachery", "Chennai-Guindy", "Chennai-Anna Nagar"]
PLAN_TYPES = ["Prepaid-Basic", "Prepaid-Pro", "Postpaid-Silver", "Postpaid-Gold", "Postpaid-Platinum"]

# --- NEW FUNCTION TO POPULATE TOWERS ---
def populate_towers():
    """
    Ensures the database has a set of default towers.
    """
    print("Populating default network towers...")
    towers = [
        ("TWR_01", "Chennai-T.Nagar", 1000.0, "Active"),
        ("TWR_02", "Chennai-Adyar", 1200.0, "Active"),
        ("TWR_03", "Chennai-Velachery", 1000.0, "Active")
    ]
    try:
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            # Clear existing towers to ensure a fresh start
            cursor.execute("DELETE FROM Tower")
            # Use executemany for efficient insertion
            cursor.executemany("INSERT INTO Tower (TowerID, Location, Capacity, Status) VALUES (?, ?, ?, ?)", towers)
            conn.commit()
            print(f"✅ Success: {len(towers)} towers populated.")
    except sqlite3.Error as e:
        print(f"❌ Database error while populating towers: {e}")

def get_active_towers():
    """Fetches a list of active tower IDs from the database."""
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT TowerID FROM Tower WHERE Status = 'Active'")
        return [row[0] for row in cursor.fetchall()]

def populate_customers():
    """Generates and inserts detailed dummy customer data."""
    print(f"Generating {NUM_CUSTOMERS} detailed customer profiles...")
    customers = []
    for i in range(1, NUM_CUSTOMERS + 1):
        name = f"Customer_{i:03d}"
        location = random.choice(LOCATIONS)
        plan_type = random.choice(PLAN_TYPES)
        customers.append((name, location, plan_type))

    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Customer")
        cursor.executemany("INSERT INTO Customer (Name, Location, PlanType) VALUES (?, ?, ?)", customers)
        conn.commit()
    print(f"✅ Success: {NUM_CUSTOMERS} customers populated.")

def simulate_usage_logs():
    """Generates realistic usage logs for the defined simulation period."""
    active_towers = get_active_towers()
    if not active_towers:
        print("❌ Error: No active towers found. Cannot simulate data.")
        return

    print(f"Simulating realistic usage logs for the past {SIMULATION_DAYS} days...")
    # (The rest of this function remains the same)
    logs = []
    start_date = datetime.now() - timedelta(days=SIMULATION_DAYS)
    for day in range(SIMULATION_DAYS):
        current_date = start_date + timedelta(days=day)
        for hour in range(24):
            is_peak_hour = (7 <= hour <= 9) or (17 <= hour <= 23)
            num_logs_this_hour = random.randint(20, 40) if is_peak_hour else random.randint(1, 10)
            for _ in range(num_logs_this_hour):
                timestamp = current_date.replace(hour=hour, minute=random.randint(0, 59))
                customer_id = random.randint(1, NUM_CUSTOMERS)
                tower_id = random.choice(active_towers)
                if is_peak_hour:
                    call_duration, data_used = round(random.uniform(20, 300), 2), round(random.uniform(5, 50), 2)
                else:
                    call_duration, data_used = round(random.uniform(5, 60), 2), round(random.uniform(1, 20), 2)
                sms_count = random.randint(0, 5)
                logs.append((customer_id, tower_id, call_duration, data_used, sms_count, timestamp.isoformat()))
    
    print(f"Generated {len(logs)} log entries. Now inserting into database...")
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM UsageLog")
        cursor.executemany("INSERT INTO UsageLog (CustomerID, TowerID, CallDuration, DataUsed, SMSCount, Timestamp) VALUES (?, ?, ?, ?, ?, ?)", logs)
        conn.commit()
    print(f"✅ Success: {len(logs)} usage logs inserted.")

if __name__ == '__main__':
    print("--- 📊 Full Data Simulation Started ---")
    # --- UPDATED: Call the new function first ---
    populate_towers()
    populate_customers()
    simulate_usage_logs()
    print("--- 🏁 Full Data Simulation Complete ---")