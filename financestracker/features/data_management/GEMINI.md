# Day 6: Data Management

## Today's Goal
Implement features to export and import user data, ensuring data portability and backup capabilities.

## Learning Focus
- Working with CSV and JSON formats in Python.
- File I/O operations for different data structures.
- Data validation and error handling during import.

## Fintech Concepts
- **Data Portability**: The ability for users to move their data from one service to another.
- **Data Backup & Recovery**: Ensuring user data is not lost and can be restored.

## Features to Build

### 1. Export Data
- **Export to CSV**:
  - Export all transactions to a `transactions.csv` file.
  - Export all budgets to a `budgets.csv` file.
- **Export to JSON**:
  - Export all transactions and budgets into a single `data.json` file.

### 2. Import Data
- **Import from CSV**:
  - Import transactions from a `transactions.csv` file.
  - Import budgets from a `budgets.csv` file.
  - The import should handle existing data (e.g., append or overwrite). For this feature, we will append.
- **Import from JSON**:
  - Import all data from a `data.json` file.
  - The import should handle existing data (append).

### 3. Data Management Menu
- A submenu in the main CLI to access these features.

## Success Criteria

✅ Can export all transactions to a CSV file.
✅ Can export all budgets to a CSV file.
✅ Can export all data to a JSON file.
✅ Can import data from CSV files, appending to existing data.
✅ Can import data from a JSON file, appending to existing data.
✅ Data validation is performed during import to prevent malformed data.
✅ Integrates smoothly into the main menu.