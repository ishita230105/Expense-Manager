import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import sqlite3
import csv
from datetime import datetime

class ExpenseTrackerApp:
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

