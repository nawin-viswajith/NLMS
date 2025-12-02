# main.py (Updated with Preview & Export)

import os
from tower_management_old import add_tower, view_all_towers, update_tower_status
from load_analysis import calculate_average_load, generate_report
from customer_management import view_all_customers
from forecasting_engine import predict_future_load
from anomaly_engine import find_anomalies
from app_utils import handle_large_data_display # <-- New import

def display_menu():
    """Prints the main menu options to the console."""
    print("\n--- 📡 Network Load Monitoring System ---")
    print("--- Reports & Analysis ---")
    print("1. Generate Network Load Report")
    print("2. Generate Load Forecast (AI)")
    print("3. Scan for Anomalies (AI)")
    print("--- Data Management & Views ---")
    print("4. View All Towers")
    print("5. View All Customers")
    print("6. Add a New Tower")
    print("7. Update Tower Status")
    print("8. Exit")
    print("----------------------------------------")

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def main():
    """The main function to run the application loop."""
    while True:
        display_menu()
        choice = input("Enter your choice (1-8): ")
        clear_screen()

        if choice == '1':
            print("--- 📊 Generating Network Load Report ---")
            try:
                hours = int(input("Enter time window for report (in hours, e.g., 24): "))
                load_data = calculate_average_load(time_window_hours=hours)
                generate_report(load_data) # This report is already a summary, so no change needed
            except ValueError:
                print("❌ Invalid input.")
        
        elif choice == '2':
            # This logic remains the same as it's a specific forecast
            print("--- 🤖 AI Load Forecast ---")
            # ... (forecast code is unchanged)
            tower_id = input("Enter Tower ID to forecast (e.g., TWR_01): ").upper()
            try:
                hours = int(input("Enter number of hours to predict (e.g., 12): "))
                # forecast logic remains here...
                from tabulate import tabulate
                predictions = predict_future_load(tower_id, hours)
                if predictions:
                    print(f"\n--- Forecast for Tower {tower_id} ---")
                    print(tabulate(predictions, headers=["Timestamp", "Predicted Load (MB/hr)"], tablefmt="grid"))
            except ValueError:
                print("❌ Invalid input.")

        elif choice == '3':
            anomalies = find_anomalies()
            # Use our new helper function for the anomalies report
            handle_large_data_display(anomalies, "Anomaly Scan Results", "anomaly_report")

        elif choice == '4':
            towers = view_all_towers()
            # Use our new helper function
            handle_large_data_display(towers, "All Network Towers", "tower_report")

        elif choice == '5':
            customers = view_all_customers()
            # Use our new helper function
            handle_large_data_display(customers, "All Customers", "customer_report")
        
        elif choice == '6':
            print("--- ➕ Add a New Tower ---")
            try:
                tower_id = input("Enter Tower ID: "); location = input("Enter Location: ")
                capacity = float(input("Enter Capacity (in MB/hr): "))
                add_tower(tower_id, location, capacity)
            except ValueError:
                print("❌ Invalid input. Capacity must be a number.")

        elif choice == '7':
            print("--- 🔄 Update Tower Status ---")
            tower_id = input("Enter Tower ID to update: ")
            new_status = input("Enter new status ('Active' or 'Maintenance'): ").capitalize()
            update_tower_status(tower_id, new_status)

        elif choice == '8':
            print("Exiting application. Goodbye!")
            break
        else:
            print("❌ Invalid choice.")
        
        input("\nPress Enter to return to the menu...")
        clear_screen()

if __name__ == "__main__":
    main()