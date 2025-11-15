import questionary
from rich.console import Console
from features.transactions import transactions
from features.budgets import budgets
from features.analytics import analytics
from features.smart_assistant import assistant
from features.data_management import data
import subprocess # Import subprocess

# Initialize Rich Console
console = Console()

def main():
    """Main function to run the Personal Finance Tracker CLI."""
    console.print("[bold cyan]Welcome to your Personal Finance Tracker![/bold cyan]")

    while True:
        choice = questionary.select(
            "What would you like to do?",
            choices=[
                "Add Expense",
                "Add Income",
                "List Transactions",
                "Show Balance",
                "Set Budget",
                "View Budgets",
                "Spending Analysis",
                "Income Analysis",
                "Savings Analysis",
                "Financial Health Score",
                "Generate Report",
                "Smart Assistant",
                "Data Management",
                "Launch Web Dashboard", # New option
                "Exit"
            ]
        ).ask()

        if choice == "Add Expense":
            transactions.add_expense()
        elif choice == "Add Income":
            transactions.add_income()
        elif choice == "List Transactions":
            transactions.list_transactions()
        elif choice == "Show Balance":
            transactions.show_balance()
        elif choice == "Set Budget":
            budgets.set_budget()
        elif choice == "View Budgets":
            budgets.view_budgets()
        elif choice == "Spending Analysis":
            analytics.spending_analysis()
        elif choice == "Income Analysis":
            analytics.income_analysis()
        elif choice == "Savings Analysis":
            analytics.savings_analysis()
        elif choice == "Financial Health Score":
            analytics.financial_health_score()
        elif choice == "Generate Report":
            analytics.generate_report()
        elif choice == "Smart Assistant":
            assistant.smart_assistant_menu()
        elif choice == "Data Management":
            data.data_management_menu()
        elif choice == "Launch Web Dashboard": # Handle new option
            console.print("[bold green]Launching Streamlit dashboard... (Check your browser)[/bold green]")
            try:
                # Use subprocess.Popen to run Streamlit in the background
                subprocess.Popen(["streamlit", "run", "streamlit_dashboard.py"])
            except FileNotFoundError:
                console.print("[bold red]Streamlit not found. Please install it: pip install streamlit[/bold red]")
            except Exception as e:
                console.print(f"[bold red]Error launching dashboard: {e}[/bold red]")
        elif choice == "Exit" or choice is None:
            console.print("[bold cyan]Goodbye![/bold cyan]")
            break

if __name__ == "__main__":
    main()
