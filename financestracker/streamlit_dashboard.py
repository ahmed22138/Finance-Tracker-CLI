import streamlit as st
import pandas as pd
import datetime
import os
from config import TRANSACTIONS_FILE, BUDGETS_FILE

# --- Helper Functions (to be adapted from existing CLI) ---
def load_transactions():
    """Loads transactions from transactions.txt."""
    if not os.path.exists(TRANSACTIONS_FILE):
        return []
    with open(TRANSACTIONS_FILE, "r") as f:
        lines = f.readlines()
    transactions = []
    for line in lines:
        try:
            parts = line.strip().split(",")
            if len(parts) == 6: # For expenses
                date_str, type_str, category, amount_paisa_str, description, _ = parts
            elif len(parts) == 5: # For income (no category field in original structure)
                date_str, type_str, amount_paisa_str, description, _ = parts
                category = "Income" # Assign a default category for income for display purposes
            else:
                continue # Skip malformed lines

            date = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
            amount_paisa = int(amount_paisa_str)
            transactions.append({
                "date": date,
                "type": type_str,
                "category": category,
                "amount": amount_paisa / 100, # Convert paisa to currency for display
                "description": description
            })
        except ValueError:
            continue # Skip malformed lines
    return transactions

def load_budgets():
    """Loads budgets from budgets.txt."""
    if not os.path.exists(BUDGETS_FILE):
        return {}
    with open(BUDGETS_FILE, "r") as f:
        lines = f.readlines()
    budgets = {}
    for line in lines:
        try:
            category, amount_paisa_str = line.strip().split(",")
            budgets[category] = int(amount_paisa_str) / 100 # Convert paisa to currency
        except ValueError:
            continue # Skip malformed lines
    return budgets

def get_monthly_summary(transactions):
    """Calculates current month's income, expenses, and balance."""
    current_month = datetime.date.today().month
    current_year = datetime.date.today().year

    monthly_income = 0
    monthly_expenses = 0

    for t in transactions:
        if t["date"].month == current_month and t["date"].year == current_year:
            if t["type"] == "income":
                monthly_income += t["amount"]
            elif t["type"] == "expense":
                monthly_expenses += t["amount"]
    
    balance = monthly_income - monthly_expenses
    return monthly_income, monthly_expenses, balance

def get_spent_by_category(transactions):
    """Calculates spent amount per category for the current month."""
    current_month = datetime.date.today().month
    current_year = datetime.date.today().year
    
    spent_by_category = {}
    for t in transactions:
        if t["date"].month == current_month and t["date"].year == current_year and t["type"] == "expense":
            spent_by_category[t["category"]] = spent_by_category.get(t["category"], 0) + t["amount"]
    return spent_by_category

# --- Streamlit App ---
def main():
    st.set_page_config(layout="centered", page_title="Personal Finance Dashboard")

    st.markdown(
        """
        <style>
        .main .block-container {
            max-width: 1200px;
            padding-top: 2rem;
            padding-right: 2rem;
            padding-left: 2rem;
            padding-bottom: 2rem;
        }
        .stMetric {
            background-color: #f0f2f6;
            border-radius: 0.5rem;
            padding: 1rem;
            box-shadow: 0 4px 8px 0 rgba(0,0,0,0.2);
            transition: 0.3s;
        }
        .stMetric:hover {
            box-shadow: 0 8px 16px 0 rgba(0,0,0,0.2);
        }
        .stMetric > div > div:first-child {
            font-size: 1.2rem;
            color: #4a4a4a;
        }
        .stMetric > div > div:nth-child(2) {
            font-size: 2.5rem;
            font-weight: bold;
        }
        .stMetric > div > div:nth-child(3) {
            font-size: 1rem;
        }
        h1, h2, h3, h4, h5, h6 {
            color: #2e2e2e;
            font-family: Arial, sans-serif;
        }
        p, div, span, li {
            font-family: Arial, sans-serif;
        }
        .stProgress > div > div > div > div {
            background-color: #4CAF50; /* Green */
        }
        .stProgress.yellow > div > div > div > div {
            background-color: #FFC107; /* Yellow */
        }
        .stProgress.red > div > div > div > div {
            background-color: #F44336; /* Red */
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    st.title("💰 Personal Finance Dashboard")

    transactions = load_transactions()
    budgets = load_budgets()

    # --- Balance Section ---
    st.header("Current Month's Overview")
    monthly_income, monthly_expenses, balance = get_monthly_summary(transactions)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Total Income", value=f"₹{monthly_income:,.2f}", delta_color="off")
    with col2:
        st.metric(label="Total Expenses", value=f"₹{monthly_expenses:,.2f}", delta_color="off")
    with col3:
        st.metric(label="Current Balance", value=f"₹{balance:,.2f}", delta=f"{'↑' if balance >= 0 else '↓'} {abs(balance):,.2f}", delta_color="normal")

    st.markdown("---")

    # --- Budget Status Section ---
    st.header("Budget Status")
    spent_by_category = get_spent_by_category(transactions)

    if budgets:
        for category, budget_amount in budgets.items():
            spent = spent_by_category.get(category, 0)
            remaining = budget_amount - spent
            percentage_used = (spent / budget_amount) * 100 if budget_amount > 0 else 0

            if percentage_used < 70:
                progress_color_hex = "#4CAF50"  # Green
            elif percentage_used < 100:
                progress_color_hex = "#FFC107"  # Yellow
            else:
                progress_color_hex = "#F44336"  # Red
            
            st.subheader(f"{category} Budget")
            st.write(f"Budget: ₹{budget_amount:,.2f} | Spent: ₹{spent:,.2f} | Remaining: ₹{remaining:,.2f}")
            st.markdown(
                f"""
                <style>
                    .stProgress > div > div > div > div {{
                        background-color: {progress_color_hex};
                    }}
                </style>
                """,
                unsafe_allow_html=True,
            )
            st.progress(min(percentage_used / 100, 1.0), text=f"{percentage_used:.2f}% Used")
    else:
        st.info("No budgets set yet. Go to the CLI to set your budgets!")

    st.markdown("---")

    # --- Recent Transactions Table ---
    st.header("Recent Transactions")
    if transactions:
        df = pd.DataFrame(transactions)
        df["date"] = df["date"].dt.strftime("%Y-%m-%d") # Format date for display
        df_recent = df.sort_values(by="date", ascending=False).head(10)
        
        # Apply color coding to amount based on type
        def color_amount(row):
            if row["type"] == "income":
                return f'<span style="color:green;">+ ₹{row["amount"]:,.2f}</span>'
            else:
                return f'<span style="color:red;">- ₹{row["amount"]:,.2f}</span>'

        df_recent["Amount"] = df_recent.apply(color_amount, axis=1)
        df_recent = df_recent[["date", "type", "category", "description", "Amount"]]
        df_recent.columns = ["Date", "Type", "Category", "Description", "Amount"]
        
        st.write(df_recent.to_html(escape=False, index=False), unsafe_allow_html=True)
    else:
        st.info("No transactions recorded yet.")

if __name__ == "__main__":
    main()