import sqlite3
DATABASE = "billing.db"
def get_product_catalog():
    connection = sqlite3.connect(DATABASE)
    query = """
        SELECT
            ProductID,
            ProductCategory,
            ROUND(AVG(Price), 2) AS AveragePrice,
            SUM(Quantity) AS TotalSold
        FROM sales_dataset
        GROUP BY ProductID, ProductCategory
        ORDER BY ProductID
    """
    products = connection.execute(query).fetchall()
    connection.close()
    return products
def show_products():
    products = get_product_catalog()
    print()
    print("=" * 75)
    print("   PRODUCT CATALOG")
    print("=" * 75)
    print(
        f"{'PRODUCT ID':<15}"
        f"{'CATEGORY':<25}"
        f"{'AVG PRICE':<15}"
        f"{'TOTAL SOLD':<15}"
    )
    print("-" * 75)
    for product in products:
        print(
            f"{product[0]:<15}"
            f"{product[1]:<25}"
            f"₹{product[2]:<14.2f}"
            f"{product[3]:<15}"
        )
    print("=" * 75)
    print()
    print("Total product types:", len(products))
if __name__ == "__main__":
    show_products()