# PERSONAL EXPENSE TRACKER & BUDGET ADVISOR
# Main Python Program (menu driven)

from datetime import date, datetime

from models import Expense, Income, Budget, InvalidAmountError
from storage import (save_transaction, load_transactions, transaction_generator,
                     save_budgets, load_budgets)
from analysis import analyze_expenses, show_dashboard

# Categories stored in tuples (fixed lists)
EXPENSE_CATEGORIES = ("Food", "Travel", "Shopping", "Bills",
                      "Entertainment", "Health", "Education", "Other")
INCOME_CATEGORIES = ("Pocket Money", "Salary", "Freelance", "Gift", "Other")

# Budget object (limits kept in a dictionary, loaded from JSON file)
budget = Budget(load_budgets())


# ---------------- Input helpers (validation with type casting) ----------------

def get_amount(message):
    while True:
        try:
            value = float(input(message))
            if value <= 0:
                print("Amount must be greater than zero!")
                continue
            return value
        except ValueError:
            print("Please enter a valid number!")


def get_date(message):
    while True:
        text = input(message).strip()
        if text == "":
            return str(date.today())
        try:
            return str(datetime.strptime(text, "%Y-%m-%d").date())
        except ValueError:
            print("Invalid date! Use YYYY-MM-DD format (example: 2026-12-09).")


def get_month(message):
    while True:
        text = input(message).strip()
        if text == "":
            return str(date.today())[:7]
        try:
            return datetime.strptime(text, "%Y-%m").strftime("%Y-%m")
        except ValueError:
            print("Invalid month! Use YYYY-MM format (example: 2026-12).")


def choose_category(categories):
    print("\nSelect Category:")
    for number, name in enumerate(categories, start=1):
        print(f"{number}. {name}")

    while True:
        try:
            choice = int(input("Enter category number: "))
            if 1 <= choice <= len(categories):
                return categories[choice - 1]
            print("Number out of range!")
        except ValueError:
            print("Please enter a valid number!")


def pause():
    try:
        input("\nPress Enter to continue...")
    except EOFError:
        pass


# ---------------- Recursive function ----------------

# Adds a list of numbers by splitting it in two halves (recursion)
def recursive_sum(values):

    if len(values) == 0:
        return 0

    if len(values) == 1:
        return values[0]

    middle = len(values) // 2

    return recursive_sum(values[:middle]) + recursive_sum(values[middle:])


# ---------------- Helper calculations ----------------

