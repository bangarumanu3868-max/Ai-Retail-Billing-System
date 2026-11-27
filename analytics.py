import sqlite3


DATABASE = "billing.db"


# ============================================================
# GET DATASET INFORMATION
# ============================================================

def dataset_information():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM sales_dataset
    """)

    total_transactions = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(DISTINCT CustomerID)
        FROM sales_dataset
    """)

    total_customers = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(DISTINCT ProductID)
        FROM sales_dataset
    """)

    total_products = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(DISTINCT ProductCategory)
        FROM sales_dataset
    """)

    total_categories = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COALESCE(SUM(TotalAmount), 0)
        FROM sales_dataset
    """)

    total_sales = cursor.fetchone()[0]

    connection.close()

    print()
    print("=" * 70)
    print("                    SALES OVERVIEW")
    print("=" * 70)

    print(
        f"Total Transactions : {total_transactions:,}"
    )

    print(
        f"Total Customers    : {total_customers:,}"
    )

    print(
        f"Total Products     : {total_products:,}"
    )

    print(
        f"Total Categories   : {total_categories:,}"
    )

    print(
        f"Total Sales        : ₹{total_sales:,.2f}"
    )

    print("=" * 70)


# ============================================================
# TOP SELLING PRODUCTS
# ============================================================

def top_products():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            ProductID,
            SUM(Quantity) AS total_quantity,
            ROUND(SUM(TotalAmount), 2) AS total_sales
        FROM sales_dataset
        GROUP BY ProductID
        ORDER BY total_quantity DESC
        LIMIT 10
    """)

    products = cursor.fetchall()

    connection.close()

    print()
    print("=" * 75)
    print("                    TOP SELLING PRODUCTS")
    print("=" * 75)

    print(
        f"{'PRODUCT ID':<18}"
        f"{'QUANTITY SOLD':<18}"
        f"{'SALES':<20}"
    )

    print("-" * 75)

    for product in products:

        print(
            f"{str(product[0]):<18}"
            f"{product[1]:<18}"
            f"₹{product[2]:,.2f}"
        )

    print("=" * 75)


# ============================================================
# CATEGORY SALES
# ============================================================

def category_sales():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            ProductCategory,
            SUM(Quantity) AS total_quantity,
            ROUND(SUM(TotalAmount), 2) AS total_sales
        FROM sales_dataset
        GROUP BY ProductCategory
        ORDER BY total_sales DESC
    """)

    categories = cursor.fetchall()

    connection.close()

    print()
    print("=" * 75)
    print("                    CATEGORY SALES")
    print("=" * 75)

    print(
        f"{'CATEGORY':<25}"
        f"{'QUANTITY SOLD':<20}"
        f"{'TOTAL SALES':<20}"
    )

    print("-" * 75)

    for category in categories:

        print(
            f"{str(category[0]):<25}"
            f"{category[1]:<20}"
            f"₹{category[2]:,.2f}"
        )

    print("=" * 75)


# ============================================================
# PAYMENT METHOD ANALYSIS
# ============================================================

def payment_analysis():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            PaymentMethod,
            COUNT(*) AS transactions,
            ROUND(SUM(TotalAmount), 2) AS total_sales
        FROM sales_dataset
        GROUP BY PaymentMethod
        ORDER BY total_sales DESC
    """)

    payments = cursor.fetchall()

    connection.close()

    print()
    print("=" * 75)
    print("                    PAYMENT ANALYSIS")
    print("=" * 75)

    print(
        f"{'PAYMENT METHOD':<25}"
        f"{'TRANSACTIONS':<20}"
        f"{'TOTAL SALES':<20}"
    )

    print("-" * 75)

    for payment in payments:

        print(
            f"{str(payment[0]):<25}"
            f"{payment[1]:<20}"
            f"₹{payment[2]:,.2f}"
        )

    print("=" * 75)


# ============================================================
# CUSTOMER SALES ANALYSIS
# ============================================================

def top_customers():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            CustomerID,
            COUNT(*) AS transactions,
            ROUND(SUM(TotalAmount), 2) AS total_spent
        FROM sales_dataset
        GROUP BY CustomerID
        ORDER BY total_spent DESC
        LIMIT 10
    """)

    customers = cursor.fetchall()

    connection.close()

    print()
    print("=" * 75)
    print("                    TOP CUSTOMERS")
    print("=" * 75)

    print(
        f"{'CUSTOMER ID':<20}"
        f"{'TRANSACTIONS':<20}"
        f"{'TOTAL SPENT':<20}"
    )

    print("-" * 75)

    for customer in customers:

        print(
            f"{str(customer[0]):<20}"
            f"{customer[1]:<20}"
            f"₹{customer[2]:,.2f}"
        )

    print("=" * 75)


# ============================================================
# DAILY SALES
# ============================================================

def daily_sales():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            TransactionDate,
            COUNT(*) AS transactions,
            ROUND(SUM(TotalAmount), 2) AS total_sales
        FROM sales_dataset
        GROUP BY TransactionDate
        ORDER BY TransactionDate
    """)

    sales = cursor.fetchall()

    connection.close()

    print()
    print("=" * 75)
    print("                    DAILY SALES")
    print("=" * 75)

    print(
        f"{'DATE':<25}"
        f"{'TRANSACTIONS':<20}"
        f"{'SALES':<20}"
    )

    print("-" * 75)

    for sale in sales:

        print(
            f"{str(sale[0]):<25}"
            f"{sale[1]:<20}"
            f"₹{sale[2]:,.2f}"
        )

    print("=" * 75)


# ============================================================
# MONTHLY SALES
# ============================================================

def monthly_sales():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            SUBSTR(TransactionDate, 1, 7) AS month,
            COUNT(*) AS transactions,
            ROUND(SUM(TotalAmount), 2) AS total_sales
        FROM sales_dataset
        GROUP BY month
        ORDER BY month
    """)

    sales = cursor.fetchall()

    connection.close()

    print()
    print("=" * 75)
    print("                    MONTHLY SALES")
    print("=" * 75)

    print(
        f"{'MONTH':<20}"
        f"{'TRANSACTIONS':<20}"
        f"{'SALES':<20}"
    )

    print("-" * 75)

    for sale in sales:

        print(
            f"{str(sale[0]):<20}"
            f"{sale[1]:<20}"
            f"₹{sale[2]:,.2f}"
        )

    print("=" * 75)


# ============================================================
# ANALYTICS MENU
# ============================================================

def analytics_menu():

    while True:

        print()
        print("=" * 70)
        print("                     SALES ANALYTICS")
        print("=" * 70)

        print("1. Sales Overview")
        print("2. Top Selling Products")
        print("3. Category-wise Sales")
        print("4. Payment Method Analysis")
        print("5. Top Customers")
        print("6. Daily Sales")
        print("7. Monthly Sales")
        print("8. Exit")

        print("=" * 70)

        choice = input(
            "Enter your choice: "
        ).strip()

        if choice == "1":

            dataset_information()

        elif choice == "2":

            top_products()

        elif choice == "3":

            category_sales()

        elif choice == "4":

            payment_analysis()

        elif choice == "5":

            top_customers()

        elif choice == "6":

            daily_sales()

        elif choice == "7":

            monthly_sales()

        elif choice == "8":

            print(
                "Exiting Sales Analytics."
            )

            break

        else:

            print(
                "Invalid choice. "
                "Please select 1-8."
            )


# ============================================================
# START
# ============================================================

if __name__ == "__main__":

    analytics_menu()