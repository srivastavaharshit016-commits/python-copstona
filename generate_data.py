# Personal Expense Tracker & Budget Advisor
# Generate 100+ sample transactions (CSV) and default budgets (JSON)

import csv
import json
import os
import random
from datetime import date, timedelta

random.seed(42)   # same data every time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Expense categories: (min amount, max amount, sample descriptions)
categories = {
    "Food":          (80, 450,  ["Lunch", "Dinner", "Snacks", "Groceries", "Cafe"]),
    "Travel":        (50, 600,  ["Metro", "Auto", "Cab", "Bus ticket", "Petrol"]),
    "Shopping":      (300, 2500, ["Clothes", "Shoes", "Gadget", "Gift", "Online order"]),
    "Bills":         (200, 1500, ["Electricity", "Mobile recharge", "Wi-Fi", "Water bill"]),
    "Entertainment": (100, 800, ["Movie", "Netflix", "Gaming", "Concert"]),
    "Health":        (100, 1200, ["Medicine", "Doctor", "Gym"]),
    "Education":     (200, 2000, ["Books", "Course fee", "Stationery"]),
}

records = []
start = date(2026, 7, 1)
end = date(2026, 12, 8)

# Monthly income
current = start
while current <= end:
    records.append([str(current), "Income", "Pocket Money", 15000, "Monthly allowance"])
    if random.random() < 0.6:
        extra_day = current + timedelta(days=random.randint(5, 20))
        if extra_day <= end:
            records.append([str(extra_day), "Income", "Freelance",
                            random.choice([1500, 2000, 3000, 4000]), "Side project"])
    # move to first day of next month
    current = (current.replace(day=1) + timedelta(days=32)).replace(day=1)

# Random expenses (about 110)
total_days = (end - start).days
for _ in range(110):
    category = random.choice(list(categories))
    low, high, items = categories[category]
    day = start + timedelta(days=random.randint(0, total_days))
    amount = round(random.uniform(low, high), 2)
    records.append([str(day), "Expense", category, amount, random.choice(items)])

records.sort(key=lambda row: row[0])

# A few messy rows on purpose, so cleaning (duplicates / missing values) is visible
records.append(list(records[3]))                        # duplicate row
records.append(list(records[10]))                       # duplicate row
records.append(["2026-11-15", "Expense", "Food", 120.0, ""])   # missing description

with open(os.path.join(BASE_DIR, "transactions.csv"), "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["Date", "Type", "Category", "Amount", "Description"])
    writer.writerows(records)

budgets = {
    "Food": 2500, "Travel": 1800, "Shopping": 3000, "Bills": 2000,
    "Entertainment": 1200, "Health": 1500, "Education": 2500,
}
with open(os.path.join(BASE_DIR, "budgets.json"), "w", encoding="utf-8") as file:
    json.dump(budgets, file, indent=4)

print(f"{len(records)} sample transactions created successfully!")
print("Default budgets saved in budgets.json")