def to_number(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return 0.0


# Total spent in one category during one month (list comprehension)
def month_spent(records, category, month):
    amounts = [
        to_number(record["Amount"])
        for record in records
        if record.get("Type") == "Expense"
        and record.get("Category") == category
        and str(record.get("Date", ""))[:7] == month
    ]
    return recursive_sum(amounts)


# ---------------- Menu options ----------------

def add_transaction(kind):

    try:
        if kind == "Expense":
            category = choose_category(EXPENSE_CATEGORIES)
        else:
            category = choose_category(INCOME_CATEGORIES)

        amount = get_amount("Enter amount (Rs): ")
        txn_date = get_date("Enter date (YYYY-MM-DD) or press Enter for today: ")
        description = input("Enter description (optional): ").strip()

        if kind == "Expense":
            txn = Expense(category, amount, txn_date, description)
        else:
            txn = Income(category, amount, txn_date, description)

        save_transaction(txn)

        # Budget alert after adding an expense
        if kind == "Expense":
            spent = month_spent(load_transactions(), category, txn_date[:7])
            message = budget.check(category, spent)
            if message:
                print("\n" + message)

    except InvalidAmountError as error:
        print(error)


def view_transactions():

    records = load_transactions()

    if len(records) == 0:
        print("No transactions found.")
        return

    # Lambda used as sort key (oldest first, like a ledger)
    ordered = sorted(records, key=lambda r: r["Date"])

    print(f"\n----- All Saved Transactions ({len(records)}) -----")
    print(f"{'#':>4} | {'Date':<10} | {'Type':<7} | {'Category':<14} | {'Amount (Rs)':>12} | Description")
    print("-" * 82)

    # Generator gives one record at a time
    for number, record in enumerate(transaction_generator(ordered), start=1):
        print(f"{number:>4} | {record['Date']:<10} | {record['Type']:<7} | "
              f"{record['Category']:<14} | {to_number(record['Amount']):>12,.2f} | "
              f"{record['Description']}")

    total_income = recursive_sum([to_number(r["Amount"]) for r in records if r["Type"] == "Income"])
    total_expense = recursive_sum([to_number(r["Amount"]) for r in records if r["Type"] == "Expense"])

    print("-" * 82)
    print(f"Total Income  : Rs {total_income:,.2f}")
    print(f"Total Expense : Rs {total_expense:,.2f}")
    print(f"Balance       : Rs {total_income - total_expense:,.2f}")

    # Chart for the saved data
    show_dashboard()


def search_transactions():

    records = load_transactions()

    if len(records) == 0:
        print("No transactions found.")
        return

    keyword = input("Enter category or description to search: ").strip().lower()

    if keyword == "":
        print("Search word cannot be empty!")
        return

    # Linear search using list comprehension
    found = [
        record for record in records
        if keyword in record["Category"].lower()
        or keyword in str(record["Description"]).lower()
    ]

    if len(found) == 0:
        print("No matching transactions found.")
        return

    print(f"\n{len(found)} transaction(s) found:")
    for record in found:
        print(f"{record['Date']} | {record['Type']:<7} | {record['Category']:<14} | "
              f"Rs {to_number(record['Amount']):>9.2f} | {record['Description']}")


def set_budget():

    category = choose_category(EXPENSE_CATEGORIES)
    limit = get_amount(f"Enter monthly budget limit for {category} (Rs): ")

    try:
        budget.set_limit(category, limit)
        save_budgets(budget.get_all_limits())
        print(f"Budget for {category} set to Rs {limit:.2f}")
    except InvalidAmountError as error:
        print(error)


def budget_status():

    limits = budget.get_all_limits()

    if len(limits) == 0:
        print("No budgets set yet. Use option 4 to set one.")
        return

    month = get_month("Enter month (YYYY-MM) or press Enter for current month: ")
    records = load_transactions()

    print(f"\n----- Budget Status for {month} -----")

    for category, limit in limits.items():
        spent = month_spent(records, category, month)
        percent = spent / limit * 100
        message = budget.check(category, spent)

        if spent > limit:
            status = "EXCEEDED"
        elif message:
            status = "WARNING"
        else:
            status = "OK"

        print(f"{category:<14} Spent: Rs {spent:>9.2f} / Rs {limit:>9.2f} "
              f"({percent:5.1f}%)  {status}")


def summary():

    records = load_transactions()

    if len(records) == 0:
        print("No transactions available.")
        return

    expenses = [r for r in records if r["Type"] == "Expense"]
    incomes = [r for r in records if r["Type"] == "Income"]

    total_expense = recursive_sum([to_number(r["Amount"]) for r in expenses])
    total_income = recursive_sum([to_number(r["Amount"]) for r in incomes])

    # Frequency count of expense categories (dictionary)
    frequency = {}
    for record in expenses:
        frequency[record["Category"]] = frequency.get(record["Category"], 0) + 1

    # Set of unique categories
    unique_categories = set(r["Category"] for r in expenses)

    print("\n----- Summary -----")
    print(f"Total Transactions : {len(records)}")
    print(f"Total Income       : Rs {total_income:.2f}")
    print(f"Total Expense      : Rs {total_expense:.2f}")
    print(f"Balance            : Rs {total_income - total_expense:.2f}")
    print(f"Categories used    : {len(unique_categories)}")

    # Sort by frequency using lambda
    ranked = sorted(frequency.items(), key=lambda item: item[1], reverse=True)

    print("\nMost frequent expense categories:")
    for name, count in ranked:
        print(f"  {name:<14} {count} transaction(s)")


# ---------------- Main menu ----------------

def main():

    print("\n=====================================")
    print("  PERSONAL EXPENSE TRACKER & BUDGET ADVISOR")
    print("=====================================")
    print(f"Loaded {len(load_transactions())} saved transaction(s).")

    while True:

        print("\n========== MAIN MENU ==========")
        print("1. Add Expense")
        print("2. Add Income")
        print("3. View All Transactions + Chart")
        print("4. Set Category Budget")
        print("5. Budget Status")
        print("6. Search Transactions")
        print("7. Summary")
        print("8. Analyze Data (Charts)")
        print("9. Exit")

        try:
            choice = int(input("\nEnter your choice: "))

        except ValueError:
            print("Please enter a valid number!")
            continue

        except (EOFError, KeyboardInterrupt):
            print("\nExiting...")
            break

        if choice == 1:
            add_transaction("Expense")

        elif choice == 2:
            add_transaction("Income")

        elif choice == 3:
            view_transactions()
            pause()

        elif choice == 4:
            set_budget()
            pause()

        elif choice == 5:
            budget_status()
            pause()

        elif choice == 6:
            search_transactions()
            pause()

        elif choice == 7:
            summary()
            pause()

        elif choice == 8:
            analyze_expenses()
            pause()

        elif choice == 9:
            print("Thank you for using Personal Expense Tracker!")
            break

        else:
            print("Invalid choice! Please try again.")


# Start the project
if __name__ == "__main__":
    main()
