# ============================================================
# Member 2: OOP & Budget Management (Medium)
# Covers:
#   - Custom Exceptions
#   - Classes, Constructors, Encapsulation
#   - Inheritance & Polymorphism
#   - Budget Management & Alerts
# ============================================================


# Custom Exceptions
class InvalidAmountError(Exception):
    """Raised when amount is zero, negative, or not a valid number."""
    pass


class BudgetExceededError(Exception):
    """Raised when spending in a category goes over its budget limit."""
    pass


# Base Class
class Transaction:
    def __init__(self, date, t_type, category, amount, description=""):
        self.date = str(date).strip()
        self.t_type = str(t_type).strip()
        self.category = str(category).strip()
        self.description = str(description).strip()
        # Private attribute for encapsulation
        self.__amount = 0.0
        self.set_amount(amount)

    # Getter method (Encapsulation)
    def get_amount(self):
        return self.__amount

    # Setter method with validation (Encapsulation)
    def set_amount(self, amount):
        try:
            value = float(amount)
        except ValueError:
            raise InvalidAmountError("Amount must be a valid number.")

        if value <= 0:
            raise InvalidAmountError("Amount must be greater than 0.")
        self.__amount = round(value, 2)

    # Method meant to be overridden by child classes (Polymorphism)
    def get_signed_amount(self):
        return self.__amount

    # Method meant to be overridden by child classes (Polymorphism)
    def get_details(self):
        return f"{self.date} | {self.t_type} | {self.category} | Rs.{self.__amount:.2f} | {self.description}"

    # Converts object into common dictionary format for CSV/JSON
    def to_dict(self):
        return {
            "date": self.date,
            "type": self.t_type,
            "category": self.category,
            "amount": self.__amount,
            "description": self.description,
        }


# Child Class 1 (Inheritance)
class Income(Transaction):
    def __init__(self, date, category, amount, description=""):
        super().__init__(date, "Income", category, amount, description)

    # Polymorphism: Income adds to balance (+)
    def get_signed_amount(self):
        return self.get_amount()

    def get_details(self):
        return f"[+] {self.date} | Income  | {self.category:<13} | +Rs.{self.get_amount():>8.2f} | {self.description}"


# Child Class 2 (Inheritance)
class Expense(Transaction):
    def __init__(self, date, category, amount, description=""):
        super().__init__(date, "Expense", category, amount, description)

    # Polymorphism: Expense subtracts from balance (-)
    def get_signed_amount(self):
        return -self.get_amount()

    def get_details(self):
        return f"[-] {self.date} | Expense | {self.category:<13} | -Rs.{self.get_amount():>8.2f} | {self.description}"


def create_transaction(date, t_type, category, amount, description=""):
    """Helper function to create either an Income or Expense object."""
    clean_type = str(t_type).strip().lower()
    if clean_type == "income":
        return Income(date, category, amount, description)
    else:
        return Expense(date, category, amount, description)


# Budget Management Class
class BudgetManager:
    def __init__(self, initial_budgets=None):
        # Encapsulated dictionary storing {category: budget_limit}
        self.__budgets = {}
        if initial_budgets:
            for cat, limit in initial_budgets.items():
                self.__budgets[cat.strip().title()] = float(limit)

    def set_budget(self, category, limit):
        try:
            value = float(limit)
        except ValueError:
            raise InvalidAmountError("Budget limit must be a valid number.")

        if value <= 0:
            raise InvalidAmountError("Budget limit must be greater than 0.")

        clean_cat = category.strip().title()
        self.__budgets[clean_cat] = round(value, 2)

    def get_budgets(self):
        # Return a copy so external code cannot modify private dict directly
        return dict(self.__budgets)

    def check_budget_alert(self, category, total_spent):
        """
        Checks if spending in a category is safe, near limit (>=80%), or exceeded.
        Raises BudgetExceededError if spending is over the limit.
        """
        clean_cat = category.strip().title()
        if clean_cat not in self.__budgets:
            return f"No budget set for '{clean_cat}'."

        limit = self.__budgets[clean_cat]
        if total_spent > limit:
            extra = total_spent - limit
            raise BudgetExceededError(
                f"ALERT: '{clean_cat}' budget exceeded! "
                f"Spent Rs.{total_spent:.2f} / Limit Rs.{limit:.2f} (Over by Rs.{extra:.2f})"
            )
        elif total_spent >= 0.8 * limit:
            percent = (total_spent / limit) * 100
            return (
                f"WARNING: You have used {percent:.1f}% of your '{clean_cat}' budget "
                f"(Rs.{total_spent:.2f} / Rs.{limit:.2f})."
            )
        else:
            remaining = limit - total_spent
            return (
                f"OK: '{clean_cat}' is within budget. "
                f"Remaining: Rs.{remaining:.2f} (Limit: Rs.{limit:.2f})."
            )
