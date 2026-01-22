import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import sqlite3
import csv
from datetime import datetime

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Professional Expense Tracker (SQL Edition)")
        self.root.geometry("1100x650")

        self.conn = sqlite3.connect("expenses.db")
        self.setup_database()

        self.categories = ["Rent", "Food", "Entertainment", "Car", "Credit Cards"]

        self.create_widgets()
        self.load_data_from_db()
    def setup_database(self):
        cursor = self.conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS expenses 
                          (id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, category TEXT, amount REAL)''')
        cursor.execute('''CREATE TABLE IF NOT EXISTS settings 
                          (key TEXT PRIMARY KEY, value REAL)''')
        cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('budget', 0.0)")
        self.conn.commit()
    def get_budget(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT value FROM settings WHERE key='budget'")
        return cursor.fetchone()[0]

    def set_budget(self):
        new_budget = simpledialog.askfloat("Set Budget", "Enter your monthly budget:", minvalue=0)
        if new_budget is not None:
            cursor = self.conn.cursor()
            cursor.execute("UPDATE settings SET value=? WHERE key='budget'", (new_budget,))
            self.conn.commit()
            self.load_data_from_db()
    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky="nsew")

        # --- Input Section ---
        input_frame = ttk.LabelFrame(main_frame, text="Log New Transaction", padding="10")
        input_frame.grid(row=0, column=0, sticky="nw", padx=10)

        ttk.Label(input_frame, text="Date:").grid(row=0, column=0, sticky="w")
        self.date_entry = ttk.Entry(input_frame)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.date_entry.grid(row=0, column=1, pady=5)

        ttk.Label(input_frame, text="Category:").grid(row=1, column=0, sticky="w")
        self.category_combobox = ttk.Combobox(input_frame, values=self.categories)
        self.category_combobox.grid(row=1, column=1, pady=5)

        ttk.Label(input_frame, text="Amount ($):").grid(row=2, column=0, sticky="w")
        self.amount_entry = ttk.Entry(input_frame)
        self.amount_entry.grid(row=2, column=1, pady=5)
        #BUTTONS
        ttk.Button(input_frame, text="Add to Database", command=self.add_expense).grid(row=3, column=0, columnspan=2,
                                                                                       pady=10)
        ttk.Button(input_frame, text="Set Monthly Budget", command=self.set_budget).grid(row=4, column=0, columnspan=2,
                                                                                         pady=5)
        #Display
        display_frame = ttk.LabelFrame(main_frame, text="Financial Overview", padding="10")
        display_frame.grid(row=0, column=1, sticky="nsew", padx=10)

        self.expense_tree = ttk.Treeview(display_frame, columns=('SNo', 'ID', 'Date', 'Category', 'Amount'),
                                         show='headings')
        self.expense_tree.heading('SNo', text='S.No')
        self.expense_tree.heading('ID', text='ID')
        self.expense_tree.heading('Date', text='Date')
        self.expense_tree.heading('Category', text='Category')
        self.expense_tree.heading('Amount', text='Amount')

        self.expense_tree.column("SNo", width=50, anchor="center")
        self.expense_tree.column("ID", width=0, stretch=tk.NO)
        self.expense_tree.column("Date", width=100)
        self.expense_tree.column("Category", width=150)
        self.expense_tree.column("Amount", width=100)
        self.expense_tree.grid(row=0, column=0, sticky="nsew")
        self.budget_label = ttk.Label(display_frame, text="Budget: $0.00", font=("Arial", 11))
        self.budget_label.grid(row=1, column=0, sticky="w", pady=(10, 2))

        self.spent_label = ttk.Label(display_frame, text="Total Spent: $0.00", font=("Arial", 11))
        self.spent_label.grid(row=2, column=0, sticky="w", pady=2)

        self.remaining_label = ttk.Label(display_frame, text="Remaining: $0.00", font=("Arial", 12, "bold"))
        self.remaining_label.grid(row=3, column=0, sticky="w", pady=2)

    def add_expense(self):
        try:
            date = self.date_entry.get()
            cat = self.category_combobox.get()
            amt = float(self.amount_entry.get())
            cursor = self.conn.cursor()
            cursor.execute("INSERT INTO expenses (date, category, amount) VALUES (?, ?, ?)", (date, cat, amt))
            self.conn.commit()
            self.load_data_from_db()
            self.amount_entry.delete(0, tk.END)
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number for amount")

    def load_data_from_db(self):
        for item in self.expense_tree.get_children():
            self.expense_tree.delete(item)

        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM expenses ORDER BY date DESC")
        rows = cursor.fetchall()

        total_spent = 0
        for index, row in enumerate(rows, start=1):
            self.expense_tree.insert('', 'end', values=(index, row[0], row[1], row[2], row[3]))
            total_spent += row[3]

        current_budget = self.get_budget()
        remaining = current_budget - total_spent
        self.budget_label.config(text=f"Budget: ${current_budget:.2f}")
        self.spent_label.config(text=f"Total Spent: ${total_spent:.2f}")
        self.remaining_label.config(text=f"Remaining: ${remaining:.2f}",
                                    foreground="red" if remaining < 0 else "green")

    def delete_expense(self):
        selected_item = self.expense_tree.selection()
        if not selected_item: return
        db_id = self.expense_tree.item(selected_item)['values'][1]
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM expenses WHERE id=?", (db_id,))
        self.conn.commit()
        self.load_data_from_db()

if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()



