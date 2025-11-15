import questionary
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from datetime import datetime, timedelta
import os

console = Console()

from config import TRANSACTIONS_FILE, BUDGETS_FILE

def _get_all_transactions():
    """Helper function to read all transactions from the file."""
    transactions_data = []
    if not os.path.exists(TRANSACTIONS_FILE):
        return transactions_data

    with open(TRANSACTIONS_FILE, "r") as f:
        for line in f:
            try:
                date_str, trans_type, category, amount_paisa, description = line.strip().split(',', 4)
                transactions_data.append({
                    "date": datetime.strptime(date_str, '%Y-%m-%d'),
                    "type": trans_type,
                    "category": category,
                    "amount": int(amount_paisa),
                    "description": description
                })
            except ValueError:
                console.print(f"[bold red]Skipping malformed transaction: {line.strip()}[/bold red]")
    return transactions_data

def _get_budgets():
    """Helper function to read all budgets from the file."""
    budgets_data = {}
    if not os.path.exists(BUDGETS_FILE):
        return budgets_data

    with open(BUDGETS_FILE, "r") as f:
        for line in f:
            try:
                cat, amt = line.strip().split(',')
                budgets_data[cat] = int(amt)
            except ValueError:
                console.print(f"[bold red]Skipping malformed budget: {line.strip()}[/bold red]")
    return budgets_data

def spending_analysis():
    """Analyzes spending patterns."""
    console.print(Panel("[bold blue]Spending Analysis[/bold blue]", expand=False))
    transactions = _get_all_transactions()
    
    current_month_expenses = [
        t for t in transactions 
        if t["type"] == "expense" and t["date"].month == datetime.now().month and t["date"].year == datetime.now().year
    ]
    
    last_month = datetime.now().replace(day=1) - timedelta(days=1)
    last_month_expenses = [
        t for t in transactions 
        if t["type"] == "expense" and t["date"].month == last_month.month and t["date"].year == last_month.year
    ]

    if not current_month_expenses:
        console.print("[bold yellow]No expenses recorded for the current month.[/bold yellow]")
        return

    # Category breakdown
    category_spending = {}
    for expense in current_month_expenses:
        category_spending[expense["category"]] = category_spending.get(expense["category"], 0) + expense["amount"]
    
    total_current_month_expense = sum(category_spending.values())

    if total_current_month_expense == 0:
        console.print("[bold yellow]No expenses recorded for the current month.[/bold yellow]")
        return

    console.print("\n[bold]Spending by Category (Current Month):[/bold]")
    category_table = Table(show_header=False, box=None)
    category_table.add_column("Category", style="cyan")
    category_table.add_column("Percentage", justify="right")
    category_table.add_column("Bar")

    sorted_categories = sorted(category_spending.items(), key=lambda item: item[1], reverse=True)
    for category, amount in sorted_categories:
        percentage = (amount / total_current_month_expense) * 100
        bar = "█" * int(percentage / 5) # Simple ASCII bar
        category_table.add_row(category, f"{percentage:.1f}%", f"[blue]{bar}[/blue]")
    console.print(category_table)

    # Top 3 spending categories
    console.print("\n[bold]Top 3 Spending Categories:[/bold]")
    for i, (category, amount) in enumerate(sorted_categories[:3]):
        console.print(f"{i+1}. {category}: ₹{amount / 100:.2f}")

    # Average daily expense
    days_in_month = (datetime.now().replace(month=datetime.now().month % 12 + 1, day=1) - timedelta(days=1)).day
    avg_daily_expense = total_current_month_expense / datetime.now().day
    console.print(f"\n[bold]Average Daily Expense (Current Month):[/bold] ₹{avg_daily_expense / 100:.2f}")

    # Comparison with last month
    total_last_month_expense = sum(e["amount"] for e in last_month_expenses)
    if total_last_month_expense > 0:
        change = ((total_current_month_expense - total_last_month_expense) / total_last_month_expense) * 100
        change_color = "green" if change < 0 else "red"
        console.print(f"\n[bold]Last Month's Total Expense:[/bold] ₹{total_last_month_expense / 100:.2f}")
        console.print(f"[bold]Change from last month:[/bold] [{change_color}]{change:.2f}%[/]")
    else:
        console.print("\n[bold yellow]No expenses recorded for last month for comparison.[/bold yellow]")


