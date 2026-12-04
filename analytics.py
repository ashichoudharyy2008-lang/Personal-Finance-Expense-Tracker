# ============================================================
# Member 4: NumPy, Lambda Sorting & Graphs (Hard)
# Covers:
#   - NumPy mean and standard deviation
#   - Lambda sorting
#   - 3 different graphs (Bar, Pie, Line)
#   - Spending insights saved to insights.txt
# ============================================================

import os
import numpy as np
import matplotlib.pyplot as plt
from file_handler import group_by_category


def sort_transactions(transactions, sort_by="amount", reverse=True):
    """Sorts a list of transaction dicts using a lambda function."""
    if not transactions:
        return []

    if sort_by == "amount":
        return sorted(transactions, key=lambda x: float(x["amount"]), reverse=reverse)
    elif sort_by == "date":
        return sorted(transactions, key=lambda x: str(x["date"]), reverse=reverse)
    elif sort_by == "category":
        return sorted(transactions, key=lambda x: str(x["category"]).lower(), reverse=reverse)
    else:
        return list(transactions)


def get_expense_stats(transactions):
    """Uses NumPy to calculate mean, standard deviation, min, and max of expenses."""
    expense_amounts = []
    for t in transactions:
        if str(t["type"]).lower() == "expense":
            expense_amounts.append(float(t["amount"]))

    if len(expense_amounts) == 0:
        return {
            "count": 0,
            "mean": 0.0,
            "std": 0.0,
            "min": 0.0,
            "max": 0.0,
        }

    arr = np.array(expense_amounts)
    return {
        "count": len(expense_amounts),
        "mean": round(float(np.mean(arr)), 2),
        "std": round(float(np.std(arr)), 2),
        "min": round(float(np.min(arr)), 2),
        "max": round(float(np.max(arr)), 2),
    }


def create_graphs(transactions, charts_dir, show_plots=False):
    """Creates 3 different graphs (Bar, Pie, Line) and saves them as PNG files."""
    if not transactions:
        return []

    os.makedirs(charts_dir, exist_ok=True)
    saved_files = []

    # Prepare category-wise expense totals (using Member 3's function)
    expense_by_cat = group_by_category(transactions, t_type="Expense")

    # ---------------- GRAPH 1: BAR CHART ----------------
    if expense_by_cat:
        categories = list(expense_by_cat.keys())
        amounts = list(expense_by_cat.values())

        plt.figure(figsize=(8, 5))
        plt.bar(categories, amounts, color="skyblue", edgecolor="black")
        plt.title("Expenses by Category (Bar Chart)")
        plt.xlabel("Category")
        plt.ylabel("Total Amount (Rs.)")
        plt.xticks(rotation=25)
        plt.tight_layout()

        bar_path = os.path.join(charts_dir, "1_expense_bar_chart.png")
        plt.savefig(bar_path)
        saved_files.append(bar_path)
        if show_plots:
            plt.show()
        plt.close()

    # ---------------- GRAPH 2: PIE CHART ----------------
    if expense_by_cat:
        categories = list(expense_by_cat.keys())
        amounts = list(expense_by_cat.values())

        plt.figure(figsize=(7, 6))
        plt.pie(amounts, labels=categories, autopct="%1.1f%%", startangle=140)
        plt.title("Expense Distribution by Category (Pie Chart)")
        plt.tight_layout()

        pie_path = os.path.join(charts_dir, "2_expense_pie_chart.png")
        plt.savefig(pie_path)
        saved_files.append(pie_path)
        if show_plots:
            plt.show()
        plt.close()

    # ---------------- GRAPH 3: LINE CHART ----------------
    # Group daily income and expense by date
    daily_income = {}
    daily_expense = {}

    for t in transactions:
        date = t["date"]
        amt = float(t["amount"])
        if str(t["type"]).lower() == "income":
            daily_income[date] = daily_income.get(date, 0) + amt
        else:
            daily_expense[date] = daily_expense.get(date, 0) + amt

    all_dates = sorted(set(list(daily_income.keys()) + list(daily_expense.keys())), key=lambda d: d)
    income_line = [daily_income.get(d, 0) for d in all_dates]
    expense_line = [daily_expense.get(d, 0) for d in all_dates]

    plt.figure(figsize=(9, 5))
    plt.plot(all_dates, income_line, marker="o", color="green", label="Income")
    plt.plot(all_dates, expense_line, marker="s", color="red", label="Expense")
    plt.title("Income vs Expense Trend Over Time (Line Graph)")
    plt.xlabel("Date")
    plt.ylabel("Amount (Rs.)")
    plt.xticks(rotation=30)
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()

    line_path = os.path.join(charts_dir, "3_income_vs_expense_line.png")
    plt.savefig(line_path)
    saved_files.append(line_path)
    if show_plots:
        plt.show()
    plt.close()

    return saved_files


