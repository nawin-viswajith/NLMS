# app_utils.py (Handles the "preview and export" user interface logic)

from tabulate import tabulate
import pandas as pd
from typing import List, Dict, Any, Union

# Import our custom file exporter
from file_exporter import export_to_markdown

def handle_large_data_display(data: Union[List[Dict[str, Any]], pd.DataFrame], title: str, filename_prefix: str):
    """
    Handles the display logic for large datasets: shows a preview and asks the user to export the full data.
    This function is designed to handle both standard lists of dictionaries and pandas DataFrames.
    
    Args:
        data: The dataset to display (can be a list or DataFrame).
        title: The title to be displayed for the report preview.
        filename_prefix: The prefix to use for the exported Markdown file.
    """
    # Check if the data is None or an empty list/DataFrame
    is_empty = (data is None) or \
               (isinstance(data, pd.DataFrame) and data.empty) or \
               (isinstance(data, list) and not data)

    if is_empty:
        print(f"No data found for '{title}'.")
        return

    # Determine the total number of rows, handling both lists and DataFrames
    total_rows = data.shape[0] if isinstance(data, pd.DataFrame) else len(data)

    print(f"\n--- {title} (Showing first 10 of {total_rows} results) ---")
    
    # Get a preview of the first 10 rows
    preview_data = data.head(10) if isinstance(data, pd.DataFrame) else data[:10]
    print(tabulate(preview_data, headers="keys", tablefmt="grid"))
    
    # If there are more than 10 rows, offer to export the full report
    if total_rows > 10:
        choice = input("\nDo you want to export the full report to a Markdown file? (y/n): ").lower()
        if choice == 'y':
            export_to_markdown(data, filename_prefix)

if __name__ == '__main__':
    # This block allows you to test this module independently
    print("--- Running Standalone App Utilities Test ---")
    
    # Create sample data to test the display helper
    sample_large_list = [{'Row': i, 'Data': f'Value_{i}'} for i in range(1, 21)]
    
    print("\nTesting display helper with a list of 20 items...")
    # This will show a preview of 10 and then ask to export
    handle_large_data_display(sample_large_list, "Sample List Report", "sample_list_export")

    print("\nTesting display helper with a small list of 5 items...")
    # This will only show the 5 items and will not ask to export
    handle_large_data_display(sample_large_list[:5], "Small List Report", "small_list_export")
