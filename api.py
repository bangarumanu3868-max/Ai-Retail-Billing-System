from pathlib import Path
from contextlib import contextmanager
from datetime import datetime
import sqlite3
import os
import secrets
import io
import re
from difflib import SequenceMatcher

from fastapi import FastAPI, HTTPException, Request, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from itsdangerous import URLSafeTimedSerializer, BadSignature
from pydantic import BaseModel, Field


# ============================================================
# APP CONFIGURATION
# ==========================a==================================

app = FastAPI(title="Smart Retail System API")

# ---------------- CORS CONFIGURATION ----------------



DATABASE = Path(__file__).resolve().parent / "billing.db"


# ============================================================
# ADMIN AUTHENTICATION CONFIGURATION
# ============================================================

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "Admin@123")

SESSION_SECRET = os.getenv(
    "SESSION_SECRET",
    "change-this-to-a-long-random-secret-before-deployment",
)

SESSION_COOKIE_NAME = "admin_session"
SESSION_MAX_AGE = 8 * 60 * 60  # 8 hours

serializer = URLSafeTimedSerializer(SESSION_SECRET)


# ============================================================
# DATABASE CONNECTION
# ============================================================

def connect():
    if not DATABASE.exists():
        raise RuntimeError(f"Database not found: {DATABASE}")

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def db():
    conn = connect()

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def ensure_returns_table():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS returns (
                return_id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                product_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                refund_amount REAL NOT NULL,
                return_date TEXT NOT NULL,
                reason TEXT,
                FOREIGN KEY (invoice_id)
                    REFERENCES invoices(invoice_id)
            )
        """)
def ensure_suppliers_table():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS suppliers (
                supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                company TEXT,
                phone TEXT NOT NULL,
                email TEXT,
                address TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


def ensure_supplier_products_table():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS supplier_products (
                supplier_product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                supplier_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                purchase_price REAL NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (supplier_id)
                    REFERENCES suppliers(supplier_id)
                    ON DELETE CASCADE,

                FOREIGN KEY (product_id)
                    REFERENCES products(product_id)
                    ON DELETE CASCADE,

                UNIQUE(supplier_id, product_id)
            )
        """)
def ensure_reorders_table():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS reorders (
                reorder_id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                supplier_id INTEGER,
                suggested_quantity INTEGER NOT NULL,
                purchase_price REAL,
                status TEXT DEFAULT 'Pending',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id)
                    REFERENCES products(product_id)
                    ON DELETE CASCADE,
                FOREIGN KEY (supplier_id)
                    REFERENCES suppliers(supplier_id)
                    ON DELETE SET NULL
            )
        """)
# ============================================================
# REQUEST MODELS
# ============================================================

class LoginInput(BaseModel):
    username: str
    password: str


class ProductInput(BaseModel):
    product_name: str = Field(min_length=1)
    category: str = Field(min_length=1)
    price: float = Field(ge=0)
    stock: int = Field(ge=0)
class StockAdjustmentInput(BaseModel):
    quantity: int = Field(gt=0)
    adjustment_type: str
    reason: str = Field(min_length=1)

class CustomerInput(BaseModel):
    name: str = Field(min_length=1)
    phone: str = Field(min_length=1)
    email: str | None = None

class SupplierInput(BaseModel):
    name: str = Field(min_length=1)
    company: str | None = None
    phone: str = Field(min_length=1)
    email: str | None = None
    address: str | None = None
class SupplierProductInput(BaseModel):
    supplier_id: int
    product_id: int
    purchase_price: float = Field(ge=0)
class CartItem(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class CheckoutInput(BaseModel):
    customer_id: str
    payment_method: str
    items: list[CartItem]
    discount_percent: float = Field(default=0, ge=0, le=100)


class ReturnInput(BaseModel):
    invoice_number: str
    product_id: int
    quantity: int = Field(gt=0)
    reason: str | None = None


# ============================================================
# AUTHENTICATION MIDDLEWARE
# Protects all /api/ routes except login.
# ============================================================

@app.middleware("http")
async def admin_authentication(request: Request, call_next):
    path = request.url.path

    # Allow CORS preflight requests.
    if request.method == "OPTIONS":
        return await call_next(request)

    # Login must be accessible without a session.
    if path == "/api/auth/login" and request.method == "POST":
        return await call_next(request)

    # Protect all API endpoints.
    if path.startswith("/api/"):
        token = request.cookies.get(SESSION_COOKIE_NAME)

        try:
            if not token:
                raise BadSignature("Missing session")

            session = serializer.loads(
                token,
                max_age=SESSION_MAX_AGE,
            )

            if session.get("username") != ADMIN_USERNAME:
                raise BadSignature("Invalid session user")

        except (BadSignature, TypeError, ValueError):
            return JSONResponse(
                status_code=401,
                content={"detail": "Please log in"},
            )

    return await call_next(request)
# CORS must be registered after the authentication middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# AUTHENTICATION ROUTES
# ============================================================

@app.post("/api/auth/login")
def admin_login(data: LoginInput):
    valid_username = secrets.compare_digest(
        data.username,
        ADMIN_USERNAME,
    )

    valid_password = secrets.compare_digest(
        data.password,
        ADMIN_PASSWORD,
    )

    if not (valid_username and valid_password):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password",
        )

    token = serializer.dumps({
        "username": ADMIN_USERNAME,
    })

    response = JSONResponse({
        "message": "Login successful",
        "username": ADMIN_USERNAME,
    })

    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        httponly=True,
        secure=os.getenv("SESSION_HTTPS_ONLY", "false").lower()
        == "true",
        samesite="lax",
        max_age=SESSION_MAX_AGE,
        path="/",
    )

    return response


@app.get("/api/auth/me")
def check_admin_session():
    return {
        "username": ADMIN_USERNAME,
        "authenticated": True,
    }


@app.post("/api/auth/logout")
def admin_logout():
    response = JSONResponse({
        "message": "Logged out successfully",
    })

    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        path="/",
        httponly=True,
        samesite="lax",
        secure=os.getenv("SESSION_HTTPS_ONLY", "false").lower()
        == "true",
    )

    return response


# ============================================================
# BASIC ROUTES
# ============================================================

@app.get("/")
def home():
    return {
        "message": "Smart Retail System API is running"
    }


@app.get("/api/health")
def health():
    return {"status": "running"}


@app.get("/api/tables")
def get_tables():
    with db() as conn:
        rows = conn.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name
        """).fetchall()

    return {
        "tables": [row["name"] for row in rows]
    }


# ============================================================
# PRODUCTS
# ============================================================

