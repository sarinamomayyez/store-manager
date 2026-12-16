
import sqlite3
import os

# مسیر دیتابیس نسخه وب
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "web_store.db")


# اتصال به دیتابیس
def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# ساخت جدول‌های دیتابیس
def initialize_database():

    connection = get_connection()

    try:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT,
                price REAL DEFAULT 0,
                stock REAL DEFAULT 0,
                purchase_price REAL DEFAULT 0,
                barcode TEXT,
                min_stock REAL DEFAULT 0,
                unit TEXT DEFAULT 'عدد',
                items_per_package INTEGER DEFAULT 1,
                items_per_box INTEGER DEFAULT 1,
                items_per_carton INTEGER DEFAULT 1
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_number TEXT UNIQUE,
                total REAL DEFAULT 0,
                payment_method TEXT DEFAULT 'کارت',
                invoice_date TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS invoice_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER NOT NULL,
                product_id INTEGER,
                product_name TEXT,
                barcode TEXT,
                unit TEXT,
                quantity REAL DEFAULT 0,
                unit_price REAL DEFAULT 0,
                purchase_unit_price REAL DEFAULT 0,
                line_total REAL DEFAULT 0,
                FOREIGN KEY(invoice_id) REFERENCES invoices(id)
                    ON DELETE CASCADE
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                quantity REAL DEFAULT 0,
                unit_price REAL DEFAULT 0,
                total REAL DEFAULT 0,
                sale_date TEXT DEFAULT CURRENT_TIMESTAMP,
                purchase_unit_price REAL DEFAULT 0,
                payment_method TEXT DEFAULT 'کارت',
                invoice_id INTEGER,
                FOREIGN KEY(invoice_id) REFERENCES invoices(id)
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL DEFAULT 0,
                description TEXT,
                expense_date TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS purchase_batches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                quantity REAL DEFAULT 0,
                base_quantity REAL DEFAULT 0,
                unit TEXT,
                purchase_unit_price REAL DEFAULT 0,
                total_cost REAL DEFAULT 0,
                purchase_date TEXT DEFAULT CURRENT_TIMESTAMP,
                expiry_date TEXT,
                payment_method TEXT DEFAULT 'کارت',
                check_number TEXT,
                check_payee TEXT,
                check_description TEXT,
                check_issue_date TEXT,
                check_due_date TEXT,
                check_status TEXT,
                FOREIGN KEY(product_id) REFERENCES products(id)
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                setting_key TEXT UNIQUE,
                setting_value TEXT
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_sales_invoice
            ON sales(invoice_id)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_purchase_expiry
            ON purchase_batches(expiry_date)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_products_barcode
            ON products(barcode)
        """)

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
    print("Web database created successfully.")
