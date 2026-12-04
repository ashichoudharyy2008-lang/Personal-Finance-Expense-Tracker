# Personal Finance & Expense Tracker (Python Capstone Project)

A beginner-friendly 1st-year Python Capstone Project built by a 4-member team.
All 4 modules share one common transaction format:

`date, type, category, amount, description`

## Folder Structure

- `main.py` — **Member 1 (Easy):** Main menu, user input, add/view/search transactions, total income/expense/balance.
- `oop_budget.py` — **Member 2 (Medium):** OOP classes (`Transaction`, `Income`, `Expense`), constructors, encapsulation, inheritance, polymorphism, `BudgetManager`, and custom exceptions (`InvalidAmountError`, `BudgetExceededError`).
- `file_handler.py` — **Member 3 (Medium-Hard):** CSV & JSON saving/loading, Pandas data cleaning, filtering, and grouping by category.
- `analytics.py` — **Member 4 (Hard):** NumPy mean & standard deviation, lambda sorting, 3 Matplotlib graphs (Bar, Pie, Line), and `insights.txt` report.
- `data/` — Sample `transactions.csv` and `budgets.json`.
- `output/` — Generated PNG graphs (`output/charts/`) and `output/insights.txt`.
- `VIVA_GUIDE.md` — Simple line-by-line explanation and viva questions for all 4 members.

## How to Run

1. Install required libraries (if not already installed):
   ```bash
   pip install -r requirements.txt
   ```
2. Run the project:
   ```bash
   python main.py
   ```
