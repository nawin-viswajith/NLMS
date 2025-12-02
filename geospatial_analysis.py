# geospatial_analysis.py (Corrected for Accurate Distance Calculation)

import sqlite3
from math import radians, sin, cos, sqrt, atan2
from typing import List, Dict, Any, Optional

DB_FILE = "nlms.db"

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculates the distance between two points on Earth (in kilometers)
    using the Haversine formula.
    """
    R = 6371.0  # Radius of Earth in kilometers

    lat1_rad, lon1_rad, lat2_rad, lon2_rad = map(radians, [lat1, lon1, lat2, lon2])

    dlon = lon2_rad - lon1_rad
    dlat = lat2_rad - lat1_rad

    a = sin(dlat / 2)**2 + cos(lat1_rad) * cos(lat2_rad) * sin(dlon / 2)**2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    distance = R * c

    return distance

def find_poor_signal_areas() -> Optional[List[Dict[str, Any]]]:
    """
    Analyzes all customers to find those covered by one or fewer active towers.
    """
    print("Analyzing network for poor signal areas...")
    try:
        with sqlite3.connect(DB_FILE) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute("SELECT CustomerID, Name, Latitude, Longitude FROM Customer")
            customers = [dict(row) for row in cursor.fetchall()]

            cursor.execute("SELECT TowerID, Latitude, Longitude, CoverageRadiusKM FROM Tower WHERE Status = 'Active'")
            active_towers = [dict(row) for row in cursor.fetchall()]

            if not active_towers:
                print("No active towers found to analyze coverage.")
                return []

            print(f"Checking {len(customers)} customers against {len(active_towers)} active towers...")
            underserved_customers: List[Dict[str, Any]] = []

            # --- DEBUG: Add a counter to limit debug prints ---
            debug_counter = 0

            for customer in customers:
                covering_towers_count = 0
                for tower in active_towers:
                    # --- CORE LOGIC: Ensure data types are correct ---
                    cust_lat = float(customer['Latitude'])
                    cust_lon = float(customer['Longitude'])
                    tower_lat = float(tower['Latitude'])
                    tower_lon = float(tower['Longitude'])
                    tower_radius = float(tower['CoverageRadiusKM'])

                    distance = haversine_distance(cust_lat, cust_lon, tower_lat, tower_lon)
                    
                    # --- DEBUG: Print the calculation for the first 5 checks ---
                    if debug_counter < 5:
                        print(f"[Debug] Customer {customer['CustomerID']} to Tower {tower['TowerID']}: Distance = {distance:.2f} km. Radius = {tower_radius} km.")
                        debug_counter += 1

                    if distance <= tower_radius:
                        covering_towers_count += 1
                
                if covering_towers_count <= 1:
                    customer['CoveringTowers'] = covering_towers_count
                    underserved_customers.append(customer)

            print(f"Analysis complete. Found {len(underserved_customers)} customers in poor signal areas.")
            return underserved_customers

    except sqlite3.Error as e:
        print(f"❌ Database error during poor signal analysis: {e}")
        return None

