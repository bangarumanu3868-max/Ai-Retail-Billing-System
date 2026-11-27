import sqlite3
DATABASE = "billing.db"
def search_customer():
    print()
    print("=" * 65)
    print("  SEARCH CUSTOMER")
    print("=" * 65)
    customer_id = input("Enter Customer ID: ").strip().upper()
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()
    cursor.execute("""
        SELECT
            customer_id,
            name,
            phone,
            email,
            created_at
        FROM customers
        WHERE customer_id = ?
    """, (customer_id,))
    customer = cursor.fetchone()
    connection.close()
    if customer is None:
        print()
        print("Customer not found.")
        return None
    print()
    print("CUSTOMER DETAILS")
    print("-" * 45)
    print("Customer ID :", customer[0])
    print("Name        :", customer[1])
    print("Phone       :", customer[2])
    print("Email       :", customer[3])
    print("Created     :", customer[4])
    print("-" * 45)
    return customer
def view_all_customers():
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()
    cursor.execute("""
        SELECT
            customer_id,
            name,
            phone,
            email
        FROM customers
        ORDER BY customer_id
    """)
    customers = cursor.fetchall()
    connection.close()
    print()
    print("=" * 85)
    print("                         CUSTOMER LIST")
    print("=" * 85)
    if not customers:
        print("No customers found.")
        print("=" * 85)
        return
    print(
        f"{'CUSTOMER ID':<15}"
        f"{'NAME':<20}"
        f"{'PHONE':<18}"
        f"{'EMAIL':<25}"
    )
    print("-" * 85)
    for customer in customers:
        print(
            f"{customer[0]:<15}"
            f"{customer[1]:<20}"
            f"{customer[2]:<18}"
            f"{customer[3]:<25}"
        )

    print("=" * 85)
def customer_summary():
    customer = search_customer()
    if customer is None:
        return
    customer_id = customer[0]
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()
    cursor.execute("""
        SELECT
            COUNT(*),
            COALESCE(SUM(grand_total), 0)
        FROM invoices
        WHERE customer_id = ?
    """, (customer_id,))
    result = cursor.fetchone()
    total_bills = result[0]
    total_spent = result[1]
    cursor.execute("""
        SELECT
            COALESCE(SUM(ii.quantity), 0)
        FROM invoice_items ii
        JOIN invoices i
            ON ii.invoice_id = i.invoice_id
        WHERE i.customer_id = ?
    """, (customer_id,))
    total_items = cursor.fetchone()[0]
    connection.close()
    print()
    print("=" * 60)
    print("                     CUSTOMER SUMMARY")
    print("=" * 60)
    print(f"Customer ID     : {customer_id}")
    print(f"Customer Name   : {customer[1]}")
    print(f"Total Bills     : {total_bills}")
    print(f"Total Items     : {total_items}")
    print(f"Total Spent     : ₹{total_spent:.2f}")
    print("=" * 60)
def purchase_history():
    customer = search_customer()
    if customer is None:
        return
    customer_id = customer[0]
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()
    cursor.execute("""
        SELECT
            i.invoice_number,
            i.invoice_date,
            ii.product_name,
            ii.quantity,
            ii.price,
            ii.total,
            i.payment_method
        FROM invoices i
        JOIN invoice_items ii
            ON i.invoice_id = ii.invoice_id
        WHERE i.customer_id = ?
        ORDER BY i.invoice_date DESC
    """, (customer_id,))
    purchases = cursor.fetchall()
    connection.close()
    print()
    print("=" * 110)
    print("                    CUSTOMER PURCHASE HISTORY")
    print("=" * 110)
    if not purchases:
        print("No purchases found for this customer.")
        print("=" * 110)
        return
    print(
        f"{'INVOICE':<28}"
        f"{'DATE':<20}"
        f"{'PRODUCT':<18}"
        f"{'QTY':<8}"
        f"{'PRICE':<12}"
        f"{'TOTAL':<12}"
        f"{'PAYMENT':<10}"
    )
    print("-" * 110)
    for purchase in purchases:
        invoice = purchase[0]
        date = purchase[1]
        product = purchase[2]
        quantity = purchase[3]
        price = purchase[4]
        total = purchase[5]
        payment = purchase[6]
        print(
            f"{invoice:<28}"
            f"{date:<20}"
            f"{product:<18}"
            f"{quantity:<8}"
            f"₹{price:<11.2f}"
            f"₹{total:<11.2f}"
            f"{payment:<10}"
        )
    print("=" * 110)
def crm_menu():
    while True:
        print()
        print("=" * 65)
        print("                    CUSTOMER MANAGEMENT")
        print("=" * 65)
        print("1. Search Customer")
        print("2. View All Customers")
        print("3. Customer Summary")
        print("4. Purchase History")
        print("5. Exit")
        print("=" * 65)
        choice = input("Enter your choice: ").strip()
        if choice == "1":
            search_customer()
        elif choice == "2":
            view_all_customers()
        elif choice == "3":
            customer_summary()
        elif choice == "4":
            purchase_history()
        elif choice == "5":
            print(
                "Exiting Customer Management."
            )
            break
        else:
            print(
                "Invalid choice. "
                "Please select 1-5."
            )
if __name__ == "__main__":
    crm_menu()