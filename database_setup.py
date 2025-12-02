# database_setup.py (Defines the complete database schema)

import sqlite3
import os
from typing import Optional, Any

DB_FILE = "nlms.db"

def create_database():
    """
    Creates the SQLite database and all necessary tables with the final schema.
    If the database file already exists, it will be removed to ensure a fresh start.
    """
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
        print(f"Removed old database file: {DB_FILE}")

    try:
        conn: Optional[sqlite3.Connection] = None
        conn = sqlite3.connect(DB_FILE)
        cursor: sqlite3.Cursor = conn.cursor()
        print(f"Database '{DB_FILE}' created successfully.")

        # --- TOWER TABLE (with Geospatial Columns) ---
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
        print("Table 'Tower' created successfully.")

        # --- CUSTOMER TABLE (with Geospatial Columns) ---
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
        print("Table 'Customer' created successfully.")

        # --- USAGELOG TABLE ---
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
        
        # --- PREDICTEDLOAD TABLE ---
        cursor.execute("""
        CREATE TABLE PredictedLoad (
            PredictionID INTEGER PRIMARY KEY AUTOINCREMENT,
            TowerID TEXT,
            Timestamp TEXT NOT NULL,
            PredictedUtilization REAL NOT NULL,
            FOREIGN KEY (TowerID) REFERENCES Tower (TowerID)
        );
        """)
        print("Table 'PredictedLoad' created successfully.")
        
        # --- ANOMALYALERT TABLE ---
        cursor.execute("""
        CREATE TABLE AnomalyAlert (
            AlertID INTEGER PRIMARY KEY AUTOINCREMENT,
            TowerID TEXT,
            Timestamp TEXT NOT NULL,
            Description TEXT,
            FOREIGN KEY (TowerID) REFERENCES Tower (TowerID)
        );
        """)
        print("Table 'AnomalyAlert' created successfully.")

        conn.commit()
        print("✅ Database schema created and changes committed.")

    except sqlite3.Error as e:
        print(f"❌ An error occurred: {e}")
    finally:
        if conn:
            conn.close()
            print("Database connection closed.")

if __name__ == '__main__':
    create_database()
