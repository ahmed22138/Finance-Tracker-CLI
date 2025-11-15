import questionary
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.progress import Progress, BarColumn, TextColumn, track
from datetime import datetime
import os

console = Console()

from config import BUDGETS_FILE, TRANSACTIONS_FILE

EXPENSE_CATEGORIES = ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Health", "Other"]

def set_budget():
    """Allows the user to set a monthly budget for a category."""
    try:
        category = questionary.select(
            "Select category to set budget for:",
            choices=EXPENSE_CATEGORIES
        ).ask()

        amount_str = questionary.text(
            "Enter monthly budget amount:",
            validate=lambda text: text.replace('.', '', 1).isdigit() and float(text) > 0 or "Please enter a valid positive number."
        ).ask()
        amount_paisa = int(float(amount_str) * 100)

        budgets = {}
        if os.path.exists(BUDGETS_FILE):
            with open(BUDGETS_FILE, "r") as f:
                for line in f:
                    cat, amt = line.strip().split(',')
                    budgets[cat] = int(amt)
        
        budgets[category] = amount_paisa

        with open(BUDGETS_FILE, "w") as f:
            for cat, amt in budgets.items():
                f.write(f"{cat},{amt}\n")
        
        console.print(f"[bold green]Budget for {category} set to ₹{amount_paisa / 100:.2f} successfully![/bold green]")

    except (ValueError, TypeError):
        console.print("[bold red]Invalid input. Please try again.[/bold red]")
    except Exception as e:
        console.print(f"[bold red]An error occurred: {e}[/bold red]")

def view_budgets():
    """Displays all set budgets and tracks spending against them."""
    try:
        if not os.path.exists(BUDGETS_FILE) or os.stat(BUDGETS_FILE).st_size == 0:
            console.print("[bold yellow]No budgets set yet.[/bold yellow]")
            return

        budgets = {}
        with open(BUDGETS_FILE, "r") as f:
            for line in f:
                cat, amt = line.strip().split(',')
                budgets[cat] = int(amt)

        monthly_expenses = _get_monthly_expenses()

        table = Table(title="[bold]Monthly Budgets[/bold]", show_header=True, header_style="bold blue")
        table.add_column("Category", style="cyan", no_wrap=True)
        table.add_column("Budget", justify="right")
        table.add_column("Spent", justify="right")
        table.add_column("Remaining", justify="right")
        table.add_column("Utilization", justify="left")
        table.add_column("Status", justify="center")

        total_budget = 0
        total_spent = 0
        
        for category, budget_amount in budgets.items():
            spent = monthly_expenses.get(category, 0)
            remaining = budget_amount - spent
            utilization_percent = (spent / budget_amount * 100) if budget_amount > 0 else 0

            total_budget += budget_amount
            total_spent += spent

            status = ""
            status_color = ""
            if utilization_percent < 70:
                status = "OK"
                status_color = "green"
            elif utilization_percent <= 100:
                status = "Warning"
                status_color = "yellow"
            else:
                status = "Over"
                status_color = "red"
            
            progress_bar = ""
            with Progress(
                TextColumn("[progress.description]{task.description}"),
                BarColumn(bar_width=20),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                console=console,
                transient=True
            ) as progress:
                task = progress.add_task("", total=100)
                progress.update(task, completed=min(utilization_percent, 100))
                progress_bar = f"{progress.columns[1].render(task, console)}"

            table.add_row(
                category,
                f"₹{budget_amount / 100:.2f}",
                f"₹{spent / 100:.2f}",
                f"[{'green' if remaining >= 0 else 'red'}]₹{remaining / 100:.2f}[/]",
                f"{progress_bar} [{utilization_percent:.0f}%]",
                f"[{status_color}]{status}[/]"
            )
        
        console.print(table)

        overall_remaining = total_budget - total_spent
        overall_utilization = (total_spent / total_budget * 100) if total_budget > 0 else 0
        overall_balance_color = "green" if overall_remaining >= 0 else "red"

        panel_content = Text.assemble(
            Text(f"Total Monthly Budget: ₹{total_budget / 100:.2f}", style="bold blue"), "\n",
            Text(f"Total Spent: ₹{total_spent / 100:.2f}", style="bold red"), "\n",
            Text(f"Total Remaining: ", style="bold blue"), Text(f"₹{overall_remaining / 100:.2f}", style=f"bold {overall_balance_color}"), "\n",
            Text(f"Overall Utilization: {overall_utilization:.2f}%", style="bold magenta")
        )
        console.print(Panel(panel_content, title="[bold]Overall Budget Summary[/bold]", expand=False))

    except FileNotFoundError:
        console.print("[bold yellow]No budgets set yet.[/bold yellow]")
    except Exception as e:
        console.print(f"[bold red]An error occurred: {e}[/bold red]")

def _get_monthly_expenses():
    """Helper function to get current month's expenses by category."""
    expenses = {}
    current_month = datetime.now().month
    current_year = datetime.now().year

    if not os.path.exists(TRANSACTIONS_FILE):
        return expenses

    with open(TRANSACTIONS_FILE, "r") as f:
        for line in f:
            try:
                date_str, trans_type, category, amount_paisa, _ = line.strip().split(',', 4)
                trans_date = datetime.strptime(date_str, '%Y-%m-%d')

                if trans_type == "expense" and trans_date.month == current_month and trans_date.year == current_year:
                    expenses[category] = expenses.get(category, 0) + int(amount_paisa)
            except ValueError:
                console.print(f"[bold red]Skipping malformed transaction: {line.strip()}[/bold red]")
    return expenses