@app.get("/api/products")
def get_products():
    with db() as conn:
        rows = conn.execute("""
            SELECT product_id, product_name, category, price, stock
            FROM products
            ORDER BY product_id
        """).fetchall()

    return {
        "products": [dict(row) for row in rows]
    }


@app.post("/api/products", status_code=201)
def add_product(data: ProductInput):
    name = data.product_name.strip()
    category = data.category.strip()

    if not name or not category:
        raise HTTPException(
            400,
            "Name and category are required",
        )

    with db() as conn:
        cur = conn.execute("""
            INSERT INTO products
                (product_name, category, price, stock)
            VALUES (?, ?, ?, ?)
        """, (
            name,
            category,
            data.price,
            data.stock,
        ))

        row = conn.execute("""
            SELECT * FROM products WHERE product_id = ?
        """, (cur.lastrowid,)).fetchone()

    return {"product": dict(row)}


@app.put("/api/products/{product_id}")
def update_product(product_id: int, data: ProductInput):
    with db() as conn:
        cur = conn.execute("""
            UPDATE products
            SET product_name = ?, category = ?, price = ?, stock = ?
            WHERE product_id = ?
        """, (
            data.product_name.strip(),
            data.category.strip(),
            data.price,
            data.stock,
            product_id,
        ))

        if cur.rowcount == 0:
            raise HTTPException(404, "Product not found")

        row = conn.execute("""
            SELECT * FROM products WHERE product_id = ?
        """, (product_id,)).fetchone()

    return {"product": dict(row)}


@app.delete("/api/products/{product_id}")
def delete_product(product_id: int):
    try:
        with db() as conn:
            cur = conn.execute(
                "DELETE FROM products WHERE product_id = ?",
                (product_id,),
            )

            if cur.rowcount == 0:
                raise HTTPException(
                    404,
                    "Product not found",
                )

    except sqlite3.IntegrityError:
        raise HTTPException(
            409,
            "This product is used in an invoice and cannot be deleted",
        )

    return {"message": "Product deleted"}

@app.post("/api/products/{product_id}/stock-adjustment")
def adjust_stock(
    product_id: int,
    data: StockAdjustmentInput,
):
    adjustment_type = data.adjustment_type.strip().lower()

    if adjustment_type not in {"add", "remove"}:
        raise HTTPException(
            status_code=400,
            detail="Adjustment type must be add or remove",
        )

    with db() as conn:
        row = conn.execute(
            """
            SELECT product_id, product_name, stock
            FROM products
            WHERE product_id = ?
            """,
            (product_id,),
        ).fetchone()

        if row is None:
            raise HTTPException(
                status_code=404,
                detail="Product not found",
            )

        old_stock = int(row["stock"])

        if adjustment_type == "add":
            new_stock = old_stock + data.quantity

        else:
            if data.quantity > old_stock:
                raise HTTPException(
                    status_code=400,
                    detail="Cannot remove more stock than available",
                )

            new_stock = old_stock - data.quantity

        conn.execute(
            """
            UPDATE products
            SET stock = ?
            WHERE product_id = ?
            """,
            (new_stock, product_id),
        )

        updated = conn.execute(
            """
            SELECT product_id, product_name, category, price, stock
            FROM products
            WHERE product_id = ?
            """,
            (product_id,),
        ).fetchone()

    return {
        "message": "Stock adjusted successfully",
        "product": dict(updated),
        "previous_stock": old_stock,
        "adjustment": data.quantity,
        "adjustment_type": adjustment_type,
        "reason": data.reason.strip(),
        "new_stock": new_stock,
    }
# ============================================================
# CUSTOMERS
# ============================================================

@app.get("/api/customers")
def get_customers():
    with db() as conn:
        rows = conn.execute("""
            SELECT customer_id, name, phone, email, created_at
            FROM customers
            ORDER BY name
        """).fetchall()

    return {
        "customers": [dict(row) for row in rows]
    }


