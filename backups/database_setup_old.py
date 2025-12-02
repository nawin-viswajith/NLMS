import sqlite3
import os

DB_FILE = "nlms.db"

def create_database():
    """
    Creates the SQLite database and all necessary tables if they don't already exist.
    """
    # Remove the old database file if it exists, to start fresh.
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
        print(f"Removed old database file: {DB_FILE}")

    try:
        # Connect to the database file (this will create it if it doesn't exist)
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        print(f"Database '{DB_FILE}' created successfully.")

        # --- CREATE TOWER TABLE ---
        # Stores information about each cellular tower.
        cursor.execute("""
        CREATE TABLE Tower (
            TowerID TEXT PRIMARY KEY,
            Location TEXT NOT NULL,
            Capacity REAL NOT NULL,
            Status TEXT NOT NULL CHECK(Status IN ('Active', 'Maintenance'))
        );
        """)
        print("Table 'Tower' created successfully.")

        # --- CREATE CUSTOMER TABLE ---
        # Stores basic information about customers.
        cursor.execute("""
        CREATE TABLE Customer (
            CustomerID INTEGER PRIMARY KEY AUTOINCREMENT,
            Name TEXT NOT NULL,
            Location TEXT,
            PlanType TEXT
        );
        """)
        print("Table 'Customer' created successfully.")

        # --- CREATE USAGELOG TABLE ---
        # The main transactional table to log all network usage.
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
        
        # --- CREATE PREDICTEDLOAD TABLE ---
        # Stores the output from the forecasting model.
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
        
        # --- CREATE ANOMALYALERT TABLE ---
        # Logs all anomalies detected by the ML model.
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

        # Commit the changes to the database
        conn.commit()
        print("Database schema created and changes committed.")

    except sqlite3.Error as e:
        print(f"An error occurred: {e}")
    finally:
        # Close the connection
        if conn:
            conn.close()
            print("Database connection closed.")

if __name__ == '__main__':
    create_database()