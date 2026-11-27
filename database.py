import sqlite3
import pandas as pd
import os
from datetime import datetime


DATABASE = "billing.db"
DATASET = "cleaned_retail_data.csv"


# ============================================================
# LIVE STORE PRODUCTS
# ============================================================

STORE_PRODUCTS = [
    (1001, "Rice", "Grocery", 60.00, 50),
    (1002, "Milk", "Dairy", 30.00, 30),
    (1003, "Bread", "Bakery", 40.00, 20),
    (1004, "Sugar", "Grocery", 50.00, 40),
    (1005, "Biscuits", "Snacks", 20.00, 25),
    (1006, "Cooking Oil", "Grocery", 150.00, 15),
    (1007, "Tea Powder", "Beverages", 120.00, 20),
    (1008, "Coffee", "Beverages", 180.00, 10)
]


# ============================================================
# CREATE DATABASE
# ============================================================

def create_database():

    print("=" * 70)
    print("                 SMART RETAIL DATABASE")
    print("=" * 70)

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    # ========================================================
    # PRODUCTS TABLE
    # ========================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY,
            product_name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            stock INTEGER NOT NULL
        )
    """)

    # Insert the 8 store products only if they don't exist
    cursor.executemany("""
        INSERT OR IGNORE INTO products
        (
            product_id,
            product_name,
            category,
            price,
            stock
        )
        VALUES (?, ?, ?, ?, ?)
    """, STORE_PRODUCTS)

    print("\nLive product inventory ready.")
    print("Live products:", len(STORE_PRODUCTS))

    # ========================================================
    # HISTORICAL SALES DATASET
    # ========================================================

    if os.path.exists(DATASET):

        print("\nLoading historical dataset...")

        df = pd.read_csv(DATASET)

        print("Dataset loaded successfully!")
        print("Historical rows:", len(df))
        print("Historical columns:", len(df.columns))

        df.to_sql(
            "sales_dataset",
            connection,
            if_exists="replace",
            index=False
        )

        print("Historical sales dataset imported.")
        print("Rows imported:", len(df))

    else:

        print(
            "\nWARNING: cleaned_retail_data.csv "
            "was not found."
        )

    # ========================================================
    # INVOICES TABLE
    # ========================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            invoice_id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_number TEXT UNIQUE NOT NULL,
            invoice_date TEXT NOT NULL,
            customer_id TEXT,
            payment_method TEXT NOT NULL,
            subtotal REAL NOT NULL,
            discount REAL NOT NULL,
            tax REAL NOT NULL,
            grand_total REAL NOT NULL
        )
    """)

    # ========================================================
    # INVOICE ITEMS TABLE
    # ========================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoice_items (
            item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            total REAL NOT NULL,

            FOREIGN KEY (invoice_id)
                REFERENCES invoices(invoice_id),

            FOREIGN KEY (product_id)
                REFERENCES products(product_id)
        )
    """)

    # ========================================================
    # CUSTOMERS TABLE
    # ========================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            phone TEXT UNIQUE NOT NULL,
            email TEXT,
            created_at TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()

    print("\nDatabase tables created successfully!")

    print()
    print("=" * 70)
    print("DATABASE SETUP COMPLETED")
    print("=" * 70)


# ============================================================
# SHOW LIVE PRODUCTS
# ============================================================

def show_products():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            product_id,
            product_name,
            category,
            price,
            stock
        FROM products
        ORDER BY product_id
    """)

    products = cursor.fetchall()

    connection.close()

    print()
    print("=" * 75)
    print("                    LIVE STORE INVENTORY")
    print("=" * 75)

    print(
        f"{'ID':<10}"
        f"{'PRODUCT':<20}"
        f"{'CATEGORY':<18}"
        f"{'PRICE':<12}"
        f"{'STOCK':<10}"
    )

    print("-" * 75)

    for product in products:

        print(
            f"{product[0]:<10}"
            f"{product[1]:<20}"
            f"{product[2]:<18}"
            f"₹{product[3]:<11.2f}"
            f"{product[4]:<10}"
        )

    print("=" * 75)


# ============================================================
# SHOW DATABASE TABLES
# ============================================================

def show_tables():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
    """)

    tables = cursor.fetchall()

    connection.close()

    print()
    print("=" * 50)
    print("                 DATABASE TABLES")
    print("=" * 50)

    for table in tables:

        print(table[0])

    print("=" * 50)


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    create_database()

    show_products()

    show_tables()

    print()
    print("Database setup completed successfully.")