@app.post("/api/customers", status_code=201)
def add_customer(data: CustomerInput):
    name = data.name.strip()
    phone = data.phone.strip()

    if not name or not phone:
        raise HTTPException(
            400,
            "Name and phone are required",
        )

    try:
        with db() as conn:
            existing = conn.execute("""
                SELECT customer_id FROM customers
                ORDER BY customer_id DESC LIMIT 1
            """).fetchone()

            if existing:
                digits = "".join(
                    c for c in existing["customer_id"]
                    if c.isdigit()
                )
                next_id = int(digits or 1000) + 1
            else:
                next_id = 1001

            customer_id = f"CUST{next_id}"

            conn.execute("""
                INSERT INTO customers
                    (customer_id, name, phone, email, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (
                customer_id,
                name,
                phone,
                data.email,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ))

    except sqlite3.IntegrityError:
        raise HTTPException(
            409,
            "Phone number already exists",
        )

    return {
        "message": "Customer added",
        "customer_id": customer_id,
    }


@app.put("/api/customers/{customer_id}")
def update_customer(
    customer_id: str,
    data: CustomerInput,
):
    try:
        with db() as conn:
            cur = conn.execute("""
                UPDATE customers
                SET name = ?, phone = ?, email = ?
                WHERE customer_id = ?
            """, (
                data.name.strip(),
                data.phone.strip(),
                data.email,
                customer_id,
            ))

            if cur.rowcount == 0:
                raise HTTPException(
                    404,
                    "Customer not found",
                )

    except sqlite3.IntegrityError:
        raise HTTPException(
            409,
            "Phone number already exists",
        )

    return {"message": "Customer updated"}


@app.delete("/api/customers/{customer_id}")
def delete_customer(customer_id: str):
    try:
        with db() as conn:
            cur = conn.execute("""
                DELETE FROM customers WHERE customer_id = ?
            """, (customer_id,))

            if cur.rowcount == 0:
                raise HTTPException(
                    404,
                    "Customer not found",
                )

    except sqlite3.IntegrityError:
        raise HTTPException(
            409,
            "This customer is linked to an invoice and cannot be deleted",
        )

    return {"message": "Customer deleted"}


# ============================================================
# INVOICES
# ============================================================

@app.get("/api/invoices")
def get_invoices():
    with db() as conn:
        rows = conn.execute("""
            SELECT invoice_id, invoice_number, invoice_date,
                   payment_method, subtotal, discount, tax,
                   grand_total, customer_id
            FROM invoices
            ORDER BY invoice_id DESC
        """).fetchall()

    return {
        "invoices": [dict(row) for row in rows]
    }

@app.get("/api/sales/summary")
def sales_summary():
    with db() as conn:
        row = conn.execute("""
            SELECT
                COALESCE(SUM(grand_total), 0) AS total_sales,
                COUNT(*) AS total_orders,
                COALESCE(AVG(grand_total), 0) AS average_bill
            FROM invoices
        """).fetchone()

        today = conn.execute("""
            SELECT
                COALESCE(SUM(grand_total), 0) AS today_sales,
                COUNT(*) AS today_orders
            FROM invoices
            WHERE DATE(invoice_date) = DATE('now')
        """).fetchone()

    return {
        "total_sales": round(float(row["total_sales"]), 2),
        "total_orders": int(row["total_orders"]),
        "average_bill": round(float(row["average_bill"]), 2),
        "today_sales": round(float(today["today_sales"]), 2),
        "today_orders": int(today["today_orders"]),
    }
@app.get("/api/sales/daily")
def daily_sales():
    with db() as conn:
        rows = conn.execute("""
            SELECT
                DATE(invoice_date) AS sale_date,
                COALESCE(SUM(grand_total), 0) AS sales,
                COUNT(*) AS orders
            FROM invoices
            GROUP BY DATE(invoice_date)
            ORDER BY DATE(invoice_date) DESC
            LIMIT 30
        """).fetchall()

    return [
        {
            "date": row["sale_date"],
            "sales": round(float(row["sales"]), 2),
            "orders": int(row["orders"]),
        }
        for row in rows
    ]
@app.get("/api/sales/payment-methods")
def sales_payment_methods():
    with db() as conn:
        rows = conn.execute("""
            SELECT
                payment_method,
                COUNT(*) AS orders,
                COALESCE(SUM(grand_total), 0) AS amount
            FROM invoices
            GROUP BY payment_method
            ORDER BY amount DESC
        """).fetchall()

    return [
        {
            "payment_method": row["payment_method"],
            "orders": int(row["orders"]),
            "amount": round(float(row["amount"]), 2),
        }
        for row in rows
    ]
@app.get("/api/sales/top-products")
def top_selling_products():
    with db() as conn:
        rows = conn.execute("""
            SELECT
                ii.product_id,
                ii.product_name,
                SUM(ii.quantity) AS units_sold,
                SUM(ii.quantity * ii.price) AS revenue
            FROM invoice_items ii
            JOIN invoices i
                ON i.invoice_id = ii.invoice_id
            GROUP BY ii.product_id, ii.product_name
            ORDER BY units_sold DESC
            LIMIT 10
        """).fetchall()

    return [
        {
            "product_id": row["product_id"],
            "product_name": row["product_name"],
            "units_sold": int(row["units_sold"]),
            "revenue": round(float(row["revenue"]), 2),
        }
        for row in rows
    ]
@app.get("/api/invoices/{invoice_id}")
def get_invoice(invoice_id: int):
    with db() as conn:
        invoice = conn.execute("""
            SELECT * FROM invoices WHERE invoice_id = ?
        """, (invoice_id,)).fetchone()

        if not invoice:
            raise HTTPException(
                404,
                "Invoice not found",
            )

        items = conn.execute("""
            SELECT product_id, product_name, quantity, price, total
            FROM invoice_items
            WHERE invoice_id = ?
        """, (invoice_id,)).fetchall()

    return {
        "invoice": dict(invoice),
        "items": [dict(item) for item in items],
    }


# ============================================================
# BILLING / CHECKOUT
# ============================================================

@app.post("/api/checkout", status_code=201)
def checkout(data: CheckoutInput):
    if not data.items:
        raise HTTPException(400, "Cart is empty")

    payment = data.payment_method.strip().upper()

    if payment not in {"CASH", "CARD", "UPI"}:
        raise HTTPException(
            400,
            "Payment must be Cash, Card, or UPI",
        )

    # Combine duplicate product IDs in the cart.
    quantities = {}

    for item in data.items:
        quantities[item.product_id] = (
            quantities.get(item.product_id, 0)
            + item.quantity
        )

    invoice_number = (
        "INV" + datetime.now().strftime("%Y%m%d%H%M%S%f")
    )

    invoice_date = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    try:
        with db() as conn:
            customer = conn.execute("""
                SELECT customer_id FROM customers
                WHERE customer_id = ?
            """, (data.customer_id,)).fetchone()

            if not customer:
                raise HTTPException(
                    404,
                    "Customer not found",
                )

            cart = []
            subtotal = 0.0

            for product_id, quantity in quantities.items():
                product = conn.execute("""
                    SELECT * FROM products WHERE product_id = ?
                """, (product_id,)).fetchone()

                if not product:
                    raise HTTPException(
                        404,
                        f"Product {product_id} not found",
                    )

                if product["stock"] < quantity:
                    raise HTTPException(
                        400,
                        f"Insufficient stock for {product['product_name']}",
                    )

                price = float(product["price"])
                total = round(price * quantity, 2)
                subtotal += total

                cart.append({
                    "product_id": product_id,
                    "product_name": product["product_name"],
                    "quantity": quantity,
                    "price": price,
                    "total": total,
                })

            subtotal = round(subtotal, 2)

            discount = round(subtotal * data.discount_percent / 100,2,)

            amount_after_discount = round(subtotal - discount,2,)
            gst_rate = 5.0
            tax = round(amount_after_discount * gst_rate / 100,2,)
            grand_total = round(amount_after_discount + tax,2,)

            cur = conn.execute("""
                INSERT INTO invoices (
                    invoice_number, invoice_date, customer_id,
                    payment_method, subtotal, discount, tax, grand_total
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                invoice_number,
                invoice_date,
                data.customer_id,
                payment.title(),
                subtotal,
                discount,
                tax,
                grand_total,
            ))

            invoice_id = cur.lastrowid

            for item in cart:
                conn.execute("""
                    INSERT INTO invoice_items (
                        invoice_id, product_id, product_name,
                        quantity, price, total
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    invoice_id,
                    item["product_id"],
                    item["product_name"],
                    item["quantity"],
                    item["price"],
                    item["total"],
                ))

                conn.execute("""
                    UPDATE products
                    SET stock = stock - ?
                    WHERE product_id = ?
                """, (
                    item["quantity"],
                    item["product_id"],
                ))

    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            400,
            f"Could not create invoice: {exc}",
        )

    return {
        "message": "Bill generated successfully",
        "invoice_id": invoice_id,
        "invoice_number": invoice_number,
        "customer_id": data.customer_id,
        "payment_method": payment.title(),
        "items": cart,
        "subtotal": subtotal,
        "discount": discount,
        "gst_rate": gst_rate,
        "tax": tax,
        "grand_total": grand_total,
    }


# ============================================================
# RETURNS
# ============================================================

@app.get("/api/returns")
def get_returns():
    ensure_returns_table()

    with db() as conn:
        rows = conn.execute("""
            SELECT r.return_id, i.invoice_number, r.product_id,
                   r.product_name, r.quantity, r.refund_amount,
                   r.return_date, r.reason
            FROM returns r
            JOIN invoices i ON i.invoice_id = r.invoice_id
            ORDER BY r.return_id DESC
        """).fetchall()

    return {
        "returns": [dict(row) for row in rows]
    }


@app.post("/api/returns", status_code=201)
def create_return(data: ReturnInput):
    ensure_returns_table()

    with db() as conn:
        invoice = conn.execute("""
            SELECT invoice_id FROM invoices
            WHERE invoice_number = ?
        """, (data.invoice_number,)).fetchone()

        if not invoice:
            raise HTTPException(
                404,
                "Invoice not found",
            )

        invoice_id = invoice["invoice_id"]

        purchased = conn.execute("""
            SELECT product_name, quantity, price
            FROM invoice_items
            WHERE invoice_id = ? AND product_id = ?
        """, (
            invoice_id,
            data.product_id,
        )).fetchone()

        if not purchased:
            raise HTTPException(
                400,
                "Product was not included in this invoice",
            )

        already_returned = conn.execute("""
            SELECT COALESCE(SUM(quantity), 0) AS quantity
            FROM returns
            WHERE invoice_id = ? AND product_id = ?
        """, (
            invoice_id,
            data.product_id,
        )).fetchone()["quantity"]

        if already_returned + data.quantity > purchased["quantity"]:
            raise HTTPException(
                400,
                "Return quantity exceeds the purchased quantity",
            )

        refund = round(
            float(purchased["price"]) * data.quantity,
            2,
        )

        return_date = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        conn.execute("""
            INSERT INTO returns (
                invoice_id, product_id, product_name, quantity,
                refund_amount, return_date, reason
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            invoice_id,
            data.product_id,
            purchased["product_name"],
            data.quantity,
            refund,
            return_date,
            data.reason,
        ))

        conn.execute("""
            UPDATE products
            SET stock = stock + ?
            WHERE product_id = ?
        """, (
            data.quantity,
            data.product_id,
        ))

    return {
        "message": "Return processed",
        "refund_amount": refund,
    }