def income_analysis():
    """Analyzes income patterns."""
    console.print(Panel("[bold green]Income Analysis[/bold green]", expand=False))
    transactions = _get_all_transactions()

    current_month_income = [
        t for t in transactions
        if t["type"] == "income" and t["date"].month == datetime.now().month and t["date"].year == datetime.now().year
    ]

    last_month = datetime.now().replace(day=1) - timedelta(days=1)
    last_month_income = [
        t for t in transactions
        if t["type"] == "income" and t["date"].month == last_month.month and t["date"].year == last_month.year
    ]

    if not current_month_income:
        console.print("[bold yellow]No income recorded for the current month.[/bold yellow]")
        return

    # Income by source
    income_by_source = {}
    for income in current_month_income:
        income_by_source[income["category"]] = income_by_source.get(income["category"], 0) + income["amount"]

    total_current_month_income = sum(income_by_source.values())

    console.print("\n[bold]Income by Source (Current Month):[/bold]")
    income_table = Table(show_header=False, box=None)
    income_table.add_column("Source", style="green")
    income_table.add_column("Amount", justify="right")

    for source, amount in income_by_source.items():
        income_table.add_row(source, f"₹{amount / 100:.2f}")
    console.print(income_table)

    console.print(f"\n[bold]Total Income (Current Month):[/bold] ₹{total_current_month_income / 100:.2f}")

    # Comparison with last month
    total_last_month_income = sum(i["amount"] for i in last_month_income)
    if total_last_month_income > 0:
        change = ((total_current_month_income - total_last_month_income) / total_last_month_income) * 100
        change_color = "green" if change >= 0 else "red"
        console.print(f"\n[bold]Last Month's Total Income:[/bold] ₹{total_last_month_income / 100:.2f}")
        console.print(f"[bold]Change from last month:[/bold] [{change_color}]{change:.2f}%[/]")
    else:
        console.print("\n[bold yellow]No income recorded for last month for comparison.[/bold yellow]")

def savings_analysis():
    """Analyzes savings."""
    console.print(Panel("[bold magenta]Savings Analysis[/bold magenta]", expand=False))
    transactions = _get_all_transactions()

    current_month = datetime.now().month
    current_year = datetime.now().year

    # Calculate savings for current and last 2 months
    savings_data = []
    for i in range(3): # Current month and last 2 months
        month = current_month - i
        year = current_year
        if month <= 0:
            month += 12
            year -= 1
        
        monthly_income = sum(t["amount"] for t in transactions if t["type"] == "income" and t["date"].month == month and t["date"].year == year)
        monthly_expenses = sum(t["amount"] for t in transactions if t["type"] == "expense" and t["date"].month == month and t["date"].year == year)
        
        monthly_savings = monthly_income - monthly_expenses
        savings_rate = (monthly_savings / monthly_income * 100) if monthly_income > 0 else 0
        
        savings_data.append({
            "month": datetime(year, month, 1).strftime('%b %Y'),
            "income": monthly_income,
            "expenses": monthly_expenses,
            "savings": monthly_savings,
            "savings_rate": savings_rate
        })
    
    savings_data.reverse() # Show oldest to newest

    if not savings_data:
        console.print("[bold yellow]No transactions to analyze savings.[/bold yellow]")
        return

    table = Table(title="[bold]Monthly Savings Trend[/bold]", show_header=True, header_style="bold magenta")
    table.add_column("Month", style="dim")
    table.add_column("Income", justify="right")
    table.add_column("Expenses", justify="right")
    table.add_column("Savings", justify="right")
    table.add_column("Savings Rate", justify="right")

    for data in savings_data:
        savings_color = "green" if data["savings"] >= 0 else "red"
        table.add_row(
            data["month"],
            f"₹{data['income'] / 100:.2f}",
            f"₹{data['expenses'] / 100:.2f}",
            f"[{savings_color}]₹{data['savings'] / 100:.2f}[/]",
            f"{data['savings_rate']:.2f}%"
        )
    console.print(table)


