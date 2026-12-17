# Personal Expense Tracker & Budget Advisor
# Data Analysis using Pandas, NumPy, Matplotlib and Seaborn

import os

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from storage import FILE_NAME, BASE_DIR


def show_chart():
    try:
        plt.show()
    except Exception:
        pass
    plt.close()


# Load the CSV and clean it (missing values, duplicates). Returns None on problem.
def load_clean_data(verbose=False):

    if not os.path.exists(FILE_NAME):
        print("transactions.csv file not found! Add some transactions first.")
        return None

    try:
        data = pd.read_csv(FILE_NAME)
    except (pd.errors.EmptyDataError, pd.errors.ParserError):
        print("transactions.csv is empty or damaged!")
        return None

    if verbose:
        print("\nData loaded successfully!")
        print("Records before cleaning:", len(data))

    data["Description"] = data["Description"].fillna("N/A")
    data["Amount"] = pd.to_numeric(data["Amount"], errors="coerce")
    data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
    data = data.dropna(subset=["Date", "Type", "Category", "Amount"])
    data = data.drop_duplicates()
    data = data[data["Amount"] > 0]

    if verbose:
        print("Records after cleaning :", len(data))

    if data.empty:
        print("No valid data to analyze.")
        return None

    data = data.copy()
    data["Month"] = data["Date"].dt.to_period("M").astype(str)
    return data


# One window with 2 charts: spending by category + income vs expense per month
def show_dashboard():

    data = load_clean_data()

    if data is None:
        return

    expenses = data[data["Type"] == "Expense"]
    income = data[data["Type"] == "Income"]

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Left chart: total spending per category
    if expenses.empty:
        axes[0].text(0.5, 0.5, "No expenses yet", ha="center", va="center")
        axes[0].set_axis_off()
    else:
        category_total = expenses.groupby("Category")["Amount"].sum().sort_values(ascending=False)
        axes[0].bar(category_total.index, category_total.values, color="steelblue")
        axes[0].set_title("Total Spending by Category")
        axes[0].set_xlabel("Category")
        axes[0].set_ylabel("Amount (Rs)")
        axes[0].tick_params(axis="x", rotation=30)

    # Right chart: income vs expense per month
    monthly_expense = expenses.groupby("Month")["Amount"].sum()
    monthly_income = income.groupby("Month")["Amount"].sum()
    months = sorted(set(monthly_expense.index) | set(monthly_income.index))

    axes[1].plot(months, [monthly_income.get(m, 0) for m in months], marker="o", label="Income")
    axes[1].plot(months, [monthly_expense.get(m, 0) for m in months], marker="o", label="Expense")
    axes[1].set_title("Income vs Expense (Monthly)")
    axes[1].set_xlabel("Month")
    axes[1].set_ylabel("Amount (Rs)")
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    axes[1].tick_params(axis="x", rotation=30)

    plt.tight_layout()
    plt.savefig(os.path.join(BASE_DIR, "dashboard_chart.png"))
    print("\nChart window opened (close it to continue). Saved as dashboard_chart.png")
    show_chart()


