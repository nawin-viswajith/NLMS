# app_utils.py (Corrected Version)

from tabulate import tabulate
from file_exporter import export_to_markdown
import pandas as pd # Import pandas

def handle_large_data_display(data, title, filename_prefix):
    """
    Handles display and export for both lists and pandas DataFrames.
    """
    is_empty = (data is None) or (isinstance(data, pd.DataFrame) and data.empty) or (isinstance(data, list) and not data)
    if is_empty:
        print(f"No data found for '{title}'.")
        return

    # Use .shape[0] for DataFrame length, len() for list length
    total_rows = data.shape[0] if isinstance(data, pd.DataFrame) else len(data)

    print(f"\n--- {title} (Showing first 10 of {total_rows} results) ---")
    
    # Use .head(10) for DataFrame preview, slicing for list preview
    preview_data = data.head(10) if isinstance(data, pd.DataFrame) else data[:10]
    print(tabulate(preview_data, headers="keys", tablefmt="grid"))
    
    if total_rows > 10:
        choice = input("\nDo you want to export the full report to a Markdown file? (y/n): ").lower()
        if choice == 'y':
            export_to_markdown(data, filename_prefix)   