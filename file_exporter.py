# file_exporter.py (Handles exporting data to Markdown files)

import os
from datetime import datetime
from tabulate import tabulate
import pandas as pd
from typing import List, Dict, Any, Union

EXPORTS_DIR = "exports"

def export_to_markdown(data: Union[List[Dict[str, Any]], pd.DataFrame], filename_prefix: str):
    """
    Exports data (either a list of dicts or a pandas DataFrame) to a Markdown file.
    Automatically creates the 'exports' directory if it's missing.
    
    Args:
        data: The data to be exported.
        filename_prefix: A prefix for the filename (e.g., 'anomaly_report').
    """
    # Check if the data is None or an empty list/DataFrame
    is_empty = (data is None) or \
               (isinstance(data, pd.DataFrame) and data.empty) or \
               (isinstance(data, list) and not data)
               
    if is_empty:
        print("No data available to export.")
        return

    try:
        # Automatically create the 'exports' directory if it doesn't exist
        if not os.path.exists(EXPORTS_DIR):
            os.makedirs(EXPORTS_DIR)
            print(f"✅ Created missing directory: {EXPORTS_DIR}")

        # Create a unique filename with a timestamp to prevent overwriting old reports
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{filename_prefix}_{timestamp}.md"
        filepath = os.path.join(EXPORTS_DIR, filename)

        # Use tabulate to convert the data into a Markdown-formatted table
        markdown_table = tabulate(data, headers="keys", tablefmt="pipe")
        
        # Write the report content to the file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"# {filename_prefix.replace('_', ' ').title()} Report\n\n")
            f.write(f"Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(markdown_table)
            
        print(f"✅ Success: Report exported to {filepath}")
        
    except Exception as e:
        print(f"❌ Error exporting file: {e}")

if __name__ == '__main__':
    # This block allows you to test this module independently
    print("--- Running Standalone File Exporter Test ---")
    
    # Create some sample data to test the exporter
    sample_list_data = [
        {'ID': 1, 'Name': 'Test A', 'Value': 100},
        {'ID': 2, 'Name': 'Test B', 'Value': 200}
    ]
    
    print("\nTesting export with a list of dictionaries...")
    export_to_markdown(sample_list_data, "test_list_report")

    print("\nTesting export with an empty list...")
    export_to_markdown([], "empty_report")
