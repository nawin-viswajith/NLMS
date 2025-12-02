# customer_management.py (Handles viewing of customer data)

import sqlite3
from typing import List, Dict, Any

DB_FILE = "nlms.db"

def view_all_customers() -> List[Dict[str, Any]]:
    """
    Retrieves all customers from the Customer table with their complete details.
    """
    try:
        with sqlite3.connect(DB_FILE) as conn:
            # Use sqlite3.Row to fetch results as dictionary-like objects
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Select all relevant columns for the customer report
            sql = "SELECT CustomerID, Name, Latitude, Longitude, Location, PlanType FROM Customer ORDER BY CustomerID"
            cursor.execute(sql)
            results = cursor.fetchall()
            
            # Convert the database rows into a standard list of dictionaries for easy use
            return [dict(row) for row in results]
            
    except sqlite3.Error as e:
        print(f"❌ Database error while viewing customers: {e}")
        return []

if __name__ == '__main__':
    # This block allows you to test this module independently
    from tabulate import tabulate
    print("--- Running Standalone Customer Viewer Test ---")
    
    customers = view_all_customers()
    if customers:
        print(f"\n--- Found {len(customers)} Customer Profiles (Showing first 10) ---")
        # Display a preview of the first 10 customers
        print(tabulate(customers[:10], headers="keys", tablefmt="grid"))
    else:
        print("No customers found in the database. Run data_simulator.py first.")
