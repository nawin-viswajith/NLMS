# customer_management.py

import sqlite3

DB_FILE = "nlms.db"

def view_all_customers():
    """Retrieves all customers from the Customer table."""
    try:
        with sqlite3.connect(DB_FILE) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            sql = "SELECT CustomerID, Name, Location, PlanType FROM Customer ORDER BY CustomerID"
            cursor.execute(sql)
            results = cursor.fetchall()
            # Convert the database rows into a list of dictionaries
            return [dict(row) for row in results]
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return []