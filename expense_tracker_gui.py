import tkinter as tk
from tkinter import messagebox, ttk
import pandas as pd
from datetime import datetime
import os
import matplotlib.pyplot as plt

FILE_NAME = "expenses.csv"
BUDGET = 6000   # ✅ Set your budget here

# Create file if not exists
if not os.path.exists(FILE_NAME):
    df = pd.DataFrame(columns=["Date", "Amount", "Category", "Description"])
    df.to_csv(FILE_NAME, index=False)

# -------------------- CORE FUNCTIONS -------------------- #
def add_expense():
    """Add a new expense"""
    amount = entry_amount.get()
    category = entry_category.get()
    description = entry_description.get()

    if not amount or not category:
        messagebox.showwarning("Input Error", "Please enter Amount and Category")
        return

    try:
        amount = float(amount)
    except ValueError:
        messagebox.showerror("Invalid Input", "Amount must be a number")
        return

    category = category.strip().capitalize()
    date = datetime.now().strftime("%Y-%m-%d")

    new_data = pd.DataFrame([[date, amount, category, description]],
                            columns=["Date", "Amount", "Category", "Description"])
    new_data.to_csv(FILE_NAME, mode='a', header=False, index=False)

    entry_amount.delete(0, tk.END)
    entry_category.delete(0, tk.END)
    entry_description.delete(0, tk.END)

    messagebox.showinfo("Success", "Expense added successfully!")
    update_budget_status()


def view_expenses():
    """Show all expenses in a new window"""
    df = pd.read_csv(FILE_NAME)

    top = tk.Toplevel(root)
    top.title("All Expenses")

    tree = ttk.Treeview(top, columns=("Date", "Amount", "Category", "Description"), show="headings")
    tree.heading("Date", text="Date")
    tree.heading("Amount", text="Amount")
    tree.heading("Category", text="Category")
    tree.heading("Description", text="Description")

    for _, row in df.iterrows():
        tree.insert("", tk.END, values=list(row))

    tree.pack(fill=tk.BOTH, expand=True)


def show_summary():
    """Show total expenses per category"""
    df = pd.read_csv(FILE_NAME)
    summary = df.groupby("Category")["Amount"].sum()

    plt.figure(figsize=(6, 6))
    summary.plot.pie(autopct='%1.1f%%')
    plt.title("Expense Breakdown by Category")
    plt.show()


def update_budget_status():
    """Update budget progress"""
    df = pd.read_csv(FILE_NAME)
    total_spent = df["Amount"].sum()
    remaining = BUDGET - total_spent

    budget_label.config(text=f"Budget: ₹{BUDGET} | Spent: ₹{total_spent:.2f} | Remaining: ₹{remaining:.2f}")

    if remaining < 0:
        messagebox.showwarning("Budget Alert 🚨", f"You have exceeded your budget by ₹{abs(remaining):.2f}!")


def export_to_excel():
    """Export expenses to Excel file"""
    try:
        df = pd.read_csv(FILE_NAME)
        file_name = "expenses.xlsx"
        df.to_excel(file_name, index=False)
        messagebox.showinfo("Export Successful ✅", f"Expenses exported to {file_name}")
    except Exception as e:
        messagebox.showerror("Export Failed ❌", f"Error: {e}")


# -------------------- GUI SETUP -------------------- #
root = tk.Tk()
root.title("Personal Expense Tracker (GUI)")
root.geometry("500x450")

# Amount
tk.Label(root, text="Amount:").pack()
entry_amount = tk.Entry(root)
entry_amount.pack()

# Category
tk.Label(root, text="Category:").pack()
entry_category = tk.Entry(root)
entry_category.pack()

# Description
tk.Label(root, text="Description:").pack()
entry_description = tk.Entry(root)
entry_description.pack()

# Buttons
tk.Button(root, text="Add Expense", command=add_expense).pack(pady=5)
tk.Button(root, text="View Expenses", command=view_expenses).pack(pady=5)
tk.Button(root, text="Show Summary", command=show_summary).pack(pady=5)
tk.Button(root, text="Export to Excel", command=export_to_excel).pack(pady=5)  # ✅ New button

# Budget Status
budget_label = tk.Label(root, text="")
budget_label.pack(pady=10)
update_budget_status()

root.mainloop()
