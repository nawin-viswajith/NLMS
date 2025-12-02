# geospatial_analysis.py

import sqlite3
from math import radians, sin, cos, sqrt, atan2

DB_FILE = "nlms.db"

def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculates the distance between two points on Earth (in kilometers)
    using the Haversine formula.
    """
    R = 6371.0  # Radius of Earth in kilometers

    # Convert latitude and longitude from degrees to radians
    lat1_rad = radians(lat1)
    lon1_rad = radians(lon1)
    lat2_rad = radians(lat2)
    lon2_rad = radians(lon2)

    dlon = lon2_rad - lon1_rad
    dlat = lat2_rad - lat1_rad

    # Haversine formula calculation
    a = sin(dlat / 2)**2 + cos(lat1_rad) * cos(lat2_rad) * sin(dlon / 2)**2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    distance = R * c

    return distance

def find_blind_spots():
    """
    Analyzes all customers to find those who are not within the
    coverage radius of any active tower.
    """
    print("Analyzing network for blind spots...")
    try:
        with sqlite3.connect(DB_FILE) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            # 1. Fetch all customers with their locations
            cursor.execute("SELECT CustomerID, Name, Latitude, Longitude FROM Customer")
            customers = [dict(row) for row in cursor.fetchall()]

            # 2. Fetch all *active* towers with their locations and coverage radii
            cursor.execute("SELECT TowerID, Latitude, Longitude, CoverageRadiusKM FROM Tower WHERE Status = 'Active'")
            active_towers = [dict(row) for row in cursor.fetchall()]

            if not active_towers:
                print("No active towers found to analyze coverage.")
                return []

            print(f"Checking {len(customers)} customers against {len(active_towers)} active towers...")
            uncovered_customers = []

            # 3. For each customer, check if they are covered by any tower
            for customer in customers:
                is_covered = False
                for tower in active_towers:
                    # Calculate distance from customer to the current tower
                    distance = haversine_distance(customer['Latitude'], customer['Longitude'], 
                                                  tower['Latitude'], tower['Longitude'])
                    
                    # If the distance is within the tower's radius, the customer is covered
                    if distance <= tower['CoverageRadiusKM']:
                        is_covered = True
                        break  # No need to check other towers, move to the next customer

                # 4. If, after checking all towers, the customer is still not covered, add them to our list
                if not is_covered:
                    uncovered_customers.append(customer)

            print(f"Analysis complete. Found {len(uncovered_customers)} customers in blind spots.")
            return uncovered_customers

    except sqlite3.Error as e:
        print(f"❌ Database error during blind spot analysis: {e}")
        return None