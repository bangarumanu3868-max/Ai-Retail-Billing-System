import pandas as pd
def customer_segmentation():
    df = pd.read_csv("cleaned_retail_data.csv")
    df["TransactionDate"] = pd.to_datetime(df["TransactionDate"])
    df["TotalAmount"] = df["Quantity"] * df["Price"]
    customer_data = df.groupby("CustomerID").agg(
        TotalSpend=("TotalAmount", "sum"),
        PurchaseFrequency=("TransactionDate", "count"),
        AveragePurchase=("TotalAmount", "mean"),
        LastPurchase=("TransactionDate", "max")
    ).reset_index()
    latest_date = df["TransactionDate"].max()
    customer_data["Recency"] = (
        latest_date - customer_data["LastPurchase"]
    ).dt.days
    high_value_limit = customer_data["TotalSpend"].quantile(0.75)
    medium_value_limit = customer_data["TotalSpend"].quantile(0.50)
    def assign_segment(row):
        if row["TotalSpend"] >= high_value_limit:
            return "High Value"
        elif row["TotalSpend"] >= medium_value_limit:
            return "Medium Value"
        else:
            return "Low Value"
    customer_data["Segment"] = customer_data.apply(
        assign_segment,
        axis=1
    )
    print()
    print("=" * 60)
    print("CUSTOMER SEGMENTATION")
    print("=" * 60)
    print(customer_data.head(10).to_string(index=False))
    customer_data.to_csv("customer_segments.csv", index=False)
    print()
    print("Customer segmentation completed successfully!")
    print("Results saved to: customer_segments.csv")
if __name__ == "__main__":
    customer_segmentation()