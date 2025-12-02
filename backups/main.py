# main.py (Final Version with All Features & Automated Training)

import os
import subprocess
import sys # <-- NEW: Import the 'sys' module
from tabulate import tabulate

# Import functions from all our modules
from tower_management import add_tower, view_all_towers, update_tower_status
from load_analysis import calculate_average_load, generate_report
from customer_management import view_all_customers
from forecasting_engine import predict_future_load
from anomaly_engine import find_anomalies
from geospatial_analysis import find_poor_signal_areas
from app_utils import handle_large_data_display

def display_menu():
    """Prints the main menu options to the console."""
    print("\n--- 📡 Network Load Monitoring System ---")
    print("--- AI & Geospatial Analysis ---")
    print("1. Generate Load Forecast (AI)")
    print("2. Scan for Anomalies (AI)")
    print("3. Analyze Poor Signal Areas (GIS)")
    print("--- Reports & Data Views ---")
    print("4. Generate Network Load Report")
    print("5. View All Towers")
    print("6. View All Customers")
    print("--- Management & Training ---")
    print("7. Add a New Tower")
    print("8. Update Tower Status")
    print("9. Retrain All AI Models")
    print("10. Exit")
    print("----------------------------------------")

def clear_screen():
    """Clears the console screen for a cleaner interface."""
    os.system('cls' if os.name == 'nt' else 'clear')

def main():
    """The main function to run the application's interactive loop."""
    while True:
        display_menu()
        choice = input("Enter your choice (1-10): ")
        clear_screen()

        if choice == '1':
            print("--- 🤖 AI Load Forecast ---")
            tower_id = input("Enter Tower ID to forecast (e.g., TWR_01): ").upper()
            try:
                hours = int(input("Enter number of hours to predict (e.g., 12): "))
                predictions = predict_future_load(tower_id, hours)
                if predictions:
                    print(f"\n--- Forecast for Tower {tower_id} ---")
                    print(tabulate(predictions, headers=["Timestamp", "Predicted Load (MB/hr)"], tablefmt="grid"))
            except ValueError:
                print("❌ Invalid input. Please enter a whole number for hours.")

        elif choice == '2':
            print("--- 🔍 Scanning for Anomalies ---")
            anomalies = find_anomalies()
            handle_large_data_display(anomalies, "Anomaly Scan Results", "anomaly_report")

        elif choice == '3':
            print("--- 🗺️ Analyzing Poor Signal Areas ---")
            underserved_customers = find_poor_signal_areas()
            handle_large_data_display(underserved_customers, "Underserved Customers (Poor Signal Areas)", "poor_signal_report")

        elif choice == '4':
            print("--- 📊 Generating Network Load Report ---")
            try:
                hours = int(input("Enter time window for report (in hours, e.g., 24): "))
                load_data = calculate_average_load(time_window_hours=hours)
                generate_report(load_data)
            except ValueError:
                print("❌ Invalid input. Please enter a whole number for hours.")

        elif choice == '5':
            towers = view_all_towers()
            handle_large_data_display(towers, "All Network Towers", "tower_report")

        elif choice == '6':
            customers = view_all_customers()
            handle_large_data_display(customers, "All Customers", "customer_report")
        
        elif choice == '7':
            print("--- ➕ Add a New Tower ---")
            try:
                tower_id = input("Enter Tower ID: ").upper()
                location = input("Enter Location: ")
                lat = float(input("Enter Latitude (e.g., 13.0827): "))
                lon = float(input("Enter Longitude (e.g., 80.2707): "))
                capacity = float(input("Enter Capacity (in MB/hr): "))
                radius = float(input("Enter Coverage Radius (in KM): "))
                # This function call now correctly triggers auto-training
                add_tower(tower_id, location, lat, lon, capacity, radius)
            except ValueError:
                print("❌ Invalid input. Please enter a number for geo/capacity/radius.")

        elif choice == '8':
            print("--- 🔄 Update Tower Status ---")
            tower_id = input("Enter Tower ID to update: ").upper()
            new_status = input("Enter new status ('Active' or 'Maintenance'): ").capitalize()
            # This function call now correctly triggers auto-training or model deletion
            update_tower_status(tower_id, new_status)

        elif choice == '9':
            print("--- 🔄 Retraining All AI Models ---")
            print("This will retrain all forecasting models for active towers and the master anomaly model.")
            print("This may take a few minutes...")
            try:
                # --- CORRECTED LINE ---
                # Use sys.executable to ensure we use the Python from the current virtual environment
                subprocess.run([sys.executable, 'model_trainer.py'], check=True)
                print("\n✅ Success: All models have been retrained with the latest data.")
            except FileNotFoundError:
                print("❌ Error: 'python' command not found. Is Python installed and in your PATH?")
            except subprocess.CalledProcessError as e:
                print(f"❌ An error occurred during model training: {e}")

        elif choice == '10':
            print("Exiting application. Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please enter a number between 1 and 10.")
        
        input("\nPress Enter to return to the menu...")
        clear_screen()

if __name__ == "__main__":
    main()

