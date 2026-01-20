import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import sqlite3
import csv  # New import for exporting
from datetime import datetime
from fpdf import FPDF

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
