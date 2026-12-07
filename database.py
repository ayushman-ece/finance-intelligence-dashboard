
import sqlite3
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "finance.db"


def get_connection():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transaction_date TEXT NOT NULL,
                description TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                transaction_type TEXT NOT NULL
                    CHECK(transaction_type IN ('Income', 'Expense')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS budgets (
                category TEXT PRIMARY KEY,
                monthly_limit REAL NOT NULL CHECK(monthly_limit > 0)
            )
        """)


def add_transaction(data):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO transactions (
                transaction_date, description, category,
                amount, transaction_type
            )
            VALUES (?, ?, ?, ?, ?)
        """, data)


def import_transactions(records):
    with get_connection() as conn:
        conn.executemany("""
            INSERT INTO transactions (
                transaction_date, description, category,
                amount, transaction_type
            )
            VALUES (?, ?, ?, ?, ?)
        """, records)


def get_transactions():
    with get_connection() as conn:
        return pd.read_sql_query("""
            SELECT *
            FROM transactions
            ORDER BY transaction_date DESC, id DESC
        """, conn)


def delete_transaction(transaction_id):
    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM transactions WHERE id = ?",
            (transaction_id,)
        )
        return cursor.rowcount > 0


def set_budget(category, monthly_limit):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO budgets (category, monthly_limit)
            VALUES (?, ?)
            ON CONFLICT(category)
            DO UPDATE SET monthly_limit = excluded.monthly_limit
        """, (category, monthly_limit))


def get_budgets():
    with get_connection() as conn:
        return pd.read_sql_query("""
            SELECT category, monthly_limit
            FROM budgets
            ORDER BY category
        """, conn)


def delete_budget(category):
    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM budgets WHERE category = ?",
            (category,)
        )
        return cursor.rowcount > 0