# ---------------- AI DEMAND PREDICTION ----------------

@app.get("/api/ai/demand-prediction")
def demand_prediction():
    with db() as conn:
        products = conn.execute("""
            SELECT product_id, product_name
            FROM products
            ORDER BY product_name
        """).fetchall()

        predictions = []

        for product in products:
            rows = conn.execute("""
                SELECT
                    DATE(i.invoice_date) AS sale_date,
                    COALESCE(SUM(ii.quantity), 0) AS units_sold
                FROM invoices i
                JOIN invoice_items ii
                    ON ii.invoice_id = i.invoice_id
                WHERE ii.product_id = ?
                  AND DATE(i.invoice_date) >= DATE('now', '-30 days')
                GROUP BY DATE(i.invoice_date)
                ORDER BY sale_date
            """, (product["product_id"],)).fetchall()

            history = [
                {
                    "date": row["sale_date"],
                    "units_sold": int(row["units_sold"] or 0),
                }
                for row in rows
            ]

            total_units = sum(item["units_sold"] for item in history)

            if history:
                average_daily_demand = total_units / len(history)
            else:
                average_daily_demand = 0

            predicted_7_days = round(
                average_daily_demand * 7
            )

            predictions.append({
                "product_id": product["product_id"],
                "product_name": product["product_name"],
                "historical_sales": history,
                "historical_units": total_units,
                "average_daily_demand": round(
                    average_daily_demand, 2
                ),
                "prediction_period": "Next 7 days",
                "predicted_demand": predicted_7_days,
            })

    return {
        "prediction_type": "Predicted Demand",
        "prediction_period": "Next 7 days",
        "predictions": predictions,
    }

# ============================================================
# ANALYTICS
# ============================================================

@app.get("/api/analytics")
def get_analytics():
    with db() as conn:
        inventory = conn.execute("""
            SELECT COUNT(*) AS product_count,
                   COALESCE(SUM(stock), 0) AS total_stock,
                   COALESCE(SUM(price * stock), 0) AS inventory_value
            FROM products
        """).fetchone()

        sales = conn.execute("""
            SELECT COUNT(*) AS invoice_count,
                   COALESCE(SUM(grand_total), 0) AS total_sales
            FROM invoices
        """).fetchone()

        customers = conn.execute("""
            SELECT COUNT(*) AS customer_count FROM customers
        """).fetchone()

        top_products = conn.execute("""
            SELECT product_name,
                   SUM(quantity) AS units_sold,
                   SUM(total) AS sales
            FROM invoice_items
            GROUP BY product_id, product_name
            ORDER BY units_sold DESC
            LIMIT 5
        """).fetchall()

    return {
        "product_count": inventory["product_count"],
        "total_stock": inventory["total_stock"],
        "inventory_value": round(
            inventory["inventory_value"], 2
        ),
        "invoice_count": sales["invoice_count"],
        "total_sales": round(
            sales["total_sales"], 2
        ),
        "customer_count": customers["customer_count"],
        "top_products": [
            dict(row) for row in top_products
        ],
    }
# ---------------- SUPPLIERS ----------------

@app.get("/api/suppliers")
def get_suppliers():
    ensure_suppliers_table()

    with db() as conn:
        rows = conn.execute("""
            SELECT
                supplier_id,
                name,
                company,
                phone,
                email,
                address,
                created_at
            FROM suppliers
            ORDER BY supplier_id DESC
        """).fetchall()

    return {
        "suppliers": [dict(row) for row in rows]
    }


