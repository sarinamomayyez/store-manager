import sqlite3
from pathlib import Path


# مسیر ذخیره دیتابیس
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "store.db"


def get_connection():
    """ایجاد اتصال به دیتابیس."""
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def get_table_columns(connection, table_name):
    """دریافت نام ستون‌های یک جدول."""
    cursor = connection.execute(f"PRAGMA table_info({table_name})")
    return {row[1] for row in cursor.fetchall()}


def add_column_if_missing(connection, table_name, column_name, column_type):
    """اضافه کردن ستون جدید، فقط در صورت نبودن آن."""
    columns = get_table_columns(connection, table_name)

    if column_name not in columns:
        connection.execute(
            f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}"
        )
        print(f"ستون {column_name} به جدول {table_name} اضافه شد.")


def initialize_database():
    """ساخت جدول‌ها و ارتقای امن دیتابیس."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # جدول محصولات
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT,
                price REAL DEFAULT 0,
                stock REAL DEFAULT 0
            )
        """)

        # جدول مشتریان
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT
            )
        """)

        # جدول فاکتورها
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_number TEXT UNIQUE,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                total REAL NOT NULL DEFAULT 0,
                payment_method TEXT
            )
        """)

        # جدول فروش
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                quantity REAL NOT NULL,
                unit_price REAL NOT NULL,
                total REAL NOT NULL,
                sale_date TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        """)

        # جدول اقلام فاکتور
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS invoice_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER NOT NULL,
                product_id INTEGER,
                product_name TEXT NOT NULL,
                barcode TEXT,
                unit TEXT,
                quantity REAL NOT NULL,
                unit_price REAL NOT NULL,
                purchase_unit_price REAL DEFAULT 0,
                line_total REAL NOT NULL,
                FOREIGN KEY (invoice_id)
                    REFERENCES invoices(id) ON DELETE CASCADE,
                FOREIGN KEY (product_id)
                    REFERENCES products(id) ON DELETE SET NULL
            )
        """)

        # جدول هزینه‌ها
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL,
                description TEXT,
                expense_date TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # ستون‌های محصولات
        product_columns = [
            ("purchase_price", "REAL DEFAULT 0"),
            ("barcode", "TEXT"),
            ("min_stock", "REAL DEFAULT 0"),
            ("unit", "TEXT DEFAULT 'عدد'"),
            ("items_per_package", "INTEGER DEFAULT 1"),
            ("items_per_box", "INTEGER DEFAULT 1"),
            ("items_per_carton", "INTEGER DEFAULT 1"),
        ]

        for column_name, column_type in product_columns:
            add_column_if_missing(
                connection, "products", column_name, column_type
            )

        # ستون‌های فروش
        sales_columns = [
            ("purchase_unit_price", "REAL DEFAULT 0"),
            ("payment_method", "TEXT"),
            ("invoice_id", "INTEGER"),
        ]

        for column_name, column_type in sales_columns:
            add_column_if_missing(
                connection, "sales", column_name, column_type
            )

        # جدول خریدها
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS purchase_batches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                quantity REAL NOT NULL,
                base_quantity REAL NOT NULL,
                unit TEXT,
                purchase_unit_price REAL NOT NULL,
                total_cost REAL NOT NULL,
                purchase_date TEXT DEFAULT CURRENT_TIMESTAMP,
                expiry_date TEXT,
                payment_method TEXT CHECK (
                    payment_method IN ('کارت', 'چک')
                ),
                check_number TEXT,
                check_payee TEXT,
                check_description TEXT,
                check_issue_date TEXT,
                check_due_date TEXT,
                check_status TEXT DEFAULT 'در انتظار',
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        """)

        # جدول تنظیمات
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)

        # ایندکس‌ها
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_purchase_batches_product
            ON purchase_batches(product_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_purchase_batches_expiry
            ON purchase_batches(expiry_date)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_purchase_batches_check_due
            ON purchase_batches(check_due_date)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_invoice_items_invoice
            ON invoice_items(invoice_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_sales_invoice
            ON sales(invoice_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_invoices_created
            ON invoices(created_at)
        """)

        connection.commit()

        print("جدول‌های دیتابیس آماده هستند.")
        print("ستون‌های جدید واحدهای بسته‌بندی آماده شدند.")
        print("آماده‌سازی دیتابیس با موفقیت پایان یافت.")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_store_name():
    """دریافت نام فروشگاه از تنظیمات."""

    connection = get_connection()

    try:
        result = connection.execute(
            "SELECT value FROM settings WHERE key = ?",
            ("store_name",)
        ).fetchone()

        return result[0] if result and result[0] else "فروشگاه"

    finally:
        connection.close()


def get_dashboard_stats():
    """محاسبه آمار داشبورد."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("SELECT COALESCE(SUM(total), 0) FROM sales")
        total_sales = cursor.fetchone()[0] or 0

        cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses")
        total_expenses = cursor.fetchone()[0] or 0

        cursor.execute("""
            SELECT COALESCE(
                SUM(
                    s.quantity * COALESCE(
                        NULLIF(s.purchase_unit_price, 0),
                        p.purchase_price,
                        0
                    )
                ), 0
            )
            FROM sales s
            LEFT JOIN products p ON p.id = s.product_id
        """)

        cost_of_goods_sold = cursor.fetchone()[0] or 0

        gross_profit = total_sales - cost_of_goods_sold
        net_profit = gross_profit - total_expenses

        cursor.execute("SELECT COUNT(*) FROM products")
        products_count = cursor.fetchone()[0] or 0

        cursor.execute("""
            SELECT COALESCE(
                SUM(stock * COALESCE(purchase_price, 0)), 0
            )
            FROM products
        """)

        inventory_value = cursor.fetchone()[0] or 0

        return {
            "sales": total_sales,
            "expenses": total_expenses,
            "profit": net_profit,
            "products": products_count,
            "inventory_value": inventory_value,
        }

    except Exception as error:
        print("خطا در محاسبه آمار داشبورد:", error)

        return {
            "sales": 0,
            "expenses": 0,
            "profit": 0,
            "products": 0,
            "inventory_value": 0,
        }

    finally:
        connection.close()


def get_low_stock_products():
    """دریافت محصولات کم‌موجودی."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                id,
                name,
                COALESCE(stock, 0),
                COALESCE(min_stock, 0),
                COALESCE(unit, 'عدد'),
                COALESCE(items_per_box, 1),
                COALESCE(items_per_carton, 1)
            FROM products
            WHERE COALESCE(stock, 0) <= COALESCE(min_stock, 0)
            ORDER BY name
        """)

        return cursor.fetchall()

    except Exception as error:
        print("خطا در دریافت محصولات کم‌موجودی:", error)
        return []

    finally:
        connection.close()


def show_database_structure():
    """نمایش ساختار جدول‌های دیتابیس."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name
        """)

        for table in cursor.fetchall():
            table_name = table[0]
            print(f"\nجدول: {table_name}")

            cursor.execute(f"PRAGMA table_info({table_name})")

            for column in cursor.fetchall():
                print(f"  {column[1]} - {column[2]}")

    finally:
        connection.close()


if __name__ == "__main__":
    print("شروع آماده‌سازی دیتابیس فروشگاه...")
    initialize_database()
    show_database_structure()
