import sqlite3
from datetime import datetime


DATABASE = "billing.db"


# ============================================================
# CREATE RETURNS TABLE
# ============================================================

def create_returns_table():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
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

    connection.commit()
    connection.close()


# ============================================================
# FIND INVOICE
# ============================================================

def find_invoice():

    invoice_number = input(
        "Enter Invoice Number: "
    ).strip()

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            invoice_id,
            invoice_number,
            invoice_date,
            customer_id,
            payment_method,
            grand_total
        FROM invoices
        WHERE invoice_number = ?
    """, (invoice_number,))

    invoice = cursor.fetchone()

    if invoice is None:

        connection.close()

        print("Invoice not found.")

        return None

    print()
    print("=" * 70)
    print("                       INVOICE")
    print("=" * 70)

    print("Invoice Number :", invoice[1])
    print("Invoice Date   :", invoice[2])
    print("Customer ID    :", invoice[3])
    print("Payment Method :", invoice[4])
    print(f"Grand Total    : ₹{invoice[5]:.2f}")

    print("-" * 70)

    cursor.execute("""
        SELECT
            product_id,
            product_name,
            quantity,
            price,
            total
        FROM invoice_items
        WHERE invoice_id = ?
    """, (invoice[0],))

    items = cursor.fetchall()

    print(
        f"{'ID':<10}"
        f"{'PRODUCT':<20}"
        f"{'QTY':<10}"
        f"{'PRICE':<15}"
        f"{'TOTAL':<15}"
    )

    print("-" * 70)

    for item in items:

        print(
            f"{item[0]:<10}"
            f"{item[1]:<20}"
            f"{item[2]:<10}"
            f"₹{item[3]:<14.2f}"
            f"₹{item[4]:<14.2f}"
        )

    print("=" * 70)

    connection.close()

    return invoice


# ============================================================
# RETURN PRODUCT
# ============================================================

def return_product():

    invoice_number = input(
        "Enter Invoice Number: "
    ).strip()

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    # --------------------------------------------------------
    # FIND INVOICE
    # --------------------------------------------------------

    cursor.execute("""
        SELECT
            invoice_id,
            customer_id
        FROM invoices
        WHERE invoice_number = ?
    """, (invoice_number,))

    invoice = cursor.fetchone()

    if invoice is None:

        connection.close()

        print("Invoice not found.")

        return

    invoice_id = invoice[0]

    # --------------------------------------------------------
    # SHOW PRODUCTS
    # --------------------------------------------------------

    cursor.execute("""
        SELECT
            product_id,
            product_name,
            quantity,
            price,
            total
        FROM invoice_items
        WHERE invoice_id = ?
    """, (invoice_id,))

    items = cursor.fetchall()

    if not items:

        connection.close()

        print("No products found in this invoice.")

        return

    print()
    print("=" * 80)
    print("                    PRODUCTS IN INVOICE")
    print("=" * 80)

    print(
        f"{'ID':<10}"
        f"{'PRODUCT':<20}"
        f"{'PURCHASED':<12}"
        f"{'PRICE':<15}"
        f"{'TOTAL':<15}"
    )

    print("-" * 80)

    for item in items:

        print(
            f"{item[0]:<10}"
            f"{item[1]:<20}"
            f"{item[2]:<12}"
            f"₹{item[3]:<14.2f}"
            f"₹{item[4]:<14.2f}"
        )

    print("=" * 80)

    # --------------------------------------------------------
    # SELECT PRODUCT
    # --------------------------------------------------------

    product_input = input(
        "Enter Product ID to return: "
    ).strip()

    if not product_input.isdigit():

        connection.close()

        print("Invalid Product ID.")

        return

    product_id = int(product_input)

    selected_item = None

    for item in items:

        if item[0] == product_id:

            selected_item = item

            break

    if selected_item is None:

        connection.close()

        print(
            "This product is not present "
            "in the invoice."
        )

        return

    product_name = selected_item[1]
    purchased_quantity = selected_item[2]
    price = selected_item[3]

    # --------------------------------------------------------
    # ALREADY RETURNED
    # --------------------------------------------------------

    cursor.execute("""
        SELECT
            COALESCE(SUM(quantity), 0)
        FROM returns
        WHERE invoice_id = ?
          AND product_id = ?
    """, (
        invoice_id,
        product_id
    ))

    already_returned = cursor.fetchone()[0]

    remaining_quantity = (
        purchased_quantity
        - already_returned
    )

    print()
    print("Product          :", product_name)
    print("Purchased        :", purchased_quantity)
    print("Already Returned :", already_returned)
    print("Available Return :", remaining_quantity)

    if remaining_quantity <= 0:

        connection.close()

        print(
            "All purchased units have already "
            "been returned."
        )

        return

    # --------------------------------------------------------
    # RETURN QUANTITY
    # --------------------------------------------------------

    quantity_input = input(
        "Enter quantity to return: "
    ).strip()

    if not quantity_input.isdigit():

        connection.close()

        print("Invalid quantity.")

        return

    return_quantity = int(quantity_input)

    if return_quantity <= 0:

        connection.close()

        print(
            "Quantity must be greater than zero."
        )

        return

    if return_quantity > remaining_quantity:

        connection.close()

        print(
            f"You can return only "
            f"{remaining_quantity} item(s)."
        )

        return

    # --------------------------------------------------------
    # REASON
    # --------------------------------------------------------

    reason = input(
        "Enter return reason: "
    ).strip()

    # --------------------------------------------------------
    # CALCULATE REFUND
    # --------------------------------------------------------

    refund_amount = (
        price * return_quantity
    )

    return_date = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    # --------------------------------------------------------
    # SAVE RETURN
    # --------------------------------------------------------

    cursor.execute("""
        INSERT INTO returns
        (
            invoice_id,
            product_id,
            product_name,
            quantity,
            refund_amount,
            return_date,
            reason
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        invoice_id,
        product_id,
        product_name,
        return_quantity,
        refund_amount,
        return_date,
        reason
    ))

    # --------------------------------------------------------
    # RESTOCK PRODUCT
    # --------------------------------------------------------

    cursor.execute("""
        UPDATE products
        SET stock = stock + ?
        WHERE product_id = ?
    """, (
        return_quantity,
        product_id
    ))

    connection.commit()

    connection.close()

    print()
    print("=" * 70)
    print("                    RETURN PROCESSED")
    print("=" * 70)

    print("Product        :", product_name)
    print("Quantity       :", return_quantity)
    print(f"Refund Amount  : ₹{refund_amount:.2f}")
    print("Reason         :", reason)
    print("Stock Updated  :", "Yes")

    print("=" * 70)


