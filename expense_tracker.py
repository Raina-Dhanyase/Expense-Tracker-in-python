import pandas as pd
import matplotlib.pyplot as plt
import os
from datetime import datetime

# File to store expenses
FILE_NAME = "expenses.csv"
BUDGET_FILE = "budget.txt"


# Initialize file if not present
if not os.path.exists(FILE_NAME):
    df = pd.DataFrame(columns=["Date", "Amount", "Category", "Description"])
    df.to_csv(FILE_NAME, index=False)


def add_expense(amount, category, description=""):
    """Add a new expense to the CSV file"""
    date = datetime.now().strftime("%Y-%m-%d")
    category = category.strip().capitalize()  # Clean input

    new_data = pd.DataFrame([[date, amount, category, description]],
                            columns=["Date", "Amount", "Category", "Description"])
    new_data.to_csv(FILE_NAME, mode='a', header=False, index=False)
    print("Expense added successfully!")

    # Only warns, doesn’t block
    check_budget()



def view_expenses():
    """Display all expenses"""
    df = pd.read_csv(FILE_NAME)
    if df.empty:
        print("No expenses recorded yet.")
    else:
        print("\n All Expenses:")
        print(df.to_string(index=False))


def monthly_summary():
    """Show category-wise summary for current month"""
    df = pd.read_csv(FILE_NAME)

    if df.empty:
        print("No expenses to summarize.")
        return

    df["Date"] = pd.to_datetime(df["Date"])
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")  # Ensure numeric
    df["Category"] = df["Category"].str.strip().str.capitalize()  #  Fix case + spaces

    current_month = datetime.now().month
    df_month = df[df["Date"].dt.month == current_month]

    if df_month.empty:
        print("No expenses recorded this month.")
        return

    summary = df_month.groupby("Category")["Amount"].sum()
    print("\n Monthly Summary:")
    print(summary)

    # Plot Pie Chart
    summary.plot(kind='pie', autopct='%1.1f%%', figsize=(6, 6))
    plt.title("Expenses by Category - This Month")
    plt.ylabel("")  # remove y-label
    plt.show()

    
def export_to_excel():
    """Export expenses to Excel (.xlsx) file"""
    df = pd.read_csv(FILE_NAME)
    excel_file = "expenses.xlsx"
    df.to_excel(excel_file, index=False, engine="openpyxl")
    print(f"Data exported to {excel_file}")

    # Convert Date column to datetime for summary
    df["Date"] = pd.to_datetime(df["Date"])
    current_month = datetime.now().month
    df_month = df[df["Date"].dt.month == current_month]

    # Create summary
    if not df_month.empty:
        summary = df_month.groupby("Category")["Amount"].sum().reset_index()
    else:
        summary = pd.DataFrame(columns=["Category", "Amount"])

    # Export to Excel with 2 sheets
    output_file = "expenses_report.xlsx"
    with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="All Expenses", index=False)
        summary.to_excel(writer, sheet_name="Monthly Summary", index=False)

    print(f"Expenses and summary exported successfully to {output_file}")


def set_budget(limit):
    """Set or update monthly budget"""
    with open(BUDGET_FILE, "w") as f:
        f.write(str(limit))
    print(f" Monthly budget set to {limit}")

def get_budget():
    """Read budget from file"""
    if not os.path.exists(BUDGET_FILE):
        return None
    with open(BUDGET_FILE, "r") as f:
        return float(f.read().strip())

def check_budget():
    """Check if current month’s spending exceeds budget"""
    budget = get_budget()
    if budget is None:
        return

    df = pd.read_csv(FILE_NAME)
    if df.empty:
        return

    df["Date"] = pd.to_datetime(df["Date"])
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
    current_month = datetime.now().month
    df_month = df[df["Date"].dt.month == current_month]

    total_spent = df_month["Amount"].sum()
    if total_spent > budget:
        print(f"Warning: You have exceeded your budget of {budget} (Spent: {total_spent})")
    else:
        print(f"Current Spending: {total_spent} / {budget}")



def main():
    while True:
        print("\n=== Personal Expense Tracker ===")
        print("1. Add Expense")
        print("2. View All Expenses")
        print("3. Monthly Summary")
        print("4. Export to Excel (with Summary)")
        print("5. Set Monthly Budget")
        print("6. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            try:
                amount = float(input("Enter amount: "))
                category = input("Enter category (Food, Travel, Bills, etc.): ")
                desc = input("Enter description (optional): ")
                add_expense(amount, category, desc)
            except ValueError:
                print(" Invalid amount. Please enter a number.")

        elif choice == "2":
            view_expenses()

        elif choice == "3":
            monthly_summary()

        elif choice == "4":
            export_to_excel()

        elif choice == "5":
            try:
                limit = float(input("Enter your monthly budget: "))
                set_budget(limit)
            except ValueError:
                print(" Please enter a valid number.")

        elif choice == "6":
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    main()
