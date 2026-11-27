import sqlite3


DATABASE = "billing.db"

# Stock level at or below this number will trigger a warning
LOW_STOCK_LIMIT = 10


# ============================================================
# GET ALL PRODUCTS
# ============================================================

def get_inventory():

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

    return products


# ============================================================
# VIEW CURRENT STOCK
# ============================================================

def view_stock():

    products = get_inventory()

    print()
    print("=" * 80)
    print("                    CURRENT INVENTORY")
    print("=" * 80)

    print(
        f"{'ID':<10}"
        f"{'PRODUCT':<20}"
        f"{'CATEGORY':<18}"
        f"{'PRICE':<12}"
        f"{'STOCK':<10}"
    )

    print("-" * 80)

    for product in products:

        print(
            f"{product[0]:<10}"
            f"{product[1]:<20}"
            f"{product[2]:<18}"
            f"₹{product[3]:<11.2f}"
            f"{product[4]:<10}"
        )

    print("=" * 80)


# ============================================================
# LOW STOCK ALERTS
# ============================================================

def low_stock_alerts():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            product_id,
            product_name,
            stock
        FROM products
        WHERE stock > 0
          AND stock <= ?
        ORDER BY stock ASC
    """, (LOW_STOCK_LIMIT,))

    products = cursor.fetchall()

    connection.close()

    print()
    print("=" * 65)
    print("                     LOW STOCK ALERTS")
    print("=" * 65)

    if not products:

        print(
            "No products are currently low in stock."
        )

        print("=" * 65)

        return

    print(
        f"{'ID':<12}"
        f"{'PRODUCT':<25}"
        f"{'CURRENT STOCK':<15}"
    )

    print("-" * 65)

    for product in products:

        print(
            f"{product[0]:<12}"
            f"{product[1]:<25}"
            f"{product[2]:<15}"
        )

    print("-" * 65)

    print(
        f"Low-stock limit: {LOW_STOCK_LIMIT}"
    )

    print("=" * 65)


# ============================================================
# OUT OF STOCK PRODUCTS
# ============================================================

def out_of_stock():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            product_id,
            product_name,
            category
        FROM products
        WHERE stock <= 0
        ORDER BY product_id
    """)

    products = cursor.fetchall()

    connection.close()

    print()
    print("=" * 65)
    print("                    OUT OF STOCK")
    print("=" * 65)

    if not products:

        print(
            "No products are currently out of stock."
        )

        print("=" * 65)

        return

    print(
        f"{'ID':<12}"
        f"{'PRODUCT':<25}"
        f"{'CATEGORY':<20}"
    )

    print("-" * 65)

    for product in products:

        print(
            f"{product[0]:<12}"
            f"{product[1]:<25}"
            f"{product[2]:<20}"
        )

    print("=" * 65)


# ============================================================
# RESTOCK PRODUCT
# ============================================================

def restock_product():

    print()
    print("=" * 65)
    print("                    RESTOCK PRODUCT")
    print("=" * 65)

    product_id = input(
        "Enter Product ID: "
    ).strip()

    if not product_id.isdigit():

        print("Please enter a valid Product ID.")

        return

    product_id = int(product_id)

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            product_name,
            stock
        FROM products
        WHERE product_id = ?
    """, (product_id,))

    product = cursor.fetchone()

    if product is None:

        connection.close()

        print("Product not found.")

        return

    print(
        f"Product       : {product[0]}"
    )

    print(
        f"Current Stock : {product[1]}"
    )

    quantity_input = input(
        "Enter quantity to add: "
    ).strip()

    if not quantity_input.isdigit():

        connection.close()

        print(
            "Please enter a valid quantity."
        )

        return

    quantity = int(quantity_input)

    if quantity <= 0:

        connection.close()

        print(
            "Quantity must be greater than zero."
        )

        return

    cursor.execute("""
        UPDATE products
        SET stock = stock + ?
        WHERE product_id = ?
    """, (
        quantity,
        product_id
    ))

    connection.commit()

    cursor.execute("""
        SELECT stock
        FROM products
        WHERE product_id = ?
    """, (product_id,))

    new_stock = cursor.fetchone()[0]

    connection.close()

    print()
    print("Stock updated successfully.")

    print(
        f"New Stock : {new_stock}"
    )


# ============================================================
# INVENTORY SUMMARY
# ============================================================

def inventory_summary():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM products
    """)

    total_products = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COALESCE(SUM(stock), 0)
        FROM products
    """)

    total_stock = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM products
        WHERE stock > 0
          AND stock <= ?
    """, (LOW_STOCK_LIMIT,))

    low_stock = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM products
        WHERE stock <= 0
    """)

    out_of_stock_count = cursor.fetchone()[0]

    connection.close()

    print()
    print("=" * 65)
    print("                   INVENTORY SUMMARY")
    print("=" * 65)

    print(
        f"Total Products      : {total_products}"
    )

    print(
        f"Total Units in Stock: {total_stock}"
    )

    print(
        f"Low Stock Products  : {low_stock}"
    )

    print(
        f"Out of Stock        : {out_of_stock_count}"
    )

    print("=" * 65)


# ============================================================
# INVENTORY MENU
# ============================================================

def inventory_menu():

    while True:

        print()
        print("=" * 70)
        print("                    INVENTORY MANAGEMENT")
        print("=" * 70)

        print("1. View Current Stock")
        print("2. Low Stock Alerts")
        print("3. Out of Stock Products")
        print("4. Restock Product")
        print("5. Inventory Summary")
        print("6. Exit")

        print("=" * 70)

        choice = input(
            "Enter your choice: "
        ).strip()

        if choice == "1":

            view_stock()

        elif choice == "2":

            low_stock_alerts()

        elif choice == "3":

            out_of_stock()

        elif choice == "4":

            restock_product()

        elif choice == "5":

            inventory_summary()

        elif choice == "6":

            print(
                "Exiting Inventory Management."
            )

            break

        else:

            print(
                "Invalid choice. "
                "Please select 1-6."
            )
if __name__ == "__main__":

    inventory_menu()