# ============================================================
# RETURN HISTORY
# ============================================================

def return_history():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            r.return_id,
            i.invoice_number,
            r.product_name,
            r.quantity,
            r.refund_amount,
            r.return_date,
            r.reason
        FROM returns r
        JOIN invoices i
            ON r.invoice_id = i.invoice_id
        ORDER BY r.return_date DESC
    """)

    returns = cursor.fetchall()

    connection.close()

    print()
    print("=" * 110)
    print("                       RETURN / REFUND HISTORY")
    print("=" * 110)

    if not returns:

        print("No returns found.")

        print("=" * 110)

        return

    print(
        f"{'RETURN ID':<12}"
        f"{'INVOICE':<28}"
        f"{'PRODUCT':<18}"
        f"{'QTY':<8}"
        f"{'REFUND':<12}"
        f"{'DATE':<20}"
        f"{'REASON':<15}"
    )

    print("-" * 110)

    for item in returns:

        print(
            f"{item[0]:<12}"
            f"{item[1]:<28}"
            f"{item[2]:<18}"
            f"{item[3]:<8}"
            f"₹{item[4]:<11.2f}"
            f"{item[5]:<20}"
            f"{str(item[6])[:14]:<15}"
        )

    print("=" * 110)


# ============================================================
# REFUND SUMMARY
# ============================================================

def refund_summary():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            COUNT(*),
            COALESCE(SUM(refund_amount), 0),
            COALESCE(SUM(quantity), 0)
        FROM returns
    """)

    result = cursor.fetchone()

    connection.close()

    total_returns = result[0]
    total_refund = result[1]
    total_items = result[2]

    print()
    print("=" * 60)
    print("                    REFUND SUMMARY")
    print("=" * 60)

    print(
        f"Total Return Transactions : {total_returns}"
    )

    print(
        f"Total Returned Items      : {total_items}"
    )

    print(
        f"Total Refund Amount       : ₹{total_refund:.2f}"
    )

    print("=" * 60)


# ============================================================
# RETURNS MENU
# ============================================================

def returns_menu():

    create_returns_table()

    while True:

        print()
        print("=" * 70)
        print("                    RETURNS & REFUNDS")
        print("=" * 70)

        print("1. Find Invoice")
        print("2. Return Product")
        print("3. Return History")
        print("4. Refund Summary")
        print("5. Exit")

        print("=" * 70)

        choice = input(
            "Enter your choice: "
        ).strip()

        if choice == "1":

            find_invoice()

        elif choice == "2":

            return_product()

        elif choice == "3":

            return_history()

        elif choice == "4":

            refund_summary()

        elif choice == "5":

            print(
                "Exiting Returns & Refunds."
            )

            break

        else:

            print(
                "Invalid choice. "
                "Please select 1-5."
            )


# ============================================================
# START
# ============================================================

if __name__ == "__main__":

    returns_menu()