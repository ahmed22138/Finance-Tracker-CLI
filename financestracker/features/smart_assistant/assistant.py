import questionary
from rich.console import Console
from rich.panel import Panel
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

def smart_assistant_menu():
    """Main menu for the smart assistant."""
    console.print(Panel("[bold magenta]Smart Financial Assistant[/bold magenta]", expand=False))
    
    while True:
        choice = questionary.select(
            "How can I help you?",
            choices=[
                "Get Smart Insights",
                "Ask a Question",
                "Get Recommendations",
                "Back to Main Menu"
            ]
        ).ask()

        if choice == "Get Smart Insights":
            get_smart_insights()
        elif choice == "Ask a Question":
            ask_a_question()
        elif choice == "Get Recommendations":
            get_recommendations()
        elif choice == "Back to Main Menu" or choice is None:
            break

def get_smart_insights():
    """Provides smart insights based on financial data."""
    console.print(Panel("[bold]Smart Insights[/bold]", expand=False))
    transactions = _get_all_transactions()
    
    if not transactions:
        console.print("[yellow]Not enough data for insights yet.[/yellow]")
        return

    insights = []

    # Insight 1: Spending increases
    current_month = datetime.now().month
    current_year = datetime.now().year
    last_month_date = datetime.now().replace(day=1) - timedelta(days=1)
    last_month = last_month_date.month
    last_year = last_month_date.year

    current_month_expenses = {t['category']: 0 for t in transactions if t['type'] == 'expense' and t['date'].month == current_month and t['date'].year == current_year}
    for t in transactions:
        if t['type'] == 'expense' and t['date'].month == current_month and t['date'].year == current_year:
            current_month_expenses[t['category']] += t['amount']

    last_month_expenses = {t['category']: 0 for t in transactions if t['type'] == 'expense' and t['date'].month == last_month and t['date'].year == last_year}
    for t in transactions:
        if t['type'] == 'expense' and t['date'].month == last_month and t['date'].year == last_year:
            last_month_expenses[t['category']] += t['amount']
            
    for category, current_amount in current_month_expenses.items():
        last_amount = last_month_expenses.get(category, 0)
        if last_amount > 0 and current_amount > last_amount * 1.5: # 50% increase
            insights.append(f"📈 Your spending on '{category}' has significantly increased this month.")

    # Insight 2: Unusual spending
    for category in set(t['category'] for t in transactions if t['type'] == 'expense'):
        category_expenses = [t['amount'] for t in transactions if t['type'] == 'expense' and t['category'] == category]
        if len(category_expenses) > 5: # Need enough data
            avg_expense = sum(category_expenses) / len(category_expenses)
            recent_expenses = [t['amount'] for t in transactions if t['type'] == 'expense' and t['category'] == category and t['date'] > datetime.now() - timedelta(days=30)]
            for expense in recent_expenses:
                if expense > avg_expense * 3: # 3x the average
                    insights.append(f"❗ You have an unusually high expense of ₹{expense/100:.2f} in '{category}'.")
                    break # One insight per category is enough

    # Insight 3: Savings rate
    monthly_income = sum(t["amount"] for t in transactions if t["type"] == "income" and t["date"].month == current_month and t["date"].year == current_year)
    monthly_expenses = sum(current_month_expenses.values())
    if monthly_income > 0:
        savings_rate = ((monthly_income - monthly_expenses) / monthly_income) * 100
        if savings_rate >= 20:
            insights.append(f"🎉 Great job! You've saved {savings_rate:.0f}% of your income this month.")

    # Insight 4: Bill reminders (simple version)
    bill_expenses = [t for t in transactions if t['category'] == 'Bills' and t['date'] > datetime.now() - timedelta(days=60)]
    if len(bill_expenses) > 1:
        insights.append("🗓️ Reminder: You have recurring expenses in the 'Bills' category.")

    if insights:
        for insight in insights:
            console.print(f"- {insight}")
    else:
        console.print("[green]Looking good! No specific insights to show right now.[/green]")


