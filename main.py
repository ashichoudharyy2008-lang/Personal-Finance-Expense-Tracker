# ============================================================
# Member 1: Menu & Transactions (Easy) + Main Integration
# Covers:
#   - Main menu and user input
#   - Add income / expenses
#   - View / search transactions
#   - Calculate total income, expenses, and balance
#   - Connects Member 2, Member 3, and Member 4 modules
# ============================================================

import os
from datetime import date

# Import Member 2 (OOP & Budget)
from oop_budget import (
    create_transaction,
    BudgetManager,
    InvalidAmountError,
    BudgetExceededError,
)

# Import Member 3 (File Handling & Pandas)
from file_handler import (
    save_transactions_csv,
    load_transactions_csv,
    save_transactions_json,
    save_budgets_json,
    load_budgets_json,
    filter_transactions,
    group_by_category,
)

# Import Member 4 (NumPy, Lambda Sorting & Graphs)
from analytics import (
    sort_transactions,
    get_expense_stats,
    create_graphs,
    generate_insights,
)

# Paths inside our project folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(BASE_DIR, "data", "transactions.csv")
JSON_FILE = os.path.join(BASE_DIR, "data", "transactions.json")
BUDGET_FILE = os.path.join(BASE_DIR, "data", "budgets.json")
CHARTS_DIR = os.path.join(BASE_DIR, "output", "charts")
INSIGHTS_FILE = os.path.join(BASE_DIR, "output", "insights.txt")


# ---------------- MEMBER 1 FUNCTIONS ----------------

def add_transaction(transactions, budget_manager, t_type):
    """Takes user input to add a new Income or Expense transaction."""
    print(f"\n--- Add {t_type} ---")
    today_str = date.today().strftime("%Y-%m-%d")
    t_date = input(f"Enter date (YYYY-MM-DD) [Press Enter for {today_str}]: ").strip()
    if not t_date:
        t_date = today_str

    category = input("Enter category (e.g. Food, Travel, Salary, Books): ").strip().title()
    if not category:
        print("Category cannot be empty!")
        return

    amount_input = input("Enter amount (Rs.): ").strip()
    description = input("Enter short description: ").strip()
    if not description:
        description = "No description"

    # Member 2: Create OOP object and validate amount with custom exception
    try:
        tx_obj = create_transaction(t_date, t_type, category, amount_input, description)
    except InvalidAmountError as err:
        print(f"Error: {err}")
        return

    transactions.append(tx_obj.to_dict())
    print("Transaction added successfully!")
    print(tx_obj.get_details())

    # If it is an Expense, check category budget alert (M2 + M3 coordination)
    if t_type == "Expense":
        cat_totals = group_by_category(transactions, t_type="Expense")
        spent_in_cat = cat_totals.get(category, 0.0)
        try:
            status_msg = budget_manager.check_budget_alert(category, spent_in_cat)
            print(status_msg)
        except BudgetExceededError as alert:
            print(alert)


def view_transactions(transactions):
    """Displays all transactions using Member 2's polymorphic get_details() method."""
    print("\n--- All Transactions ---")
    if not transactions:
        print("No transactions found.")
        return

    print("-" * 78)
    for index, row in enumerate(transactions, start=1):
        try:
            obj = create_transaction(
                row["date"], row["type"], row["category"], row["amount"], row["description"]
            )
            print(f"{index:>2}. {obj.get_details()}")
        except InvalidAmountError:
            print(f"{index:>2}. {row}")
    print("-" * 78)


def search_transactions(transactions):
    """Searches transactions by keyword in category, description, or date."""
    print("\n--- Search Transactions ---")
    if not transactions:
        print("No transactions to search.")
        return

    keyword = input("Enter keyword (category / description / date): ").strip().lower()
    if not keyword:
        print("Please enter a keyword.")
        return

    matches = []
    for t in transactions:
        if (
            keyword in str(t["category"]).lower()
            or keyword in str(t["description"]).lower()
            or keyword in str(t["date"]).lower()
        ):
            matches.append(t)

    if matches:
        print(f"Found {len(matches)} matching transaction(s):")
        view_transactions(matches)
    else:
        print("No matching transactions found.")


def calculate_totals(transactions):
    """Calculates total income, total expenses, and current balance."""
    total_income = 0.0
    total_expense = 0.0

    for t in transactions:
        if str(t["type"]).lower() == "income":
            total_income += float(t["amount"])
        else:
            total_expense += float(t["amount"])

    balance = total_income - total_expense

    print("\n--- Account Summary ---")
    print(f"Total Income   : Rs.{total_income:.2f}")
    print(f"Total Expenses : Rs.{total_expense:.2f}")
    print(f"Net Balance    : Rs.{balance:.2f}")


# ---------------- COORDINATION HELPERS ----------------

def manage_budgets_menu(transactions, budget_manager):
    """Menu option for Member 2's Budget Management & Alerts."""
    print("\n--- Budget Management ---")
    print("1. Set / Update Category Budget")
    print("2. View All Budgets & Alerts")
    choice = input("Choose option (1-2): ").strip()

    if choice == "1":
        cat = input("Enter category name (e.g. Food, Travel): ").strip().title()
        limit = input("Enter budget limit (Rs.): ").strip()
        try:
            budget_manager.set_budget(cat, limit)
            save_budgets_json(budget_manager.get_budgets(), BUDGET_FILE)
            print(f"Budget set: {cat} -> Rs.{float(limit):.2f} (Saved to budgets.json)")
        except InvalidAmountError as err:
            print(f"Error: {err}")

    elif choice == "2":
        budgets = budget_manager.get_budgets()
        if not budgets:
            print("No budgets set yet.")
            return

        expense_totals = group_by_category(transactions, t_type="Expense")
        print("\nCurrent Budget Status:")
        for cat in budgets:
            spent = expense_totals.get(cat, 0.0)
            try:
                msg = budget_manager.check_budget_alert(cat, spent)
                print(" -", msg)
            except BudgetExceededError as alert:
                print(" -", alert)
    else:
        print("Invalid choice.")