def financial_health_score():
    """Calculates and displays a financial health score."""
    console.print(Panel("[bold yellow]Financial Health Score[/bold yellow]", expand=False))
    transactions = _get_all_transactions()
    budgets = _get_budgets()

    current_month = datetime.now().month
    current_year = datetime.now().year

    # --- Calculate components ---
    # 1. Savings Rate (30 points)
    monthly_income = sum(t["amount"] for t in transactions if t["type"] == "income" and t["date"].month == current_month and t["date"].year == current_year)
    monthly_expenses = sum(t["amount"] for t in transactions if t["type"] == "expense" and t["date"].month == current_month and t["date"].year == current_year)
    monthly_savings = monthly_income - monthly_expenses
    
    savings_rate = (monthly_savings / monthly_income * 100) if monthly_income > 0 else 0
    savings_score = 0
    if savings_rate >= 20: savings_score = 30
    elif savings_rate >= 10: savings_score = 20
    elif savings_rate >= 0: savings_score = 10
    else: savings_score = 0

    # 2. Budget Adherence (25 points)
    budget_adherence_score = 25
    if budgets:
        monthly_expenses_by_category = {}
        for t in transactions:
            if t["type"] == "expense" and t["date"].month == current_month and t["date"].year == current_year:
                monthly_expenses_by_category[t["category"]] = monthly_expenses_by_category.get(t["category"], 0) + t["amount"]
        
        over_budget_categories = 0
        for category, budget_amount in budgets.items():
            spent = monthly_expenses_by_category.get(category, 0)
            if spent > budget_amount:
                over_budget_categories += 1
        
        if over_budget_categories > 0:
            budget_adherence_score = max(0, 25 - (over_budget_categories * 5)) # Deduct 5 points per over-budget category

    # 3. Income vs Expenses (25 points)
    income_vs_expense_score = 0
    if monthly_income > monthly_expenses:
        income_vs_expense_score = 25
    elif monthly_income == monthly_expenses:
        income_vs_expense_score = 15
    else:
        income_vs_expense_score = 5

    # 4. Debt Management (20 points) - Placeholder as debt management is not implemented
    debt_management_score = 10 # Assume average for now, or 0 if no info

    total_score = savings_score + budget_adherence_score + income_vs_expense_score + debt_management_score

    console.print(f"\n[bold]Your Financial Health Score: [green]{total_score}/100[/green][/bold]")

    score_table = Table(show_header=False, box=None)
    score_table.add_column("Factor", style="dim")
    score_table.add_column("Score", justify="right")
    score_table.add_row("Savings Rate", str(savings_score))
    score_table.add_row("Budget Adherence", str(budget_adherence_score))
    score_table.add_row("Income vs Expenses", str(income_vs_expense_score))
    score_table.add_row("Debt Management (Placeholder)", str(debt_management_score))
    console.print(score_table)

    console.print("\n[bold]Recommendations:[/bold]")
    if savings_score < 30:
        console.print("- Aim to increase your savings rate to at least 20% of your income.")
    if budget_adherence_score < 25:
        console.print("- Review your spending in categories where you consistently exceed your budget.")
    if income_vs_expense_score < 25:
        console.print("- Focus on increasing income or reducing overall expenses to ensure income exceeds expenses.")
    if debt_management_score < 20:
        console.print("- Consider implementing debt tracking to improve this score (feature not yet available).")


