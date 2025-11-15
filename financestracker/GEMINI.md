# Personal Finance Tracker CLI

## Project Overview
Professional CLI application for tracking expenses, income, budgets, and generating financial insights - similar to fintech applications.

## Core Features
- Transaction management (expenses & income)
- Category-based budgeting with alerts
- Financial analytics and health scoring
- Monthly reports and insights
- Data export (CSV/JSON)
- Simple streamlit dashboard

## Tech Stack
- **Language**: Python 3.11+
- **CLI** Framework: Questionary (interactive select lists)
- **UI Library**: Rich (tables, panels, progress bars)
- **Storage**: Plain text files (no database)
- **Package Manager**: UV

## Project Structure
```
finance-tracker/
├── main.py                    # Entry point with menu loop
├── database/
│   ├── transactions.txt       # All transactions
│   └── budgets.txt           # Budget allocations
└── features/
    ├── transactions/
    │   ├── GEMINI.md
    │   └── transactions.py
    ├── budgets/
    │   ├── GEMINI.md
    │   └── budgets.py
    └── analytics/
        ├── GEMINI.md
        └── analytics.py
    ...
```

## Critical Money Handling Rule
**ALWAYS store monetary values as integers (paisa/cents) to avoid floating-point errors.**

```python
# Correct approach:
amount_paisa = 1250      # Store Rs 12.50 as 1250 paisa
display = amount / 100   # Display as Rs 12.50

# Wrong approach:
amount = 12.50           # Never use float for money!
```

## Transaction Categories
**Expenses**: Food, Transport, Shopping, Bills, Entertainment, Health, Other
**Income**: Salary, Freelance, Business, Investment, Gift, Other

# CLI Interaction
This repository uses questionary for dropdown-style selections in the terminal. The UI visual pieces (tables, panels) use Rich.





# Day 7: Web Dashboard & Final Polish

## Today's Objective
Create a simple web interface to view your finance data and polish the CLI application.

---

## Part A: Simple Web Dashboard

### What You'll Build
A single-page web dashboard that displays:
- Current balance with income and expenses
- Budget progress bars (color-coded)
- Recent transactions in a table
- Clean, professional design

### Tech Stack to Use
- **Streamlit** - Python web framework
amount text white  background  black  dashboard ka

**What to Display:**

#### Balance Section
- Large centered balance amount
- Income and expenses side by side
- Use green for income, red for expenses

#### Budget Status Section
- List each budget category
- Show: Budget amount, Spent amount, Percentage
- Progress bars with colors:
  - Green: under 70% used
  - Yellow: 70-99% used
  - Red: 100%+ used (over budget)

#### Recent Transactions Table
- Show last 10 transactions
- Columns: Date, Type, Category, Description, Amount
- Color-code by type (income=green, expense=red)

### Styling Guidelines
- Use card-based design (white boxes with shadows)
- Maximum width: 1200px, centered
- Clean fonts (Arial or similar)
- Plenty of white space
- Mobile-friendly (responsive)

