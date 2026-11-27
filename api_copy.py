from pathlib import Path
import sqlite3
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI

app = FastAPI(title="Smart Retail System API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "billing.db"

@app.get("/")
def home():
    return {
        "message": "Smart Retail System API is running"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "running"
    }


@app.get("/api/tables")
def get_tables():
    if not DATABASE.exists():
        return {
            "error": "Database file not found",
            "database_path": str(DATABASE)
        }

    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name
        """)

        tables = [row[0] for row in cursor.fetchall()]

    return {"tables": tables}
@app.get("/api/products/schema")
def get_products_schema():
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()

        cursor.execute("PRAGMA table_info(products)")
        columns = cursor.fetchall()

    return {
        "columns": [
            {
                "name": column[1],
                "type": column[2]
            }
            for column in columns
        ]
    }
@app.get("/api/products")
def get_products():
    with sqlite3.connect(DATABASE) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT product_id, product_name, category, price, stock
            FROM products
            ORDER BY product_id
        """)

        products = [dict(row) for row in cursor.fetchall()]

    return {"products": products}
@app.get("/api/customers/schema")
def get_customers_schema():
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()

        cursor.execute("PRAGMA table_info(customers)")
        columns = cursor.fetchall()

    return {
        "columns": [
            {
                "name": column[1],
                "type": column[2]
            }
            for column in columns
        ]
    }
@app.get("/api/customers")
def get_customers():
    with sqlite3.connect(DATABASE) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT customer_id, name, phone, email, created_at
            FROM customers
            ORDER BY name
        """)

        customers = [dict(row) for row in cursor.fetchall()]

    return {"customers": customers}
@app.get("/api/invoices/schema")
def get_invoices_schema():
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()

        cursor.execute("PRAGMA table_info(invoices)")
        columns = cursor.fetchall()

    return {
        "columns": [
            {
                "name": column[1],
                "type": column[2]
            }
            for column in columns
        ]
    }
@app.get("/api/invoices")
def get_invoices():
    with sqlite3.connect(DATABASE) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                invoice_id,
                invoice_number,
                invoice_date,
                payment_method,
                subtotal,
                discount,
                tax,
                grand_total,
                customer_id
            FROM invoices
            ORDER BY invoice_id DESC
        """)

        invoices = [dict(row) for row in cursor.fetchall()]

    return {"invoices": invoices}