def generate_insights(transactions, budgets, output_path):
    """Generates spending insights using NumPy + Lambda sorting and saves to insights.txt."""
    total_income = 0.0
    total_expense = 0.0

    for t in transactions:
        if str(t["type"]).lower() == "income":
            total_income += float(t["amount"])
        else:
            total_expense += float(t["amount"])

    balance = total_income - total_expense
    stats = get_expense_stats(transactions)
    expense_by_cat = group_by_category(transactions, t_type="Expense")

    # Sort categories by highest spending using lambda
    sorted_cats = sorted(expense_by_cat.items(), key=lambda item: item[1], reverse=True)

    # Get top 3 biggest single expenses using lambda sorting
    only_expenses = [t for t in transactions if str(t["type"]).lower() == "expense"]
    top_expenses = sort_transactions(only_expenses, sort_by="amount", reverse=True)[:3]

    lines = []
    lines.append("====================================================")
    lines.append("           PERSONAL FINANCE SPENDING INSIGHTS       ")
    lines.append("====================================================")
    lines.append(f"Total Transactions : {len(transactions)}")
    lines.append(f"Total Income       : Rs.{total_income:.2f}")
    lines.append(f"Total Expense      : Rs.{total_expense:.2f}")
    lines.append(f"Net Balance        : Rs.{balance:.2f}")
    lines.append("")
    lines.append("--- NumPy Expense Statistics ---")
    lines.append(f"Number of Expenses : {stats['count']}")
    lines.append(f"Average (Mean)     : Rs.{stats['mean']:.2f}")
    lines.append(f"Std Deviation      : Rs.{stats['std']:.2f}")
    lines.append(f"Lowest Expense     : Rs.{stats['min']:.2f}")
    lines.append(f"Highest Expense    : Rs.{stats['max']:.2f}")
    lines.append("")

    if sorted_cats:
        top_cat, top_amt = sorted_cats[0]
        low_cat, low_amt = sorted_cats[-1]
        lines.append("--- Category Breakdown (Sorted Highest to Lowest) ---")
        for cat, amt in sorted_cats:
            percent = (amt / total_expense) * 100 if total_expense > 0 else 0
            lines.append(f"  - {cat:<15}: Rs.{amt:>8.2f} ({percent:.1f}%)")
        lines.append("")
        lines.append(f"Highest Spending Category : {top_cat} (Rs.{top_amt:.2f})")
        lines.append(f"Lowest Spending Category  : {low_cat} (Rs.{low_amt:.2f})")
        lines.append("")

    if top_expenses:
        lines.append("--- Top 3 Largest Expenses ---")
        for i, exp in enumerate(top_expenses, start=1):
            lines.append(
                f"  {i}. {exp['date']} | {exp['category']} | Rs.{float(exp['amount']):.2f} ({exp['description']})"
            )
        lines.append("")

    if budgets:
        lines.append("--- Budget Status ---")
        for cat, limit in budgets.items():
            spent = expense_by_cat.get(cat, 0.0)
            if spent > limit:
                status = f"EXCEEDED by Rs.{spent - limit:.2f}"
            elif spent >= 0.8 * limit:
                status = "WARNING (80%+ used)"
            else:
                status = "OK (Within limit)"
            lines.append(f"  - {cat:<15}: Spent Rs.{spent:.2f} / Limit Rs.{limit:.2f} -> {status}")
        lines.append("")

    lines.append("====================================================")
    report_text = "\n".join(lines)

    folder = os.path.dirname(output_path)
    if folder:
        os.makedirs(folder, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report_text)

    return report_text
