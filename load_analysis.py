# load_analysis.py (Calculates current network performance)

import sqlite3
from datetime import datetime, timedelta
from tabulate import tabulate
from typing import List, Dict, Any

DB_FILE = "nlms.db"
UTILIZATION_THRESHOLD = 75.0  # Towers above 75% are flagged as overloaded

def calculate_average_load(time_window_hours: int = 24) -> List[Dict[str, Any]]:
    """
    Calculates the average hourly load for each active tower over a given time window.
    
    Args:
        time_window_hours (int): The number of hours in the past to analyze.
        
    Returns:
        A list of dictionaries, where each dictionary represents a tower's performance.
    """
    print(f"Analyzing average hourly load for the last {time_window_hours} hour(s)...")
    
    start_time = datetime.now() - timedelta(hours=time_window_hours)
    start_time_iso = start_time.isoformat()

    results: List[Dict[str, Any]] = []
    try:
        with sqlite3.connect(DB_FILE) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            # This SQL query calculates the average load and utilization for active towers
            sql = """
            SELECT
                t.TowerID,
                t.Location,
                t.Capacity,
                -- Calculate Average Hourly Load by dividing total usage by the number of hours in the window
                (COALESCE(SUM(ul.DataUsed), 0) / ?) AS AvgHourlyLoad,
                -- Calculate Utilization based on the Average Hourly Load and tower capacity
                ((COALESCE(SUM(ul.DataUsed), 0) / ?) * 100.0 / t.Capacity) AS Utilization
            FROM
                Tower t
            LEFT JOIN
                UsageLog ul ON t.TowerID = ul.TowerID AND ul.Timestamp >= ?
            WHERE
                t.Status = 'Active'
            GROUP BY
                t.TowerID
            ORDER BY
                Utilization DESC;
            """
            
            # The time_window_hours parameter is passed twice for the two divisions in the query
            cursor.execute(sql, (time_window_hours, time_window_hours, start_time_iso))
            rows = cursor.fetchall()
            results = [dict(row) for row in rows]
            
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")

    return results

def generate_report(load_data: List[Dict[str, Any]]):
    """
    Generates and prints a formatted report from the calculated load data.
    """
    if not load_data:
        print("No active towers found to report on for the specified time window.")
        return

    headers = ["Tower ID", "Location", "Capacity (MB/hr)", "Avg Load (MB/hr)", "Avg Utilization (%)", "Status"]
    table_data = []

    for tower in load_data:
        utilization = tower.get('Utilization', 0)
        # Simple rule-based alert for immediate feedback
        status = "🚨 OVERLOAD 🚨" if utilization > UTILIZATION_THRESHOLD else "✅ OK"
        
        table_data.append([
            tower['TowerID'],
            tower['Location'],
            f"{tower['Capacity']:.2f}",
            f"{tower['AvgHourlyLoad']:.2f}",
            f"{utilization:.2f}",
            status
        ])
    
    print(f"\n--- 📈 Average Hourly Load Report ---")
    print(f"Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(tabulate(table_data, headers=headers, tablefmt="grid"))


if __name__ == '__main__':
    # This block allows you to test this module independently
    print("--- Running Standalone Load Analysis Test ---")
    # A 24-hour window gives a good daily average.
    average_load_data = calculate_average_load(time_window_hours=24)
    generate_report(average_load_data)
