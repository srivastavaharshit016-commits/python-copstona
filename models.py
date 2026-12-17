# Personal Expense Tracker & Budget Advisor
# Classes: Transaction (parent), Expense, Income (children), Budget

# Custom Exception
class InvalidAmountError(Exception):
    pass


# Parent Class
class Transaction:

    def __init__(self, category, amount, txn_date, description=""):
        if amount <= 0:
            raise InvalidAmountError("Amount must be greater than zero!")

        self.category = category
        self.__amount = amount          # encapsulated (private)
        self.date = txn_date
        self.description = description if description else "N/A"

    # Getter for the private amount
    def get_amount(self):
        return self.__amount

    # Overridden by child classes (polymorphism)
    def get_type(self):
        return "Transaction"

    def signed_amount(self):
        return self.__amount

    def describe(self):
        return (f"{self.date} | {self.get_type():<7} | "
                f"{self.category:<14} | Rs {self.__amount:>9.2f} | {self.description}")

    # Row written to the CSV file
    def to_row(self):
        return [self.date, self.get_type(), self.category,
                self.__amount, self.description]


# Child Class 1
class Expense(Transaction):

    def get_type(self):
        return "Expense"

    def signed_amount(self):
        return -self.get_amount()

    def describe(self):
        return "[-] " + super().describe()


# Child Class 2
class Income(Transaction):

    def get_type(self):
        return "Income"

    def signed_amount(self):
        return self.get_amount()

    def describe(self):
        return "[+] " + super().describe()


# Budget Class: category-wise monthly limits
class Budget:

    def __init__(self, limits=None):
        self.__limits = dict(limits) if limits else {}

    def set_limit(self, category, limit):
        if limit <= 0:
            raise InvalidAmountError("Budget limit must be greater than zero!")
        self.__limits[category] = limit

    def get_limit(self, category):
        return self.__limits.get(category)

    def get_all_limits(self):
        return dict(self.__limits)

    # Returns an alert message, or None if everything is fine
    def check(self, category, spent):
        limit = self.__limits.get(category)

        if limit is None:
            return None

        if spent > limit:
            return (f"ALERT: {category} budget EXCEEDED! "
                    f"Spent Rs {spent:.2f} of Rs {limit:.2f}")

        if spent >= 0.8 * limit:
            return (f"WARNING: {category} budget almost used "
                    f"({spent / limit * 100:.0f}%). Spent Rs {spent:.2f} of Rs {limit:.2f}")

        return None