@app.post("/api/suppliers", status_code=201)
def create_supplier(data: SupplierInput):
    ensure_suppliers_table()

    with db() as conn:
        cursor = conn.execute("""
            INSERT INTO suppliers (
                name,
                company,
                phone,
                email,
                address
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            data.name,
            data.company,
            data.phone,
            data.email,
            data.address,
        ))

        supplier_id = cursor.lastrowid

    return {
        "message": "Supplier created successfully",
        "supplier_id": supplier_id,
    }
@app.put("/api/suppliers/{supplier_id}")
def update_supplier(supplier_id: int, data: SupplierInput):
    ensure_suppliers_table()

    with db() as conn:
        existing = conn.execute(
            "SELECT supplier_id FROM suppliers WHERE supplier_id = ?",
            (supplier_id,),
        ).fetchone()

        if not existing:
            raise HTTPException(
                status_code=404,
                detail="Supplier not found",
            )

        conn.execute("""
            UPDATE suppliers
            SET
                name = ?,
                company = ?,
                phone = ?,
                email = ?,
                address = ?
            WHERE supplier_id = ?
        """, (
            data.name,
            data.company,
            data.phone,
            data.email,
            data.address,
            supplier_id,
        ))

    return {
        "message": "Supplier updated successfully",
        "supplier_id": supplier_id,
    }
@app.delete("/api/suppliers/{supplier_id}")
def delete_supplier(supplier_id: int):
    ensure_suppliers_table()

    with db() as conn:
        existing = conn.execute(
            "SELECT supplier_id FROM suppliers WHERE supplier_id = ?",
            (supplier_id,),
        ).fetchone()

        if not existing:
            raise HTTPException(
                status_code=404,
                detail="Supplier not found",
            )

        conn.execute(
            "DELETE FROM suppliers WHERE supplier_id = ?",
            (supplier_id,),
        )

    return {
        "message": "Supplier deleted successfully",
        "supplier_id": supplier_id,
    }
@app.get("/api/supplier-products")
def get_supplier_products():
    ensure_supplier_products_table()

    with db() as conn:
        rows = conn.execute("""
            SELECT
                sp.supplier_product_id,
                sp.supplier_id,
                s.name AS supplier_name,
                sp.product_id,
                p.product_name,
                p.category,
                sp.purchase_price,
                sp.created_at
            FROM supplier_products sp
            JOIN suppliers s
                ON s.supplier_id = sp.supplier_id
            JOIN products p
                ON p.product_id = sp.product_id
            ORDER BY sp.supplier_product_id DESC
        """).fetchall()

    return {
        "supplier_products": [dict(row) for row in rows]
    }
@app.post("/api/supplier-products", status_code=201)
def create_supplier_product(data: SupplierProductInput):
    ensure_supplier_products_table()

    with db() as conn:
        supplier = conn.execute(
            "SELECT supplier_id FROM suppliers WHERE supplier_id = ?",
            (data.supplier_id,),
        ).fetchone()

        if not supplier:
            raise HTTPException(
                status_code=404,
                detail="Supplier not found",
            )

        product = conn.execute(
            "SELECT product_id FROM products WHERE product_id = ?",
            (data.product_id,),
        ).fetchone()

        if not product:
            raise HTTPException(
                status_code=404,
                detail="Product not found",
            )

        existing = conn.execute("""
            SELECT supplier_product_id
            FROM supplier_products
            WHERE supplier_id = ?
              AND product_id = ?
        """, (
            data.supplier_id,
            data.product_id,
        )).fetchone()

        if existing:
            raise HTTPException(
                status_code=409,
                detail="This product is already assigned to this supplier",
            )

        cursor = conn.execute("""
            INSERT INTO supplier_products (
                supplier_id,
                product_id,
                purchase_price
            )
            VALUES (?, ?, ?)
        """, (
            data.supplier_id,
            data.product_id,
            data.purchase_price,
        ))

        supplier_product_id = cursor.lastrowid

    return {
        "message": "Product assigned to supplier successfully",
        "supplier_product_id": supplier_product_id,
    }
@app.delete("/api/supplier-products/{supplier_product_id}")
def delete_supplier_product(supplier_product_id: int):
    ensure_supplier_products_table()

    with db() as conn:
        cursor = conn.execute(
            """
            DELETE FROM supplier_products
            WHERE supplier_product_id = ?
            """,
            (supplier_product_id,),
        )

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Supplier product assignment not found",
            )

    return {
        "message": "Product removed from supplier",
        "supplier_product_id": supplier_product_id,
    }
@app.get("/api/reorders")
def get_reorders():
    ensure_reorders_table()

    with db() as conn:
        rows = conn.execute("""
            SELECT
                r.reorder_id,
                r.product_id,
                p.product_name,
                p.category,
                p.stock,
                r.supplier_id,
                s.name AS supplier_name,
                r.suggested_quantity,
                r.purchase_price,
                r.status,
                r.created_at
            FROM reorders r
            JOIN products p
                ON p.product_id = r.product_id
            LEFT JOIN suppliers s
                ON s.supplier_id = r.supplier_id
            ORDER BY r.reorder_id DESC
        """).fetchall()

    return {"reorders": [dict(row) for row in rows]}

@app.post("/api/reorders/generate")
def generate_reorders():
    ensure_reorders_table()
    ensure_supplier_products_table()

    LOW_STOCK_LIMIT = 10
    REORDER_QUANTITY = 20

    with db() as conn:
        products = conn.execute("""
            SELECT
                product_id,
                product_name,
                stock
            FROM products
            WHERE stock <= ?
            ORDER BY stock ASC
        """, (LOW_STOCK_LIMIT,)).fetchall()

        created = []

        for product in products:
            # Find the supplier assigned to this product
            supplier = conn.execute("""
                SELECT
                    sp.supplier_id,
                    sp.purchase_price
                FROM supplier_products sp
                WHERE sp.product_id = ?
                ORDER BY sp.supplier_product_id
                LIMIT 1
            """, (product["product_id"],)).fetchone()

            supplier_id = supplier["supplier_id"] if supplier else None
            purchase_price = (
                supplier["purchase_price"]
                if supplier
                else None
            )

            # Don't create duplicate pending recommendations
            existing = conn.execute("""
                SELECT reorder_id
                FROM reorders
                WHERE product_id = ?
                  AND status = 'Pending'
            """, (product["product_id"],)).fetchone()

            if existing:
                continue

            cursor = conn.execute("""
                INSERT INTO reorders (
                    product_id,
                    supplier_id,
                    suggested_quantity,
                    purchase_price,
                    status
                )
                VALUES (?, ?, ?, ?, 'Pending')
            """, (
                product["product_id"],
                supplier_id,
                REORDER_QUANTITY,
                purchase_price,
            ))

            created.append({
                "reorder_id": cursor.lastrowid,
                "product_id": product["product_id"],
                "product_name": product["product_name"],
                "current_stock": product["stock"],
                "suggested_quantity": REORDER_QUANTITY,
                "supplier_id": supplier_id,
            })

    return {
        "message": "Reorder recommendations generated",
        "created": created,
        "count": len(created),
    }
@app.put("/api/reorders/{reorder_id}/approve")
def approve_reorder(reorder_id: int):
    ensure_reorders_table()

    with db() as conn:
        existing = conn.execute("""
            SELECT reorder_id, status
            FROM reorders
            WHERE reorder_id = ?
        """, (reorder_id,)).fetchone()

        if not existing:
            raise HTTPException(
                status_code=404,
                detail="Reorder recommendation not found",
            )

        if existing["status"] == "Approved":
            return {
                "message": "Reorder is already approved",
                "reorder_id": reorder_id,
            }

        conn.execute("""
            UPDATE reorders
            SET status = 'Approved'
            WHERE reorder_id = ?
        """, (reorder_id,))

    return {
        "message": "Reorder approved successfully",
        "reorder_id": reorder_id,
        "status": "Approved",
    }
@app.get("/api/ai/product-recommendations")
def get_product_recommendations():
    with db() as conn:
        rows = conn.execute("""
            SELECT
                p1.product_id AS product_id,
                p1.product_name AS product_name,
                p2.product_id AS recommended_product_id,
                p2.product_name AS recommended_product_name,
                COUNT(*) AS purchase_count
            FROM invoice_items i1
            JOIN invoice_items i2
                ON i1.invoice_id = i2.invoice_id
                AND i1.product_id != i2.product_id
            JOIN products p1
                ON p1.product_id = i1.product_id
            JOIN products p2
                ON p2.product_id = i2.product_id
            GROUP BY
                p1.product_id,
                p2.product_id
            ORDER BY purchase_count DESC
            LIMIT 20
        """).fetchall()

    return {
        "recommendations": [dict(row) for row in rows]
    }
@app.get("/api/ai/waste-prediction")
def get_waste_prediction():
    with db() as conn:
        rows = conn.execute("""
            SELECT
                p.product_id,
                p.product_name,
                p.stock,
                COALESCE(SUM(ii.quantity), 0) AS units_sold
            FROM products p
            LEFT JOIN invoice_items ii
                ON p.product_id = ii.product_id
            GROUP BY
                p.product_id,
                p.product_name,
                p.stock
            ORDER BY p.product_id
        """).fetchall()

    predictions = []

    for row in rows:
        stock = int(row["stock"] or 0)
        units_sold = int(row["units_sold"] or 0)

        if units_sold == 0:
            daily_sales = 0
            days_to_sell = None
            risk = "High"
        else:
            daily_sales = units_sold / 30
            days_to_sell = round(stock / daily_sales, 1) if daily_sales > 0 else None

            if days_to_sell is not None and days_to_sell > 30:
                risk = "High"
            elif days_to_sell is not None and days_to_sell > 14:
                risk = "Medium"
            else:
                risk = "Low"

        predictions.append({
            "product_id": row["product_id"],
            "product_name": row["product_name"],
            "current_stock": stock,
            "units_sold": units_sold,
            "estimated_days_to_sell": days_to_sell,
            "waste_risk": risk
        })

    return {"predictions": predictions}
@app.get("/api/ai/customer-segmentation")
def get_customer_segmentation():
    with db() as conn:
        customers = conn.execute("""
            SELECT customer_id, name
            FROM customers
            ORDER BY name
        """).fetchall()

        segments = []

        for customer in customers:
            stats = conn.execute("""
                SELECT
                    COUNT(*) AS total_orders,
                    COALESCE(SUM(grand_total), 0) AS total_spent
                FROM invoices
                WHERE customer_id = ?
            """, (customer["customer_id"],)).fetchone()

            orders = int(stats["total_orders"] or 0)
            spent = float(stats["total_spent"] or 0)

            if spent >= 5000 or orders >= 10:
                segment = "High Value"
            elif spent >= 2000 or orders >= 5:
                segment = "Regular"
            elif orders >= 1:
                segment = "Occasional"
            else:
                segment = "Inactive"

            segments.append({
                "customer_id": customer["customer_id"],
                "customer_name": customer["name"],
                "total_orders": orders,
                "total_spent": round(spent, 2),
                "segment": segment
            })

    return {"segments": segments}

# ============================================================
# AI SHOPKEEPER ASSISTANT (DATABASE-POWERED, NO EXTERNAL API)
# ============================================================

class ShopkeeperQuestion(BaseModel):
    question: str = Field(min_length=2, max_length=500)


@app.post("/api/ai/shopkeeper-assistant")
def shopkeeper_assistant(data: ShopkeeperQuestion):
    """Answer supported retail questions using live SQLite records only."""
    question = " ".join(data.question.lower().strip().split())
    today = datetime.now().strftime("%Y-%m-%d")
    month_start = datetime.now().strftime("%Y-%m-01")

    with db() as conn:
        # Today's revenue and number of invoices.
        if any(term in question for term in ("today", "this day", "आज")) and any(
            term in question for term in ("sale", "sales", "revenue", "earning", "income", "order", "invoice")
        ):
            row = conn.execute("""
                SELECT COUNT(*) AS orders,
                       COALESCE(SUM(grand_total), 0) AS revenue
                FROM invoices
                WHERE DATE(invoice_date) = ?
            """, (today,)).fetchone()
            revenue = round(float(row["revenue"] or 0), 2)
            orders = int(row["orders"] or 0)
            return {
                "intent": "today_summary",
                "answer": f"Today's recorded sales are ₹{revenue:,.2f} from {orders} invoice(s).",
                "data": {"date": today, "sales": revenue, "orders": orders},
                "source": "invoices table",
            }

        # Current month's revenue.
        if any(term in question for term in ("month", "monthly", "this month")) and any(
            term in question for term in ("sale", "sales", "revenue", "earning", "income", "order", "invoice")
        ):
            row = conn.execute("""
                SELECT COUNT(*) AS orders,
                       COALESCE(SUM(grand_total), 0) AS revenue
                FROM invoices
                WHERE DATE(invoice_date) >= ?
                  AND DATE(invoice_date) <= ?
            """, (month_start, today)).fetchone()
            revenue = round(float(row["revenue"] or 0), 2)
            orders = int(row["orders"] or 0)
            return {
                "intent": "month_summary",
                "answer": f"This month's recorded sales are ₹{revenue:,.2f} from {orders} invoice(s), from {month_start} to {today}.",
                "data": {"from": month_start, "to": today, "sales": revenue, "orders": orders},
                "source": "invoices table",
            }

        # Low stock / out-of-stock products.
        if any(term in question for term in ("low stock", "running low", "out of stock", "stock running", "reorder")):
            rows = conn.execute("""
                SELECT product_id, product_name, stock, price
                FROM products
                WHERE stock <= 10
                ORDER BY stock ASC, product_name ASC
                LIMIT 20
            """).fetchall()
            items = [dict(row) for row in rows]
            if items:
                summary = "; ".join(f"{item['product_name']}: {item['stock']} unit(s)" for item in items[:8])
                answer = f"I found {len(items)} product(s) with 10 or fewer units in stock: {summary}."
            else:
                answer = "There are currently no products at or below the low-stock threshold of 10 units."
            return {
                "intent": "low_stock",
                "answer": answer,
                "data": items,
                "source": "products table; low-stock threshold is 10 units",
            }

        # Top customers by total billed amount.
        if "customer" in question and any(term in question for term in ("top", "best", "highest", "most", "spent", "spend")):
            rows = conn.execute("""
                SELECT c.customer_id, c.name,
                       COUNT(i.invoice_id) AS total_orders,
                       COALESCE(SUM(i.grand_total), 0) AS total_spent
                FROM customers c
                JOIN invoices i ON i.customer_id = c.customer_id
                GROUP BY c.customer_id, c.name
                ORDER BY total_spent DESC
                LIMIT 5
            """).fetchall()
            items = [dict(row) for row in rows]
            for item in items:
                item["total_spent"] = round(float(item["total_spent"] or 0), 2)
            if items:
                first = items[0]
                answer = f"Your highest-spending customer is {first['name']} with ₹{first['total_spent']:,.2f} across {first['total_orders']} invoice(s). Here are the top {len(items)} customers."
            else:
                answer = "There are no customer invoices recorded yet."
            return {"intent": "top_customers", "answer": answer, "data": items, "source": "customers and invoices tables"}

        # Product ranked by revenue.
        if any(term in question for term in ("highest revenue", "most revenue", "revenue product", "earned the most", "generated the most")):
            rows = conn.execute("""
                SELECT product_id, product_name,
                       COALESCE(SUM(quantity), 0) AS units_sold,
                       COALESCE(SUM(total), 0) AS revenue
                FROM invoice_items
                GROUP BY product_id, product_name
                ORDER BY revenue DESC
                LIMIT 5
            """).fetchall()
            items = [dict(row) for row in rows]
            for item in items:
                item["revenue"] = round(float(item["revenue"] or 0), 2)
            if items:
                first = items[0]
                answer = f"{first['product_name']} generated the highest recorded product revenue: ₹{first['revenue']:,.2f} from {first['units_sold']} unit(s). Here are the top {len(items)} products by revenue."
            else:
                answer = "There are no product sales recorded yet."
            return {"intent": "top_products_by_revenue", "answer": answer, "data": items, "source": "invoice_items table"}

        # Top-selling products by units.
        if any(term in question for term in ("top product", "top products", "best selling", "best-selling", "most sold", "selling the most", "top selling")):
            rows = conn.execute("""
                SELECT product_id, product_name,
                       COALESCE(SUM(quantity), 0) AS units_sold,
                       COALESCE(SUM(total), 0) AS revenue
                FROM invoice_items
                GROUP BY product_id, product_name
                ORDER BY units_sold DESC
                LIMIT 5
            """).fetchall()
            items = [dict(row) for row in rows]
            for item in items:
                item["revenue"] = round(float(item["revenue"] or 0), 2)
            if items:
                first = items[0]
                answer = f"{first['product_name']} is your best-selling product with {first['units_sold']} unit(s) sold. Here are the top {len(items)} products by units sold."
            else:
                answer = "There are no product sales recorded yet."
            return {"intent": "top_products_by_units", "answer": answer, "data": items, "source": "invoice_items table"}

        # Total registered stock.
        if any(term in question for term in ("total stock", "stock available", "how much stock", "inventory quantity")):
            row = conn.execute("""
                SELECT COUNT(*) AS products,
                       COALESCE(SUM(stock), 0) AS units
                FROM products
            """).fetchone()
            return {
                "intent": "total_stock",
                "answer": f"Your catalogue contains {int(row['products'] or 0)} products with {int(row['units'] or 0)} total unit(s) currently in stock.",
                "data": {"products": int(row["products"] or 0), "total_units": int(row["units"] or 0)},
                "source": "products table",
            }

    return {
        "intent": "unsupported",
        "answer": "I can answer questions about today's sales, this month's revenue, best-selling products, products with low stock, top customers and total stock. Please try one of those questions.",
        "data": [],
        "source": "No database query was run for this question",
    }


# ============================================================
# HANDWRITTEN GROCERY LIST SCANNER (OCR)
# ============================================================

_OCR_READER = None


def get_grocery_ocr_reader():
    """Load EasyOCR once, on the first scan request."""
    global _OCR_READER
    if _OCR_READER is None:
        try:
            import easyocr
        except ImportError as exc:
            raise HTTPException(
                status_code=503,
                detail=(
                    "OCR is not installed. Run: "
                    "pip install easyocr pillow python-multipart"
                ),
            ) from exc
        _OCR_READER = easyocr.Reader(["en"], gpu=False)
    return _OCR_READER


def normalize_grocery_text(value: str) -> str:
    value = value.lower().replace("&", " and ")
    value = re.sub(r"[^a-z0-9 ]+", " ", value)
    return " ".join(value.split())


def group_ocr_detections(detections):
    """Combine EasyOCR word/character boxes into complete visual lines."""
    words = []
    for box, text, confidence in detections:
        text = str(text).strip()
        if not text:
            continue
        xs = [float(point[0]) for point in box]
        ys = [float(point[1]) for point in box]
        words.append({
            "text": text,
            "x": min(xs),
            "y": (min(ys) + max(ys)) / 2,
            "height": max(1.0, max(ys) - min(ys)),
        })

    words.sort(key=lambda item: (item["y"], item["x"]))
    groups = []
    for word in words:
        best_group = None
        best_distance = None
        for group in groups:
            avg_y = sum(item["y"] for item in group) / len(group)
            avg_h = sum(item["height"] for item in group) / len(group)
            distance = abs(word["y"] - avg_y)
            if distance <= max(12.0, 0.65 * max(avg_h, word["height"])):
                if best_distance is None or distance < best_distance:
                    best_group, best_distance = group, distance
        if best_group is None:
            groups.append([word])
        else:
            best_group.append(word)

    lines = []
    for group in groups:
        group.sort(key=lambda item: item["x"])
        line = " ".join(item["text"] for item in group)
        line = re.sub(r"\s+", " ", line).strip()
        if line:
            lines.append(line)
    return lines


def extract_grocery_quantity(line: str):
    """
    Parse common list formats.
    Examples: 'Milk - 2 packets - 1 litre', 'Oil - 2 litre',
    'Sugar - 1kg', 'Tea powder - 250 gram', 'Bread - 2 packets'.
    """
    text = normalize_grocery_text(line)

    # Prefer explicit packet/piece counts, which are the billable quantity.
    packet_match = re.search(
        r"\b(\d+)\s*(?:pack|packet|packets|pcs|pieces)\b", text
    )
    if packet_match:
        quantity = int(packet_match.group(1))
    else:
        # A litre amount is treated as the requested bill quantity.
        litre_match = re.search(r"\b(\d+)\s*(?:l|ltr|litre|litres)\b", text)
        leading = re.match(r"^\s*(\d+)\s*(?:x\s*)?(.+)$", text)
        quantity = int(litre_match.group(1)) if litre_match else 1
        if leading and not re.search(
            r"\b(kg|kgs|g|gm|gram|grams|l|ltr|litre|litres|ml)\b",
            leading.group(2),
        ):
            quantity = int(leading.group(1))

    # Remove numbers and measurement/packaging words, leaving product words.
    product_text = re.sub(
        r"\b\d+(?:\.\d+)?\s*(?:kg|kgs|g|gm|gram|grams|l|ltr|litre|litres|ml)?\b",
        " ", text
    )
    product_text = re.sub(
        r"\b(kg|kgs|g|gm|gram|grams|l|ltr|litre|litres|ml|"
        r"pack|packet|packets|pcs|piece|pieces|x)\b",
        " ", product_text
    )
    product_text = re.sub(r"\b\d+\b", " ", product_text)
    return max(1, quantity), normalize_grocery_text(product_text)


def match_grocery_product(text: str, products):
    """
    Match OCR text against catalogue names, allowing small handwriting/OCR
    errors such as 'mflk' -> 'milk' and 'rowder' -> 'powder'.
    """
    if not text:
        return None, 0.0

    aliases = {
        "atta": "wheat flour",
        "maida": "flour",
        "doodh": "milk",
        "chai": "tea",
        "chai powder": "tea powder",
        "coffee powder": "coffee",
        "oil": "cooking oil",
        "sunflower oil": "cooking oil",
        "biscuit": "biscuits",
    }
    candidate_text = normalize_grocery_text(text)
    candidate_text = aliases.get(candidate_text, candidate_text)
    candidate_words = [w for w in candidate_text.split() if len(w) >= 3]

    if not candidate_words:
        return None, 0.0

    best_product = None
    best_score = 0.0

    for product in products:
        name = normalize_grocery_text(product["product_name"])
        name_words = name.split()
        if not name_words:
            continue

        # Compare the full phrase as well as individual OCR words. Word-level
        # matching handles extra OCR noise such as packet sizes and punctuation.
        phrase_score = SequenceMatcher(None, candidate_text, name).ratio()
        token_scores = [
            max(SequenceMatcher(None, word, target).ratio() for target in name_words)
            for word in candidate_words
        ]
        strongest_token = max(token_scores, default=0.0)
        exact_word_hits = sum(
            1 for word in candidate_words if word in name_words
        )
        coverage = exact_word_hits / max(1, len(name_words))

        score = max(
            phrase_score,
            strongest_token,
            min(1.0, coverage + 0.15 * strongest_token),
        )

        # Exact product-name word is strong evidence, even if OCR added noise.
        if any(word in name_words for word in candidate_words):
            score = max(score, 0.82)

        if score > best_score:
            best_score = score
            best_product = product

    # Keep a conservative threshold to avoid adding unrelated products.
    if best_score < 0.64:
        return None, round(best_score, 2)

    return best_product, round(min(best_score, 0.99), 2)


@app.post("/api/ai/grocery-list/scan")
async def scan_handwritten_grocery_list(image: UploadFile = File(...)):
    """Read a grocery-list image and match complete extracted lines to products."""
    allowed_types = {"image/jpeg", "image/png", "image/webp"}
    if image.content_type not in allowed_types:
        raise HTTPException(
            status_code=415,
            detail="Please upload a JPG, PNG, or WEBP image.",
        )

    contents = await image.read()
    if not contents:
        raise HTTPException(status_code=400, detail="The uploaded image is empty.")
    if len(contents) > 8 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Image size must be 8 MB or less.")

    try:
        from PIL import Image, ImageEnhance, ImageOps
        import numpy as np

        pil_image = Image.open(io.BytesIO(contents))
        pil_image = ImageOps.exif_transpose(pil_image).convert("L")
        pil_image = ImageOps.autocontrast(pil_image)
        pil_image = ImageEnhance.Contrast(pil_image).enhance(1.6)
        pil_image = ImageEnhance.Sharpness(pil_image).enhance(2.0)
        # Upscale small photos so handwriting occupies more pixels.
        if pil_image.width < 1400:
            scale = 1400 / pil_image.width
            pil_image = pil_image.resize(
                (1400, int(pil_image.height * scale))
            )
        image_array = np.array(pil_image.convert("RGB"))
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail="Could not read this image. Try a clear JPG or PNG photo.",
        ) from exc

    reader = get_grocery_ocr_reader()
    try:
        # paragraph=False is important: preserve boxes, then group them by row.
        detections = reader.readtext(
            image_array, detail=1, paragraph=False, decoder="beamsearch"
        )
        lines = group_ocr_detections(detections)
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"OCR could not process the image: {exc}",
        ) from exc

    raw_text = "\n".join(lines)

    with db() as conn:
        rows = conn.execute("""
            SELECT product_id, product_name, category, price, stock
            FROM products
            ORDER BY product_name
        """).fetchall()
    products = [dict(row) for row in rows]

    matched_items = []
    unmatched_lines = []
    # Ignore rows that contain no letters; they are usually OCR noise.
    for line in lines:
        if not re.search(r"[a-zA-Z]", line):
            continue

        quantity, product_text = extract_grocery_quantity(line)
        product, confidence = match_grocery_product(product_text, products)
        if product:
            matched_items.append({
                "product_id": product["product_id"],
                "product_name": product["product_name"],
                "recognized_text": line,
                "quantity": quantity,
                "price": float(product["price"]),
                "stock": int(product["stock"]),
                "confidence": confidence,
                "in_stock": int(product["stock"]) >= quantity,
            })
        else:
            unmatched_lines.append({
                "text": line,
                "suggested_quantity": quantity,
            })

    return {
        "message": "Grocery list scanned. Please verify every item before adding it to the bill.",
        "raw_text": raw_text,
        "items": matched_items,
        "unmatched_lines": unmatched_lines,
        "review_required": True,
    }
