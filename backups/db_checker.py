import sqlite3
from tabulate import tabulate

DB_FILE = "nlms.db"

def check_database_contents():
    """Checks the contents of key tables to help debug."""
    print("--- 🕵️ Database Content Check ---")
    try:
        with sqlite3.connect(DB_FILE) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            # 1. Check total number of usage logs
            cursor.execute("SELECT COUNT(*) FROM UsageLog;")
            log_count = cursor.fetchone()[0]
            print(f"\n[INFO] Total rows in UsageLog table: {log_count}")

            # 2. If logs exist, show a few samples
            if log_count > 0:
                print("\n--- Sample of 5 rows from UsageLog ---")
                cursor.execute("SELECT CustomerID, TowerID, DataUsed, Timestamp FROM UsageLog LIMIT 5;")
                rows = cursor.fetchall()
                headers = ["CustomerID", "TowerID", "DataUsed", "Timestamp"]
                print(tabulate([dict(row) for row in rows], headers="keys", tablefmt="grid"))
                
                # 3. Check the total sum of DataUsed
                cursor.execute("SELECT SUM(DataUsed) FROM UsageLog;")
                total_data = cursor.fetchone()[0]
                print(f"\n[INFO] Total sum of 'DataUsed' column across all logs: {total_data:.2f} MB")
            else:
                print("\n[CONCLUSION] The UsageLog table is empty. The data simulator needs to be run.")

    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")

if __name__ == '__main__':
    check_database_contents()