def pandas_analysis_menu(transactions):
    """Menu option for Member 3's Pandas Filtering & Grouping."""
    print("\n--- Pandas Filter & Group ---")
    print("1. Filter by Type (Income / Expense)")
    print("2. Filter by Category")
    print("3. Group Expenses by Category (Pandas groupby)")
    choice = input("Choose option (1-3): ").strip()

    if choice == "1":
        t_type = input("Enter type (Income or Expense): ").strip()
        filtered = filter_transactions(transactions, t_type=t_type)
        view_transactions(filtered)

    elif choice == "2":
        cat = input("Enter category name: ").strip()
        filtered = filter_transactions(transactions, category=cat)
        view_transactions(filtered)

    elif choice == "3":
        grouped = group_by_category(transactions, t_type="Expense")
        if not grouped:
            print("No expenses found.")
        else:
            print("\nExpense Total by Category:")
            for cat, total in grouped.items():
                print(f"  {cat:<15}: Rs.{total:.2f}")
    else:
        print("Invalid choice.")


def stats_and_sorting_menu(transactions):
    """Menu option for Member 4's NumPy Stats & Lambda Sorting."""
    print("\n--- NumPy Stats & Lambda Sorting ---")
    stats = get_expense_stats(transactions)
    print(f"Expense Count  : {stats['count']}")
    print(f"Mean Expense   : Rs.{stats['mean']:.2f}")
    print(f"Std Deviation  : Rs.{stats['std']:.2f}")
    print(f"Min Expense    : Rs.{stats['min']:.2f}")
    print(f"Max Expense    : Rs.{stats['max']:.2f}")

    print("\nSort Transactions using Lambda:")
    print("1. Highest Amount First")
    print("2. Lowest Amount First")
    print("3. Newest Date First")
    print("4. Category (A-Z)")
    choice = input("Choose option (1-4): ").strip()

    if choice == "1":
        view_transactions(sort_transactions(transactions, "amount", reverse=True))
    elif choice == "2":
        view_transactions(sort_transactions(transactions, "amount", reverse=False))
    elif choice == "3":
        view_transactions(sort_transactions(transactions, "date", reverse=True))
    elif choice == "4":
        view_transactions(sort_transactions(transactions, "category", reverse=False))
    else:
        print("Invalid choice.")


# ---------------- MAIN PROGRAM LOOP ----------------

def main():
    # Load saved data at startup (Member 3)
    transactions = load_transactions_csv(CSV_FILE)
    saved_budgets = load_budgets_json(BUDGET_FILE)
    budget_manager = BudgetManager(saved_budgets)

    print("================================================")
    print("   PERSONAL FINANCE & EXPENSE TRACKER (CAPSTONE)")
    print("================================================")
    print(f"Loaded {len(transactions)} transaction(s) from CSV.")

    while True:
        print("\n---------------- MAIN MENU ----------------")
        print("1. Add Income")
        print("2. Add Expense")
        print("3. View All Transactions")
        print("4. Search Transactions")
        print("5. View Income, Expense & Balance Summary")
        print("6. Manage Budgets & Check Alerts (M2)")
        print("7. Filter & Group Data with Pandas (M3)")
        print("8. Save Data to CSV & JSON / Reload Clean (M3)")
        print("9. View NumPy Stats & Lambda Sorting (M4)")
        print("10. Generate 3 Graphs & insights.txt (M4)")
        print("11. Save & Exit")
        print("-------------------------------------------")

        choice = input("Enter your choice (1-11): ").strip()

        if choice == "1":
            add_transaction(transactions, budget_manager, "Income")
        elif choice == "2":
            add_transaction(transactions, budget_manager, "Expense")
        elif choice == "3":
            view_transactions(transactions)
        elif choice == "4":
            search_transactions(transactions)
        elif choice == "5":
            calculate_totals(transactions)
        elif choice == "6":
            manage_budgets_menu(transactions, budget_manager)
        elif choice == "7":
            pandas_analysis_menu(transactions)
        elif choice == "8":
            save_transactions_csv(transactions, CSV_FILE)
            save_transactions_json(transactions, JSON_FILE)
            save_budgets_json(budget_manager.get_budgets(), BUDGET_FILE)
            transactions = load_transactions_csv(CSV_FILE)
            print("Data cleaned with Pandas and saved to CSV & JSON!")
        elif choice == "9":
            stats_and_sorting_menu(transactions)
        elif choice == "10":
            if not transactions:
                print("No transactions available for graphs and insights.")
            else:
                show_choice = input("Display graph windows on screen too? (y/n): ").strip().lower()
                show_flag = (show_choice == "y")
                files = create_graphs(transactions, CHARTS_DIR, show_plots=show_flag)
                print("\n3 Graphs saved successfully:")
                for f in files:
                    print(" ->", f)

                report = generate_insights(transactions, budget_manager.get_budgets(), INSIGHTS_FILE)
                print("\n" + report)
                print(f"Insights saved to: {INSIGHTS_FILE}")
        elif choice == "11":
            save_transactions_csv(transactions, CSV_FILE)
            save_transactions_json(transactions, JSON_FILE)
            save_budgets_json(budget_manager.get_budgets(), BUDGET_FILE)
            print("All data saved. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number between 1 and 11.")


if __name__ == "__main__":
    main()
