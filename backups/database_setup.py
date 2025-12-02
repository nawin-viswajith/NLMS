# database_setup.py

import sqlite3
import os

DB_FILE = "nlms.db"

def create_database():
    """
    Creates the SQLite database with new geospatial columns.
    """
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
        print(f"Removed old database file: {DB_FILE}")

    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        print(f"Database '{DB_FILE}' created successfully.")

        # --- UPDATED TOWER TABLE ---
        # Added Latitude, Longitude, and CoverageRadiusKM
        cursor.execute("""
        CREATE TABLE Tower (
            TowerID TEXT PRIMARY KEY,
            Location TEXT NOT NULL,
            Latitude REAL NOT NULL,
            Longitude REAL NOT NULL,
            Capacity REAL NOT NULL,
            CoverageRadiusKM REAL NOT NULL,
            Status TEXT NOT NULL CHECK(Status IN ('Active', 'Maintenance'))
        );
        """)
        print("Table 'Tower' created successfully with geospatial columns.")

        # --- UPDATED CUSTOMER TABLE ---
        # Added Latitude and Longitude
        cursor.execute("""
        CREATE TABLE Customer (
            CustomerID INTEGER PRIMARY KEY AUTOINCREMENT,
            Name TEXT NOT NULL,
            Latitude REAL NOT NULL,
            Longitude REAL NOT NULL,
            Location TEXT,
            PlanType TEXT
        );
        """)
        print("Table 'Customer' created successfully with geospatial columns.")

        # --- USAGELOG TABLE (No changes needed) ---
        cursor.execute("""
        CREATE TABLE UsageLog (
            UsageID INTEGER PRIMARY KEY AUTOINCREMENT,
            CustomerID INTEGER,
            TowerID TEXT,
            CallDuration REAL,
            DataUsed REAL,
            SMSCount INTEGER,
            Timestamp TEXT NOT NULL,
            FOREIGN KEY (CustomerID) REFERENCES Customer (CustomerID),
            FOREIGN KEY (TowerID) REFERENCES Tower (TowerID)
        );
        """)
        print("Table 'UsageLog' created successfully.")
        
        # --- Other tables (no changes) ---
        cursor.execute("CREATE TABLE PredictedLoad (PredictionID INTEGER PRIMARY KEY, TowerID TEXT, Timestamp TEXT NOT NULL, PredictedUtilization REAL NOT NULL, FOREIGN KEY (TowerID) REFERENCES Tower (TowerID));")
        print("Table 'PredictedLoad' created successfully.")
        
        cursor.execute("CREATE TABLE AnomalyAlert (AlertID INTEGER PRIMARY KEY, TowerID TEXT, Timestamp TEXT NOT NULL, Description TEXT, FOREIGN KEY (TowerID) REFERENCES Tower (TowerID));")
        print("Table 'AnomalyAlert' created successfully.")

        conn.commit()
        print("Database schema updated and changes committed.")

    except sqlite3.Error as e:
        print(f"An error occurred: {e}")
    finally:
        if conn:
            conn.close()
            print("Database connection closed.")

if __name__ == '__main__':
    create_database()