def ask_a_question():
    """Answers user questions about their finances."""
    question = questionary.select(
        "What would you like to know?",
        choices=[
            "How much did I spend on a category this month?",
            "What's my biggest expense category this month?",
            "Am I over budget on anything?",
            "What is my savings rate this month?",
            "Nevermind"
        ]
    ).ask()

    transactions = _get_all_transactions()
    budgets = _get_budgets()
    current_month = datetime.now().month
    current_year = datetime.now().year

    if question == "How much did I spend on a category this month?":
        category = questionary.select("Which category?", choices=list(set(t['category'] for t in transactions if t['type'] == 'expense'))).ask()
        if category:
            total = sum(t['amount'] for t in transactions if t['type'] == 'expense' and t['category'] == category and t['date'].month == current_month and t['date'].year == current_year)
            console.print(f"You spent ₹{total/100:.2f} on '{category}' this month.")

    elif question == "What's my biggest expense category this month?":
        category_spending = {}
        for t in transactions:
            if t['type'] == 'expense' and t['date'].month == current_month and t['date'].year == current_year:
                category_spending[t['category']] = category_spending.get(t['category'], 0) + t['amount']
        if category_spending:
            biggest_category = max(category_spending, key=category_spending.get)
            console.print(f"Your biggest expense category this month is '{biggest_category}'.")
        else:
            console.print("No expenses recorded this month.")

    elif question == "Am I over budget on anything?":
        if not budgets:
            console.print("You haven't set any budgets yet.")
            return
        
        monthly_expenses_by_category = {}
        for t in transactions:
            if t['type'] == 'expense' and t['date'].month == current_month and t['date'].year == current_year:
                monthly_expenses_by_category[t['category']] = monthly_expenses_by_category.get(t['category'], 0) + t['amount']
        
        over_budget = False
        for category, budget_amount in budgets.items():
            spent = monthly_expenses_by_category.get(category, 0)
            if spent > budget_amount:
                console.print(f"You are over budget on '{category}' by ₹{(spent - budget_amount)/100:.2f}.")
                over_budget = True
        if not over_budget:
            console.print("You are within budget for all categories!")

    elif question == "What is my savings rate this month?":
        monthly_income = sum(t["amount"] for t in transactions if t["type"] == "income" and t["date"].month == current_month and t["date"].year == current_year)
        monthly_expenses = sum(t["amount"] for t in transactions if t["type"] == "expense" and t["date"].month == current_month and t["date"].year == current_year)
        if monthly_income > 0:
            savings_rate = ((monthly_income - monthly_expenses) / monthly_income) * 100
            console.print(f"Your savings rate this month is {savings_rate:.2f}%.")
        else:
            console.print("No income recorded this month to calculate savings rate.")


def get_recommendations():
    """Provides actionable recommendations."""
    console.print(Panel("[bold]Recommendations[/bold]", expand=False))
    transactions = _get_all_transactions()
    budgets = _get_budgets()
    
    recommendations = []

    # Recommendation 1: Budgeting
    if budgets:
        current_month = datetime.now().month
        current_year = datetime.now().year
        monthly_expenses_by_category = {}
        for t in transactions:
            if t['type'] == 'expense' and t['date'].month == current_month and t['date'].year == current_year:
                monthly_expenses_by_category[t['category']] = monthly_expenses_by_category.get(t['category'], 0) + t['amount']
        
        for category, budget_amount in budgets.items():
            spent = monthly_expenses_by_category.get(category, 0)
            if spent > budget_amount:
                recommendations.append(f"💡 You are over budget on '{category}'. Consider reviewing your spending here.")

    # Recommendation 2: Savings
    non_essential_spending = 0
    non_essential_categories = ["Shopping", "Entertainment"]
    for t in transactions:
        if t['type'] == 'expense' and t['category'] in non_essential_categories:
            non_essential_spending += t['amount']
    
    if non_essential_spending > 0:
        potential_savings = non_essential_spending * 0.1 # Suggest cutting back 10%
        if potential_savings > 0:
            recommendations.append(f"💰 You could potentially save ₹{potential_savings/100:.2f} by cutting back on non-essential spending.")

    # Recommendation 3: Categorization
    other_expenses_count = sum(1 for t in transactions if t['type'] == 'expense' and t['category'] == 'Other')
    if other_expenses_count > 5: # If there are a significant number of 'Other' expenses
        recommendations.append("📊 You have several expenses categorized as 'Other'. For better insights, try to categorize them more specifically.")

    if recommendations:
        for rec in recommendations:
            console.print(f"- {rec}")
    else:
        console.print("[green]You're doing great! No specific recommendations at this time.[/green]")

