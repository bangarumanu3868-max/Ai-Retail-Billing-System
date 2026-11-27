import sqlite3
DATABASE = "billing.db"
def get_recommendations(customer_id):
    con = sqlite3.connect(DATABASE)
    cur = con.cursor()
    cur.execute("""
        SELECT DISTINCT invoice_items.product_name
        FROM invoice_items
        JOIN invoices
        ON invoice_items.invoice_id = invoices.invoice_id
        WHERE invoices.customer_id = ?
    """, (customer_id,))
    purchased = [row[0] for row in cur.fetchall()]
    if not purchased:
        con.close()
        return [], []
    placeholders = ",".join(["?"] * len(purchased))
    query = f"""
        SELECT ii2.product_name, COUNT(*) AS purchase_count
        FROM invoice_items ii1
        JOIN invoices i1
        ON ii1.invoice_id = i1.invoice_id
        JOIN invoices i2
        ON i1.customer_id = i2.customer_id
        JOIN invoice_items ii2
        ON ii2.invoice_id = i2.invoice_id
        WHERE ii1.product_name IN ({placeholders})
        AND ii2.product_name NOT IN ({placeholders})
        GROUP BY ii2.product_name
        ORDER BY purchase_count DESC
        LIMIT 3
    """
    parameters = purchased + purchased
    cur.execute(query, parameters)
    recommendations = [row[0] for row in cur.fetchall()]
    con.close()
    return purchased, recommendations
def main():
    print()
    print("=" * 55)
    print("             PRODUCT RECOMMENDATION")
    print("=" * 55)
    customer_id = input("Enter Customer ID: ").strip().upper()
    purchased, recommendations = get_recommendations(customer_id)
    if not purchased:
        print()
        print("No purchase history found.")
        print("=" * 55)
        return
    print()
    print("Previously purchased:")
    for product in purchased:
        print("-", product)
    print()
    if recommendations:
        print("Recommended products:")
        for product in recommendations:
            print("-", product)
    else:
        print("No new recommendations available.")
        print()
    print("=" * 55)
if __name__ == "__main__":
    main()