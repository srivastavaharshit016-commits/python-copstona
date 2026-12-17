# Personal Expense Tracker & Budget Advisor
# File handling: CSV for transactions, JSON for budgets

import csv
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_NAME = os.path.join(BASE_DIR, "transactions.csv")
BUDGET_FILE = os.path.join(BASE_DIR, "budgets.json")

HEADERS = ["Date", "Type", "Category", "Amount", "Description"]


# Save one transaction (object) in the CSV file
def save_transaction(txn):

    file_exists = os.path.exists(FILE_NAME) and os.path.getsize(FILE_NAME) > 0

    with open(FILE_NAME, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow(HEADERS)

        writer.writerow(txn.to_row())

    print("Transaction saved successfully!")
    print("  " + txn.describe())


# Read all transactions from CSV as a list of dictionaries
def load_transactions():

    records = []

    if not os.path.exists(FILE_NAME):
        return records

    with open(FILE_NAME, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            records.append(row)

    return records


# Generator: gives one transaction at a time
def transaction_generator(records):
    for record in records:
        yield record


# Save budgets (dictionary) in JSON file
def save_budgets(limits):
    with open(BUDGET_FILE, "w", encoding="utf-8") as file:
        json.dump(limits, file, indent=4)


# Load budgets from JSON file
def load_budgets():

    if not os.path.exists(BUDGET_FILE):
        return {}

    try:
        with open(BUDGET_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return {}