def generate_report():
    """Generates a comprehensive financial report."""
    console.print(Panel("[bold cyan]Comprehensive Monthly Financial Report[/bold cyan]", expand=False))
    transactions = _get_all_transactions()
    budgets = _get_budgets()

    current_month = datetime.now().month
    current_year = datetime.now().year
    month_name = datetime.now().strftime('%B %Y')

    console.print(f"\n[bold underline]Report for {month_name}[/bold underline]\n")

    # --- Month Overview ---
    console.print(Panel("[bold]1. Month Overview[/bold]", expand=False))
    monthly_income = sum(t["amount"] for t in transactions if t["type"] == "income" and t["date"].month == current_month and t["date"].year == current_year)
    monthly_expenses = sum(t["amount"] for t in transactions if t["type"] == "expense" and t["date"].month == current_month and t["date"].year == current_year)
    
    console.print(f"Total Income: [green]₹{monthly_income / 100:.2f}[/green]")
    console.print(f"Total Expenses: [red]₹{monthly_expenses / 100:.2f}[/red]")
    console.print(f"Net Savings/Loss: [{'green' if (monthly_income - monthly_expenses) >= 0 else 'red'}]₹{(monthly_income - monthly_expenses) / 100:.2f}[/]")

    # --- Income Summary ---
    console.print(Panel("[bold]2. Income Summary[/bold]", expand=False))
    income_by_source = {}
    for income in transactions:
        if income["type"] == "income" and income["date"].month == current_month and income["date"].year == current_year:
            income_by_source[income["category"]] = income_by_source.get(income["category"], 0) + income["amount"]
    
    income_table = Table(show_header=False, box=None)
    income_table.add_column("Source")
    income_table.add_column("Amount", justify="right")
    for source, amount in income_by_source.items():
        income_table.add_row(source, f"₹{amount / 100:.2f}")
    console.print(income_table)

    # --- Expense Summary ---
    console.print(Panel("[bold]3. Expense Summary[/bold]", expand=False))
    category_spending = {}
    for expense in transactions:
        if expense["type"] == "expense" and expense["date"].month == current_month and expense["date"].year == current_year:
            category_spending[expense["category"]] = category_spending.get(expense["category"], 0) + expense["amount"]
    
    expense_table = Table(show_header=False, box=None)
    expense_table.add_column("Category")
    expense_table.add_column("Amount", justify="right")
    sorted_categories = sorted(category_spending.items(), key=lambda item: item[1], reverse=True)
    for category, amount in sorted_categories:
        expense_table.add_row(category, f"₹{amount / 100:.2f}")
    console.print(expense_table)

    # --- Budget Performance ---
    console.print(Panel("[bold]4. Budget Performance[/bold]", expand=False))
    if budgets:
        monthly_expenses_by_category = {}
        for t in transactions:
            if t["type"] == "expense" and t["date"].month == current_month and t["date"].year == current_year:
                monthly_expenses_by_category[t["category"]] = monthly_expenses_by_category.get(t["category"], 0) + t["amount"]
        
        budget_table = Table(show_header=True, header_style="bold blue")
        budget_table.add_column("Category")
        budget_table.add_column("Budget", justify="right")
        budget_table.add_column("Spent", justify="right")
        budget_table.add_column("Remaining", justify="right")
        budget_table.add_column("Status", justify="center")

        for category, budget_amount in budgets.items():
            spent = monthly_expenses_by_category.get(category, 0)
            remaining = budget_amount - spent
            status_color = "green" if remaining >= 0 else "red"
            status = "OK" if remaining >= 0 else "OVER"
            budget_table.add_row(
                category,
                f"₹{budget_amount / 100:.2f}",
                f"₹{spent / 100:.2f}",
                f"[{status_color}]₹{remaining / 100:.2f}[/]",
                f"[{status_color}]{status}[/]"
            )
        console.print(budget_table)
    else:
        console.print("[bold yellow]No budgets set.[/bold yellow]")

    # --- Savings Achieved ---
    console.print(Panel("[bold]5. Savings Achieved[/bold]", expand=False))
    monthly_savings = monthly_income - monthly_expenses
    savings_rate = (monthly_savings / monthly_income * 100) if monthly_income > 0 else 0
    console.print(f"Monthly Savings: [{'green' if monthly_savings >= 0 else 'red'}]₹{monthly_savings / 100:.2f}[/]")
    console.print(f"Savings Rate: {savings_rate:.2f}%")

    # --- Top Transactions (e.g., top 5 expenses) ---
    console.print(Panel("[bold]6. Top 5 Expenses[/bold]", expand=False))
    current_month_expenses = [
        t for t in transactions 
        if t["type"] == "expense" and t["date"].month == current_month and t["date"].year == current_year
    ]
    current_month_expenses.sort(key=lambda x: x["amount"], reverse=True)
    
    top_expenses_table = Table(show_header=True, header_style="bold magenta")
    top_expenses_table.add_column("Date")
    top_expenses_table.add_column("Category")
    top_expenses_table.add_column("Description")
    top_expenses_table.add_column("Amount", justify="right")

    for expense in current_month_expenses[:5]:
        top_expenses_table.add_row(
            expense["date"].strftime('%Y-%m-%d'),
            expense["category"],
            expense["description"],
            f"₹{expense['amount'] / 100:.2f}"
        )
    if current_month_expenses:
        console.print(top_expenses_table)
    else:
        console.print("[bold yellow]No expenses to show.[/bold yellow]")

    # --- Trends (simple comparison with last month) ---
    console.print(Panel("[bold]7. Trends (vs. Last Month)[/bold]", expand=False))
    last_month_date = datetime.now().replace(day=1) - timedelta(days=1)
    last_month_income = sum(t["amount"] for t in transactions if t["type"] == "income" and t["date"].month == last_month_date.month and t["date"].year == last_month_date.year)
    last_month_expenses = sum(t["amount"] for t in transactions if t["type"] == "expense" and t["date"].month == last_month_date.month and t["date"].year == last_month_date.year)

    income_change = monthly_income - last_month_income
    expense_change = monthly_expenses - last_month_expenses

    income_change_color = "green" if income_change >= 0 else "red"
    expense_change_color = "red" if expense_change >= 0 else "green"

    console.print(f"Income Change: [{income_change_color}]₹{income_change / 100:.2f}[/]")
    console.print(f"Expense Change: [{expense_change_color}]₹{expense_change / 100:.2f}[/]")

    # --- Next Month Projections (simple: assume same spending/income) ---
    console.print(Panel("[bold]8. Next Month Projections[/bold]", expand=False))
    projected_balance = monthly_income - monthly_expenses
    console.print(f"Projected Balance (assuming similar activity): [{'green' if projected_balance >= 0 else 'red'}]₹{projected_balance / 100:.2f}[/]")

