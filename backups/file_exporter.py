# file_exporter.py (Final, Robust Version)

import os
from datetime import datetime
from tabulate import tabulate
import pandas as pd

EXPORTS_DIR = "exports"

def export_to_markdown(data, filename_prefix):
    """
    Exports data (list of dicts or DataFrame) to a Markdown file.
    Automatically creates the 'exports' directory if it doesn't exist.
    """
    is_empty = (data is None) or (isinstance(data, pd.DataFrame) and data.empty) or (isinstance(data, list) and not data)
    if is_empty:
        print("No data to export.")
        return None
        
    try:
        # --- NEW: Automatically create the directory if it's missing ---
        if not os.path.exists(EXPORTS_DIR):
            os.makedirs(EXPORTS_DIR)
            print(f"✅ Created missing directory: {EXPORTS_DIR}")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{filename_prefix}_{timestamp}.md"
        filepath = os.path.join(EXPORTS_DIR, filename)

        markdown_table = tabulate(data, headers="keys", tablefmt="pipe")
        
        with open(filepath, 'w') as f:
            f.write(f"# {filename_prefix.replace('_', ' ').title()} Report\n\n")
            f.write(f"Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(markdown_table)
            
        print(f"✅ Success: Report exported to {filepath}")
        return filepath
        
    except Exception as e:
        print(f"❌ Error exporting file: {e}")
        return None