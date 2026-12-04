# ============================================================
# Member 3: File Handling & Pandas (Medium-Hard)
# Covers:
#   - CSV and JSON saving & loading
#   - Pandas data cleaning
#   - Filtering and grouping data
# ============================================================

import os
import json
import pandas as pd

# Common transaction columns agreed by all 4 members
COLUMNS = ["date", "type", "category", "amount", "description"]


def clean_dataframe(df):
    """Cleans a Pandas DataFrame of transactions."""
    if df.empty:
        return pd.DataFrame(columns=COLUMNS)

    # Keep only expected columns if extra exist
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = ""
    df = df[COLUMNS].copy()

    # Remove rows where important fields are missing
    df = df.dropna(subset=["date", "type", "category", "amount"])

    # Clean extra spaces from text columns
    df["date"] = df["date"].astype(str).str.strip()
    df["type"] = df["type"].astype(str).str.strip().str.title()
    df["category"] = df["category"].astype(str).str.strip().str.title()

    # Fill missing descriptions
    df["description"] = df["description"].fillna("No description")
    df["description"] = df["description"].astype(str).str.strip()
    df.loc[df["description"] == "", "description"] = "No description"

    # Convert amount column to numbers and remove invalid/non-positive rows
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df = df.dropna(subset=["amount"])
    df = df[df["amount"] > 0]
    df["amount"] = df["amount"].round(2)

    # Remove duplicate rows
    df = df.drop_duplicates()
    df = df.reset_index(drop=True)
    return df


def _to_dict_list(transactions):
    """Helper to make sure we have a list of dictionaries."""
    rows = []
    for item in transactions:
        if hasattr(item, "to_dict"):
            rows.append(item.to_dict())
        else:
            rows.append(item)
    return rows


# -------------------- CSV FUNCTIONS --------------------

def save_transactions_csv(transactions, file_path):
    """Saves all transactions into a CSV file using Pandas."""
    folder = os.path.dirname(file_path)
    if folder:
        os.makedirs(folder, exist_ok=True)

    rows = _to_dict_list(transactions)
    df = pd.DataFrame(rows, columns=COLUMNS)
    df = clean_dataframe(df)
    df.to_csv(file_path, index=False)


def load_transactions_csv(file_path):
    """Loads and cleans transactions from a CSV file using Pandas."""
    if not os.path.exists(file_path):
        return []

    df = pd.read_csv(file_path)
    df = clean_dataframe(df)
    return df.to_dict(orient="records")


# -------------------- JSON FUNCTIONS --------------------

def save_transactions_json(transactions, file_path):
    """Saves transactions into a JSON file."""
    folder = os.path.dirname(file_path)
    if folder:
        os.makedirs(folder, exist_ok=True)

    rows = _to_dict_list(transactions)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=4)


def load_transactions_json(file_path):
    """Loads transactions from a JSON file and cleans them with Pandas."""
    if not os.path.exists(file_path):
        return []

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    df = pd.DataFrame(data, columns=COLUMNS)
    df = clean_dataframe(df)
    return df.to_dict(orient="records")


def save_budgets_json(budgets, file_path):
    """Saves category budgets dictionary into a JSON file."""
    folder = os.path.dirname(file_path)
    if folder:
        os.makedirs(folder, exist_ok=True)

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(budgets, f, indent=4)


def load_budgets_json(file_path):
    """Loads category budgets dictionary from a JSON file."""
    if not os.path.exists(file_path):
        return {}

    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


# -------------------- PANDAS FILTER & GROUP --------------------

def filter_transactions(transactions, t_type="", category=""):
    """Filters transactions by type (Income/Expense) and/or category using Pandas."""
    rows = _to_dict_list(transactions)
    df = pd.DataFrame(rows, columns=COLUMNS)
    df = clean_dataframe(df)

    if df.empty:
        return []

    if t_type.strip():
        df = df[df["type"].str.lower() == t_type.strip().lower()]

    if category.strip():
        df = df[df["category"].str.lower() == category.strip().lower()]

    return df.to_dict(orient="records")


def group_by_category(transactions, t_type="Expense"):
    """Groups transactions by category and calculates total amount using Pandas."""
    rows = _to_dict_list(transactions)
    df = pd.DataFrame(rows, columns=COLUMNS)
    df = clean_dataframe(df)

    if df.empty:
        return {}

    if t_type.strip():
        df = df[df["type"].str.lower() == t_type.strip().lower()]

    if df.empty:
        return {}

    grouped = df.groupby("category")["amount"].sum()
    result = {}
    for cat, total in grouped.items():
        result[cat] = round(float(total), 2)
    return result