def analyze_expenses():

    data = load_clean_data(verbose=True)

    if data is None:
        return

    # ---------- Filtering ----------
    expenses = data[data["Type"] == "Expense"]
    income = data[data["Type"] == "Income"]

    if expenses.empty:
        print("No expense records found. Add some expenses to see charts.")
        return

    # ---------- NumPy statistics ----------
    amounts = expenses["Amount"].to_numpy()
    mean_val = np.mean(amounts)
    median_val = np.median(amounts)
    std_val = np.std(amounts)
    max_val = np.max(amounts)
    min_val = np.min(amounts)
    outliers = amounts[amounts > mean_val + 2 * std_val]

    total_expense = expenses["Amount"].sum()
    total_income = income["Amount"].sum()
    savings = total_income - total_expense

    # ---------- Grouping ----------
    category_total = expenses.groupby("Category")["Amount"].sum().sort_values(ascending=False)
    monthly_expense = expenses.groupby("Month")["Amount"].sum()
    monthly_income = income.groupby("Month")["Amount"].sum()
    month_category = expenses.pivot_table(index="Month", columns="Category",
                                          values="Amount", aggfunc="sum", fill_value=0)

    top_category = category_total.index[0]
    top_month = monthly_expense.idxmax()

    print("\n----- Expense Analysis -----")
    print(f"Total Income  : Rs {total_income:.2f}")
    print(f"Total Expense : Rs {total_expense:.2f}")
    print(f"Net Savings   : Rs {savings:.2f}")
    print(f"Average expense: Rs {mean_val:.2f} | Median: Rs {median_val:.2f} | Std Dev: Rs {std_val:.2f}")
    print(f"Highest expense: Rs {max_val:.2f} | Lowest: Rs {min_val:.2f}")
    print(f"Unusually large expenses (outliers): {len(outliers)}")

    print("\nCategory-wise Spending:")
    print(category_total.round(2))

    print("\nMonthly Spending:")
    print(monthly_expense.round(2))

    # ---------- Chart 1: Monthly spend by category (stacked bar) ----------
    month_category.plot(kind="bar", stacked=True, figsize=(10, 6), colormap="tab20")
    plt.title("Monthly Spending by Category")
    plt.xlabel("Month")
    plt.ylabel("Amount (Rs)")
    plt.xticks(rotation=0)
    plt.legend(title="Category", bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.tight_layout()
    plt.savefig(os.path.join(BASE_DIR, "category_chart.png"))
    show_chart()

    # ---------- Chart 2: Spending vs Income (line) ----------
    months = sorted(set(monthly_expense.index) | set(monthly_income.index))
    exp_line = [monthly_expense.get(m, 0) for m in months]
    inc_line = [monthly_income.get(m, 0) for m in months]

    plt.figure(figsize=(9, 5))
    plt.plot(months, inc_line, marker="o", label="Income")
    plt.plot(months, exp_line, marker="o", label="Expense")
    plt.title("Spending vs Income")
    plt.xlabel("Month")
    plt.ylabel("Amount (Rs)")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(BASE_DIR, "income_expense_chart.png"))
    show_chart()

    # ---------- Chart 3: Histogram of transaction sizes ----------
    plt.figure(figsize=(9, 5))
    sns.histplot(expenses["Amount"], bins=15, color="steelblue")
    plt.title("Distribution of Expense Sizes")
    plt.xlabel("Transaction Amount (Rs)")
    plt.ylabel("Number of Transactions")
    plt.tight_layout()
    plt.savefig(os.path.join(BASE_DIR, "histogram_chart.png"))
    show_chart()

    # ---------- Insights file ----------
    saving_rate = (savings / total_income * 100) if total_income > 0 else 0

    with open(os.path.join(BASE_DIR, "insights.txt"), "w", encoding="utf-8") as file:
        file.write("PERSONAL EXPENSE TRACKER INSIGHTS\n")
        file.write("---------------------------------\n")
        file.write(f"Total Income: Rs {total_income:.2f}\n")
        file.write(f"Total Expense: Rs {total_expense:.2f}\n")
        file.write(f"Net Savings: Rs {savings:.2f} ({saving_rate:.1f}% of income)\n")
        file.write(f"Highest spending category: {top_category} "
                   f"(Rs {category_total.iloc[0]:.2f})\n")
        file.write(f"Highest spending month: {top_month} "
                   f"(Rs {monthly_expense.max():.2f})\n")
        file.write(f"Average expense: Rs {mean_val:.2f}, Median: Rs {median_val:.2f}, "
                   f"Std Dev: Rs {std_val:.2f}\n")
        file.write(f"Unusually large expenses (outliers): {len(outliers)}\n")
        if savings < 0:
            file.write("Advice: You are spending more than you earn. Cut down on "
                       f"{top_category}.\n")
        else:
            file.write(f"Advice: Good job saving! Keep an eye on {top_category} spending.\n")

    print("\nAnalysis completed successfully!")
    print("Three charts and insights.txt created.")


if __name__ == "__main__":
    analyze_expenses()
