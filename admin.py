import sqlite3
DATABASE = "billing.db"
def login():
    print()
    print("=" * 50)
    print("                 ADMIN LOGIN")
    print("=" * 50)
    username = input("Username: ").strip()
    password = input("Password: ").strip()
    if username == "admin" and password == "admin123":
        print("\nLogin successful!")
        return True
    print("\nInvalid username or password.")
    return False
def view_inventory():
    con = sqlite3.connect(DATABASE)
    cur = con.cursor()
    cur.execute("""
        SELECT product_id,
               product_name,
               category,
               price,
               stock
        FROM products
        ORDER BY product_id
    """)
    products = cur.fetchall()
    con.close()
    print()
    print("=" * 70)
    print("    INVENTORY")
    print("=" * 70)
    for product in products:
        print(
            f"ID: {product[0]} | "
            f"{product[1]} | "
            f"{product[2]} | "
            f"₹{product[3]:.2f} | "
            f"Stock: {product[4]}"
        )
        print("=" * 70)
def restock_product():
    try:
        product_id = int(input("Product ID: "))
        quantity = int(input("Quantity to add: "))
    except ValueError:
        print("Please enter numbers only.")
        return
    if quantity <= 0:
        print("Quantity must be greater than zero.")
        return
    con = sqlite3.connect(DATABASE)
    cur = con.cursor()
    cur.execute("""
        SELECT product_name, stock
        FROM products
        WHERE product_id = ?
    """, (product_id,))
    product = cur.fetchone()
    if not product:
        print("Product not found.")
        con.close()
        return
    old_stock = product[1]
    new_stock = old_stock + quantity
    cur.execute("""
        UPDATE products
        SET stock = ?
        WHERE product_id = ?
    """, (
        new_stock,
        product_id
    ))
    con.commit()
    con.close()
    print()
    print("=" * 50)
    print("  STOCK UPDATED")
    print("=" * 50)
    print("Product   :", product[0])
    print("Old Stock :", old_stock)
    print("Added     :", quantity)
    print("New Stock :", new_stock)
    print("=" * 50)
def view_customers():
    con = sqlite3.connect(DATABASE)
    cur = con.cursor()
    cur.execute("""
        SELECT customer_id,
               name,
               phone,
               email
        FROM customers
        ORDER BY customer_id
    """)
    customers = cur.fetchall()
    con.close()
    print()
    print("=" * 80)
    print("                    CUSTOMERS")
    print("=" * 80)
    if not customers:
        print("No customers found.")
    for customer in customers:
        print(
            f"ID: {customer[0]} | "
            f"Name: {customer[1]} | "
            f"Phone: {customer[2]} | "
            f"Email: {customer[3]}"
        )
    print("=" * 80)
def view_invoices():
    con = sqlite3.connect(DATABASE)
    cur = con.cursor()
    cur.execute("""
        SELECT invoice_number,
               customer_id,
               payment_method,
               grand_total
        FROM invoices
        ORDER BY invoice_id DESC
    """)
    invoices = cur.fetchall()
    con.close()
    print()
    print("=" * 80)
    print("                    INVOICES")
    print("=" * 80)
    if not invoices:
        print("No invoices found.")
    for invoice in invoices:
        print(
            f"Invoice: {invoice[0]} | "
            f"Customer: {invoice[1]} | "
            f"Payment: {invoice[2]} | "
            f"Total: ₹{invoice[3]:.2f}"
        )
        print("=" * 80)
def admin_menu():
    if not login():
        return
    while True:
        print()
        print("=" * 55)
        print("                   ADMIN PANEL")
        print("=" * 55)
        print("1. View Inventory")
        print("2. Restock Product")
        print("3. View Customers")
        print("4. View Invoices")
        print("5. Logout")
        print("=" * 55)
        choice = input("Enter your choice: ").strip()
        if choice == "1":
            view_inventory()
        elif choice == "2":
            restock_product()
        elif choice == "3":
            view_customers()
        elif choice == "4":
            view_invoices()
        elif choice == "5":
            print("\nLogged out.")
            break
        else:
            print("\nInvalid choice.")
if __name__ == "__main__":
    admin_menu()