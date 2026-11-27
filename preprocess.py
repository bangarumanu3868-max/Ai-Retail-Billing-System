import pandas as pd
import os


# ============================================================
# FILE SETTINGS
# ============================================================

INPUT_FILE = "Retail_Transaction_Dataset.csv"
OUTPUT_FILE = "cleaned_retail_data.csv"


# ============================================================
# LOAD DATASET
# ============================================================

print("=" * 70)
print("              RETAIL DATA PREPROCESSING")
print("=" * 70)

if not os.path.exists(INPUT_FILE):

    print("\nERROR: Dataset file not found.")
    print("Make sure Retail_Transaction_Dataset.csv")
    print("is inside the BillingSystem folder.")

    exit()

print("\nLoading dataset...")

df = pd.read_csv(INPUT_FILE)

print("Dataset loaded successfully!")
print("Rows:", len(df))
print("Columns:", len(df.columns))


# ============================================================
# CLEAN COLUMN NAMES
# ============================================================

df.columns = (
    df.columns
    .str.strip()
)


# ============================================================
# DISPLAY ORIGINAL COLUMNS
# ============================================================

print("\nColumns found:")

for column in df.columns:
    print("-", column)


# ============================================================
# REMOVE COMPLETELY EMPTY ROWS
# ============================================================

before = len(df)

df = df.dropna(how="all")

after = len(df)

print(
    "\nEmpty rows removed:",
    before - after
)


# ============================================================
# REMOVE DUPLICATE TRANSACTIONS
# ============================================================

before = len(df)

df = df.drop_duplicates()

after = len(df)

print(
    "Duplicate rows removed:",
    before - after
)


# ============================================================
# CLEAN PRODUCT ID
# ============================================================

df["ProductID"] = (
    df["ProductID"]
    .astype(str)
    .str.strip()
    .str.upper()
)


# ============================================================
# CLEAN PRODUCT CATEGORY
# ============================================================

df["ProductCategory"] = (
    df["ProductCategory"]
    .astype(str)
    .str.strip()
)


# ============================================================
# CREATE UNIQUE PRODUCT MAPPING
# ============================================================

product_pairs = (
    df[
        [
            "ProductID",
            "ProductCategory"
        ]
    ]
    .drop_duplicates()
    .sort_values(
        [
            "ProductID",
            "ProductCategory"
        ]
    )
    .reset_index(drop=True)
)


# ============================================================
# CREATE NUMERIC PRODUCT CODE
# ============================================================

product_pairs["ProductCode"] = (
    range(
        1001,
        1001 + len(product_pairs)
    )
)


# Convert ProductCode to integer

product_pairs["ProductCode"] = (
    product_pairs["ProductCode"]
    .astype(int)
)


# ============================================================
# MERGE PRODUCT CODE INTO TRANSACTION DATA
# ============================================================

df = df.merge(
    product_pairs,
    on=[
        "ProductID",
        "ProductCategory"
    ],
    how="left"
)


# ============================================================
# CONVERT NUMERIC COLUMNS
# ============================================================

df["CustomerID"] = pd.to_numeric(
    df["CustomerID"],
    errors="coerce"
)

df["Quantity"] = pd.to_numeric(
    df["Quantity"],
    errors="coerce"
)

df["Price"] = pd.to_numeric(
    df["Price"],
    errors="coerce"
)

df["DiscountApplied(%)"] = pd.to_numeric(
    df["DiscountApplied(%)"],
    errors="coerce"
)

df["TotalAmount"] = pd.to_numeric(
    df["TotalAmount"],
    errors="coerce"
)


# ============================================================
# CONVERT DATE
# ============================================================

df["TransactionDate"] = pd.to_datetime(
    df["TransactionDate"],
    errors="coerce"
)


# ============================================================
# REMOVE INVALID IMPORTANT RECORDS
# ============================================================

before = len(df)

df = df.dropna(
    subset=[
        "CustomerID",
        "ProductID",
        "ProductCategory",
        "ProductCode",
        "Quantity",
        "Price",
        "TransactionDate",
        "TotalAmount"
    ]
)

after = len(df)

print(
    "Invalid rows removed:",
    before - after
)


# ============================================================
# REMOVE INVALID QUANTITIES
# ============================================================

before = len(df)

df = df[df["Quantity"] > 0]

after = len(df)

print(
    "Invalid quantity rows removed:",
    before - after
)


# ============================================================
# REMOVE INVALID PRICES
# ============================================================

before = len(df)

df = df[df["Price"] >= 0]

after = len(df)

print(
    "Invalid price rows removed:",
    before - after
)


# ============================================================
# RESET INDEX
# ============================================================

df = df.reset_index(drop=True)


# ============================================================
# PRODUCT CODE VALIDATION
# ============================================================

print("\n")
print("=" * 70)
print("                 PRODUCT CODE VALIDATION")
print("=" * 70)


product_catalog = (
    df[
        [
            "ProductCode",
            "ProductID",
            "ProductCategory"
        ]
    ]
    .drop_duplicates()
    .sort_values("ProductCode")
)


print(
    "\nTotal unique products:",
    len(product_catalog)
)


print("\nProduct Catalog")
print("-" * 70)

print(
    f"{'CODE':<12}"
    f"{'ORIGINAL ID':<15}"
    f"{'CATEGORY':<25}"
)

print("-" * 70)


for _, row in product_catalog.iterrows():

    print(
        f"{int(row['ProductCode']):<12}"
        f"{row['ProductID']:<15}"
        f"{row['ProductCategory']:<25}"
    )


# ============================================================
# CHECK DUPLICATE PRODUCT CODES
# ============================================================

duplicate_codes = (
    product_catalog["ProductCode"]
    .duplicated()
    .sum()
)


print("-" * 70)

print(
    "Duplicate ProductCodes:",
    duplicate_codes
)


if duplicate_codes == 0:

    print(
        "ProductCode validation: PASSED"
    )

else:

    print(
        "ProductCode validation: FAILED"
    )


# ============================================================
# FINAL DATASET INFORMATION
# ============================================================

print("\n")
print("=" * 70)
print("                 FINAL DATASET")
print("=" * 70)

print(
    "Final rows:",
    len(df)
)

print(
    "Final columns:",
    len(df.columns)
)

print("\nFinal columns:")

for column in df.columns:

    print(
        "-",
        column
    )


# ============================================================
# SAVE CLEANED DATASET
# ============================================================

df.to_csv(
    OUTPUT_FILE,
    index=False
)


print("\n")
print("=" * 70)
print("             PREPROCESSING COMPLETED")
print("=" * 70)

print(
    "\nCleaned dataset saved as:"
)

print(
    OUTPUT_FILE
)

print(
    "\nProduct IDs are now numeric and unique."
)

print("=" * 70)