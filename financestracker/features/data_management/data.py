import questionary
from rich.console import Console
from rich.panel import Panel
import os
import csv
import json

console = Console()

from config import TRANSACTIONS_FILE, BUDGETS_FILE
EXPORT_DIR = "export"

def _ensure_export_dir_exists():
    """Ensures the export directory exists."""
    if not os.path.exists(EXPORT_DIR):
        os.makedirs(EXPORT_DIR)

def data_management_menu():
    """Main menu for data management."""
    console.print(Panel("[bold yellow]Data Management[/bold yellow]", expand=False))
    
    while True:
        choice = questionary.select(
            "What would you like to do?",
            choices=[
                "Export Data",
                "Import Data",
                "Back to Main Menu"
            ]
        ).ask()

        if choice == "Export Data":
            export_data_menu()
        elif choice == "Import Data":
            import_data_menu()
        elif choice == "Back to Main Menu" or choice is None:
            break

def export_data_menu():
    """Menu for exporting data."""
    choice = questionary.select(
        "Select export format:",
        choices=["CSV", "JSON", "Cancel"]
    ).ask()

    if choice == "CSV":
        export_to_csv()
    elif choice == "JSON":
        export_to_json()

def import_data_menu():
    """Menu for importing data."""
    choice = questionary.select(
        "Select import format:",
        choices=["CSV", "JSON", "Cancel"]
    ).ask()

    if choice == "CSV":
        import_from_csv()
    elif choice == "JSON":
        import_from_json()

def export_to_csv():
    """Exports data to CSV files."""
    _ensure_export_dir_exists()
    
    try:
        # Export transactions
        if os.path.exists(TRANSACTIONS_FILE):
            with open(TRANSACTIONS_FILE, 'r') as f_in, open(os.path.join(EXPORT_DIR, 'transactions.csv'), 'w', newline='') as f_out:
                writer = csv.writer(f_out)
                writer.writerow(['date', 'type', 'category', 'amount_paisa', 'description'])
                for line in f_in:
                    writer.writerow(line.strip().split(','))
            console.print("[green]Transactions exported to export/transactions.csv[/green]")
        else:
            console.print("[yellow]No transactions file found to export.[/yellow]")

        # Export budgets
        if os.path.exists(BUDGETS_FILE):
            with open(BUDGETS_FILE, 'r') as f_in, open(os.path.join(EXPORT_DIR, 'budgets.csv'), 'w', newline='') as f_out:
                writer = csv.writer(f_out)
                writer.writerow(['category', 'amount_paisa'])
                for line in f_in:
                    writer.writerow(line.strip().split(','))
            console.print("[green]Budgets exported to export/budgets.csv[/green]")
        else:
            console.print("[yellow]No budgets file found to export.[/yellow]")
            
    except Exception as e:
        console.print(f"[bold red]An error occurred during CSV export: {e}[/bold red]")


def export_to_json():
    """Exports data to a JSON file."""
    _ensure_export_dir_exists()
    
    data_to_export = {
        "transactions": [],
        "budgets": []
    }

    try:
        # Read transactions
        if os.path.exists(TRANSACTIONS_FILE):
            with open(TRANSACTIONS_FILE, 'r') as f:
                for line in f:
                    date, type, category, amount, description = line.strip().split(',')
                    data_to_export["transactions"].append({
                        "date": date,
                        "type": type,
                        "category": category,
                        "amount": int(amount),
                        "description": description
                    })

        # Read budgets
        if os.path.exists(BUDGETS_FILE):
            with open(BUDGETS_FILE, 'r') as f:
                for line in f:
                    category, amount = line.strip().split(',')
                    data_to_export["budgets"].append({
                        "category": category,
                        "amount": int(amount)
                    })

        with open(os.path.join(EXPORT_DIR, 'data.json'), 'w') as f:
            json.dump(data_to_export, f, indent=4)
        
        console.print("[green]All data exported to export/data.json[/green]")

    except Exception as e:
        console.print(f"[bold red]An error occurred during JSON export: {e}[/bold red]")


def import_from_csv():
    """Imports data from CSV files."""
    transactions_csv_path = os.path.join(EXPORT_DIR, 'transactions.csv')
    budgets_csv_path = os.path.join(EXPORT_DIR, 'budgets.csv')

    if not os.path.exists(transactions_csv_path) and not os.path.exists(budgets_csv_path):
        console.print("[bold red]No CSV files found in export directory to import.[/bold red]")
        return

    if not questionary.confirm("This will append data from CSV files to your database. Continue?").ask():
        return

    try:
        # Import transactions
        if os.path.exists(transactions_csv_path):
            with open(transactions_csv_path, 'r') as f_in, open(TRANSACTIONS_FILE, 'a') as f_out:
                reader = csv.reader(f_in)
                header = next(reader) # Skip header
                for row in reader:
                    # Basic validation
                    if len(row) == 5:
                        f_out.write(','.join(row) + '\n')
            console.print("[green]Transactions imported successfully.[/green]")

        # Import budgets
        if os.path.exists(budgets_csv_path):
            existing_budgets = {}
            if os.path.exists(BUDGETS_FILE):
                with open(BUDGETS_FILE, 'r') as f:
                    for line in f:
                        cat, amt = line.strip().split(',')
                        existing_budgets[cat] = amt
            
            with open(budgets_csv_path, 'r') as f_in:
                reader = csv.reader(f_in)
                header = next(reader) # Skip header
                for row in reader:
                    if len(row) == 2:
                        existing_budgets[row[0]] = row[1]

            with open(BUDGETS_FILE, 'w') as f_out:
                for cat, amt in existing_budgets.items():
                    f_out.write(f"{cat},{amt}\n")
            console.print("[green]Budgets imported and updated successfully.[/green]")

    except Exception as e:
        console.print(f"[bold red]An error occurred during CSV import: {e}[/bold red]")


def import_from_json():
    """Imports data from a JSON file."""
    json_path = os.path.join(EXPORT_DIR, 'data.json')

    if not os.path.exists(json_path):
        console.print("[bold red]No data.json file found in export directory to import.[/bold red]")
        return

    if not questionary.confirm("This will append data from the JSON file to your database. Continue?").ask():
        return

    try:
        with open(json_path, 'r') as f:
            data_to_import = json.load(f)

        # Import transactions
        if "transactions" in data_to_import:
            with open(TRANSACTIONS_FILE, 'a') as f:
                for t in data_to_import["transactions"]:
                    # Basic validation
                    if all(k in t for k in ['date', 'type', 'category', 'amount', 'description']):
                        f.write(f"{t['date']},{t['type']},{t['category']},{t['amount']},{t['description']}\n")
            console.print("[green]Transactions imported successfully.[/green]")

        # Import budgets
        if "budgets" in data_to_import:
            existing_budgets = {}
            if os.path.exists(BUDGETS_FILE):
                with open(BUDGETS_FILE, 'r') as f:
                    for line in f:
                        cat, amt = line.strip().split(',')
                        existing_budgets[cat] = amt
            
            for b in data_to_import["budgets"]:
                if all(k in b for k in ['category', 'amount']):
                    existing_budgets[b['category']] = b['amount']

            with open(BUDGETS_FILE, 'w') as f:
                for cat, amt in existing_budgets.items():
                    f.write(f"{cat},{amt}\n")
            console.print("[green]Budgets imported and updated successfully.[/green]")

    except Exception as e:
        console.print(f"[bold red]An error occurred during JSON import: {e}[/bold red]")

