import sqlite3
from datetime import datetime
import os

DB = "billing.db"


# ============================================================
# DATABASE
# ============================================================

def connect():
    return sqlite3.connect(DB)


# ============================================================
# CUSTOMER
# ============================================================

def add_customer():

    print("\nADD CUSTOMER")
    print("-" * 40)

    name = input("Name  : ").strip()
    phone = input("Phone : ").strip()
    email = input("Email : ").strip()

    if not name or not phone:
        print("Name and phone are required.")
        return

    con = connect()
    cur = con.cursor()

    cur.execute(
        "SELECT customer_id FROM customers WHERE phone = ?",
        (phone,)
    )

    existing = cur.fetchone()

    if existing:
        print("Customer already exists.")
        print("Customer ID:", existing[0])
        con.close()
        return

    cur.execute(
        "SELECT customer_id FROM customers "
        "ORDER BY customer_id DESC LIMIT 1"
    )

    last = cur.fetchone()

    if last:
        number = int(last[0].replace("CUST", "")) + 1
    else:
        number = 1001

    customer_id = f"CUST{number}"

    cur.execute("""
        INSERT INTO customers
        (customer_id, name, phone, email, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        customer_id,
        name,
        phone,
        email,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    con.commit()
    con.close()

    print("\nCustomer added successfully!")
    print("Customer ID:", customer_id)


def find_customer(customer_id):

    con = connect()
    cur = con.cursor()

    cur.execute("""
        SELECT customer_id, name, phone, email
        FROM customers
        WHERE customer_id = ?
    """, (customer_id,))

    customer = cur.fetchone()

    con.close()

    return customer


# ============================================================
# PRODUCTS
# ============================================================

def view_products():

    con = connect()
    cur = con.cursor()

    cur.execute("""
        SELECT product_id, product_name,
               category, price, stock
        FROM products
        ORDER BY product_id
    """)

    products = cur.fetchall()

    con.close()

    print("\n")
    print("=" * 70)
    print("                         PRODUCTS")
    print("=" * 70)

    print(
        f"{'ID':<10}"
        f"{'PRODUCT':<20}"
        f"{'CATEGORY':<18}"
        f"{'PRICE':<12}"
        f"{'STOCK':<10}"
    )

    print("-" * 70)

    for p in products:

        print(
            f"{p[0]:<10}"
            f"{p[1]:<20}"
            f"{p[2]:<18}"
            f"₹{p[3]:<11.2f}"
            f"{p[4]:<10}"
        )

    print("=" * 70)


def get_product(product_id):

    con = connect()
    cur = con.cursor()

    cur.execute("""
        SELECT product_id, product_name, price, stock
        FROM products
        WHERE product_id = ?
    """, (product_id,))

    product = cur.fetchone()

    con.close()

    return product


# ============================================================
# CART
# ============================================================

def add_to_cart(cart):

    try:
        product_id = int(input("Product ID: "))
        quantity = int(input("Quantity: "))
    except ValueError:
        print("Please enter numbers only.")
        return

    product = get_product(product_id)

    if not product:
        print("Product not found.")
        return

    if quantity <= 0:
        print("Quantity must be greater than zero.")
        return

    current_quantity = 0

    if product_id in cart:
        current_quantity = cart[product_id]["quantity"]

    if current_quantity + quantity > product[3]:
        print("Not enough stock.")
        print("Available stock:", product[3])
        return

    cart[product_id] = {
        "name": product[1],
        "price": product[2],
        "quantity": current_quantity + quantity
    }

    print("Product added to cart.")


def view_cart(cart):

    if not cart:
        print("\nCart is empty.")
        return

    print("\n")
    print("=" * 70)
    print("                         SHOPPING CART")
    print("=" * 70)

    total = 0

    for product_id, product in cart.items():

        amount = product["price"] * product["quantity"]

        total += amount

        print(
            f"{product_id} | "
            f"{product['name']} | "
            f"Qty: {product['quantity']} | "
            f"₹{amount:.2f}"
        )

    print("-" * 70)
    print(f"CART TOTAL : ₹{total:.2f}")
    print("=" * 70)


def remove_quantity(cart):

    if not cart:
        print("Cart is empty.")
        return

    view_cart(cart)

    try:
        product_id = int(
            input("Product ID to remove: ")
        )

        quantity = int(
            input("Quantity to remove: ")
        )
    except ValueError:
        print("Please enter numbers only.")
        return

    if product_id not in cart:
        print("Product is not in cart.")
        return

    if quantity <= 0:
        print("Invalid quantity.")
        return

    current = cart[product_id]["quantity"]

    if quantity >= current:

        del cart[product_id]

    else:

        cart[product_id]["quantity"] -= quantity

    print("Cart updated.")


def clear_cart(cart):

    cart.clear()

    print("Cart cleared.")


# ============================================================
# DISCOUNT
# ============================================================

def get_discount(subtotal):

    print("\nDISCOUNT")
    print("-" * 30)

    print("1. No Discount")
    print("2. 10% Discount")
    print("3. 20% Discount")
    print("4. Custom Discount")

    choice = input("Choose: ").strip()

    if choice == "1":
        return 0

    if choice == "2":
        return subtotal * 0.10

    if choice == "3":
        return subtotal * 0.20

    if choice == "4":

        try:
            percentage = float(
                input("Enter discount percentage: ")
            )
        except ValueError:
            print("Invalid percentage.")
            return 0

        if percentage < 0 or percentage > 100:
            print("Discount must be between 0 and 100.")
            return 0

        return subtotal * percentage / 100

    print("Invalid choice. No discount applied.")

    return 0


# ============================================================
# CHECKOUT
# ============================================================

def checkout(cart):

    if not cart:
        print("Cart is empty.")
        return

    view_cart(cart)

    customer_id = input(
        "\nEnter Customer ID: "
    ).strip().upper()

    customer = find_customer(customer_id)

    if not customer:

        print("Customer not found.")

        print(
            "Please add the customer first."
        )

        return

    subtotal = 0

    for product in cart.values():

        subtotal += (
            product["price"]
            * product["quantity"]
        )

    discount = get_discount(subtotal)

    grand_total = subtotal - discount

    print("\n")
    print("=" * 50)
    print("                    BILL")
    print("=" * 50)

    print(f"Customer : {customer[1]}")
    print(f"Subtotal : ₹{subtotal:.2f}")
    print(f"Discount : ₹{discount:.2f}")
    print(f"TOTAL    : ₹{grand_total:.2f}")

    print("=" * 50)

    print("\nPAYMENT METHOD")
    print("1. Cash")
    print("2. Card")
    print("3. UPI")

    payment_choice = input(
        "Choose payment: "
    ).strip()

    payment_methods = {
        "1": "Cash",
        "2": "Card",
        "3": "UPI"
    }

    payment_method = payment_methods.get(
        payment_choice
    )

    if not payment_method:

        print("Invalid payment method.")
        return

    invoice_number = (
        "INV"
        + datetime.now().strftime(
            "%Y%m%d%H%M%S%f"
        )
    )

    invoice_date = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    con = connect()
    cur = con.cursor()

    try:

        # ----------------------------------------------------
        # SAVE INVOICE
        # ----------------------------------------------------

        cur.execute("""
            INSERT INTO invoices
            (
                invoice_number,
                invoice_date,
                customer_id,
                payment_method,
                subtotal,
                discount,
                tax,
                grand_total
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            invoice_number,
            invoice_date,
            customer_id,
            payment_method,
            subtotal,
            discount,
            0,
            grand_total
        ))

        invoice_id = cur.lastrowid

        # ----------------------------------------------------
        # SAVE ITEMS AND UPDATE STOCK
        # ----------------------------------------------------

        for product_id, product in cart.items():

            amount = (
                product["price"]
                * product["quantity"]
            )

            cur.execute("""
                INSERT INTO invoice_items
                (
                    invoice_id,
                    product_id,
                    product_name,
                    quantity,
                    price,
                    total
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                invoice_id,
                product_id,
                product["name"],
                product["quantity"],
                product["price"],
                amount
            ))

            cur.execute("""
                UPDATE products
                SET stock = stock - ?
                WHERE product_id = ?
            """, (
                product["quantity"],
                product_id
            ))

        con.commit()

    except Exception as error:

        con.rollback()
        con.close()

        print("Error while generating bill:")
        print(error)

        return

    con.close()

    # ========================================================
    # SAVE TEXT INVOICE
    # ========================================================

    os.makedirs("invoices", exist_ok=True)

    filename = (
        "invoices/"
        + invoice_number
        + ".txt"
    )

    with open(filename, "w", encoding="utf-8") as file:

        file.write(
            "SMART RETAIL BILLING\n"
        )

        file.write("=" * 45 + "\n")

        file.write(
            "Invoice : "
            + invoice_number
            + "\n"
        )

        file.write(
            "Date    : "
            + invoice_date
            + "\n"
        )

        file.write(
            "Customer: "
            + customer[1]
            + "\n"
        )

        file.write(
            "Payment : "
            + payment_method
            + "\n"
        )

        file.write("-" * 45 + "\n")

        # Products
        for product in cart.values():

            amount = (
                product["price"]
                * product["quantity"]
            )

            line = (
                product["name"]
                + " x "
                + str(product["quantity"])
                + " = ₹"
                + f"{amount:.2f}"
                + "\n"
            )

            file.write(line)

        file.write("-" * 45 + "\n")

        file.write(
            f"Subtotal : ₹{subtotal:.2f}\n"
        )

        file.write(
            f"Discount : ₹{discount:.2f}\n"
        )

        file.write(
            f"TOTAL    : ₹{grand_total:.2f}\n"
        )

        file.write("=" * 45 + "\n")

    # ========================================================
    # SUCCESS
    # ========================================================

    print("\n")
    print("=" * 60)
    print("                    BILL GENERATED")
    print("=" * 60)

    print("Invoice Number :", invoice_number)
    print("Customer       :", customer[1])
    print("Payment        :", payment_method)
    print(f"Subtotal       : ₹{subtotal:.2f}")
    print(f"Discount       : ₹{discount:.2f}")
    print(f"Grand Total    : ₹{grand_total:.2f}")

    print()
    print("Invoice saved:")
    print(filename)

    print("=" * 60)

    cart.clear()


# ============================================================
# MAIN MENU
# ============================================================

def main():

    cart = {}

    while True:

        print("\n")
        print("=" * 55)
        print("                 SMART RETAIL BILLING")
        print("=" * 55)

        print("1. Add Customer")
        print("2. View Products")
        print("3. Add Product to Cart")
        print("4. View Cart")
        print("5. Remove Quantity")
        print("6. Clear Cart")
        print("7. Checkout")
        print("8. Exit")

        print("=" * 55)

        choice = input(
            "Enter your choice: "
        ).strip()

        if choice == "1":

            add_customer()

        elif choice == "2":

            view_products()

        elif choice == "3":

            add_to_cart(cart)

        elif choice == "4":

            view_cart(cart)

        elif choice == "5":

            remove_quantity(cart)

        elif choice == "6":

            clear_cart(cart)

        elif choice == "7":

            checkout(cart)

        elif choice == "8":

            print("Thank you!")

            break

        else:

            print(
                "Invalid choice. "
                "Please select 1-8."
            )

if __name__ == "__main__":
    main()