import questionary
from rich.console import Console
from rich.table import Table
from datetime import datetime, timedelta

# Initialize Rich Console
console = Console()

from config import TRANSACTIONS_FILE

# Transaction categories
EXPENSE_CATEGORIES = ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Health", "Other"]
INCOME_CATEGORIES = ["Salary", "Freelance", "Business", "Investment", "Gift", "Other"]

def add_expense():
    """Adds an expense transaction."""
    try:
        amount_str = questionary.text(
            "Enter expense amount:",
            validate=lambda text: text.replace('.', '', 1).isdigit() or "Please enter a valid positive number."
        ).ask()
        amount_paisa = int(float(amount_str) * 100)

        category = questionary.select(
            "Select expense category:",
            choices=EXPENSE_CATEGORIES
        ).ask()

        description = questionary.text("Enter a brief description:").ask()

        date_str = questionary.text(
            f"Enter the date (YYYY-MM-DD), or press Enter for today:",
            default=datetime.now().strftime('%Y-%m-%d')
        ).ask()
        # Validate date format
        datetime.strptime(date_str, '%Y-%m-%d')

        with open(TRANSACTIONS_FILE, "a") as f:
            f.write(f"{date_str},expense,{category},{amount_paisa},{description}\n")
        
        console.print("[bold green]Expense added successfully![/bold green]")

    except (ValueError, TypeError):
        console.print("[bold red]Invalid input. Please try again.[/bold red]")
    except Exception as e:
        console.print(f"[bold red]An error occurred: {e}[/bold red]")

def add_income():
    """Adds an income transaction."""
    try:
        amount_str = questionary.text(
            "Enter income amount:",
            validate=lambda text: text.replace('.', '', 1).isdigit() or "Please enter a valid positive number."
        ).ask()
        amount_paisa = int(float(amount_str) * 100)

        category = questionary.select(
            "Select income source:",
            choices=INCOME_CATEGORIES
        ).ask()

        description = questionary.text("Enter a brief description:").ask()

        date_str = questionary.text(
            f"Enter the date (YYYY-MM-DD), or press Enter for today:",
            default=datetime.now().strftime('%Y-%m-%d')
        ).ask()
        # Validate date format
        datetime.strptime(date_str, '%Y-%m-%d')

        with open(TRANSACTIONS_FILE, "a") as f:
            f.write(f"{date_str},income,{category},{amount_paisa},{description}\n")
        
        console.print("[bold green]Income added successfully![/bold green]")

    except (ValueError, TypeError):
        console.print("[bold red]Invalid input. Please try again.[/bold red]")
    except Exception as e:
        console.print(f"[bold red]An error occurred: {e}[/bold red]")

def list_transactions():
    """Lists all transactions with filtering options."""
    try:
        with open(TRANSACTIONS_FILE, "r") as f:
            transactions = f.readlines()

        if not transactions:
            console.print("[bold yellow]No transactions found.[/bold yellow]")
            return

        # Sort transactions by date (newest first)
        transactions.sort(key=lambda t: datetime.strptime(t.split(',')[0], '%Y-%m-%d'), reverse=True)

        filter_choice = questionary.select(
            "Filter transactions:",
            choices=["All", "Last 7 days", "Expenses only", "Income only"]
        ).ask()

        table = Table(title="Transactions", show_header=True, header_style="bold magenta")
        table.add_column("Date", style="dim")
        table.add_column("Type")
        table.add_column("Category")
        table.add_column("Description", width=50)
        table.add_column("Amount", justify="right")

        today = datetime.now().date()
        seven_days_ago = today - timedelta(days=7)

        for trans in transactions:
            date_str, trans_type, category, amount_paisa, description = trans.strip().split(',', 4)
            trans_date = datetime.strptime(date_str, '%Y-%m-%d').date()

            if filter_choice == "Last 7 days" and trans_date < seven_days_ago:
                continue
            if filter_choice == "Expenses only" and trans_type != "expense":
                continue
            if filter_choice == "Income only" and trans_type != "income":
                continue

            amount_display = f"{int(amount_paisa) / 100:.2f}"
            color = "red" if trans_type == "expense" else "green"
            
            table.add_row(
                date_str,
                trans_type.capitalize(),
                category,
                description,
                f"[{color}]{amount_display}[/{color}]"
            )
        
        console.print(table)

    except FileNotFoundError:
        console.print("[bold yellow]No transactions found.[/bold yellow]")
    except Exception as e:
        console.print(f"[bold red]An error occurred: {e}[/bold red]")

def show_balance():
    """Shows the current balance for the current month."""
    try:
        with open(TRANSACTIONS_FILE, "r") as f:
            transactions = f.readlines()

        if not transactions:
            console.print("[bold yellow]No transactions to calculate balance from.[/bold yellow]")
            return

        total_income = 0
        total_expenses = 0
        current_month = datetime.now().month
        current_year = datetime.now().year

        for trans in transactions:
            date_str, trans_type, _, amount_paisa, _ = trans.strip().split(',', 4)
            trans_date = datetime.strptime(date_str, '%Y-%m-%d')

            if trans_date.month == current_month and trans_date.year == current_year:
                amount = int(amount_paisa)
                if trans_type == "income":
                    total_income += amount
                else:
                    total_expenses += amount

        balance = total_income - total_expenses

        balance_color = "green" if balance >= 0 else "red"
        
        from rich.panel import Panel
        from rich.text import Text

        balance_text = Text(f"₹{balance / 100:.2f}", style=f"bold {balance_color}")
        income_text = Text(f"Total Income: ₹{total_income / 100:.2f}", style="green")
        expense_text = Text(f"Total Expenses: ₹{total_expenses / 100:.2f}", style="red")

        panel_content = Text.assemble(
            income_text, "\n",
            expense_text, "\n",
            "--------------------\n",
            "Current Balance: ", balance_text
        )

        console.print(Panel(panel_content, title="[bold]Monthly Balance[/bold]", expand=False))

    except FileNotFoundError:
        console.print("[bold yellow]No transactions found.[/bold yellow]")
    except Exception as e:
        console.print(f"[bold red]An error occurred: {e}[/bold red]")
