import subprocess
import sys
import os
def run_program(filename):
    if not os.path.exists(filename):
        print()
        print("File not found:", filename)
        print()
        input("Press Enter to continue...")
        return
    subprocess.run([sys.executable, filename])
def main():
    while True:
        print()
        print("=" * 60)
        print("                 SMART RETAIL SYSTEM")
        print("=" * 60)
        print("1. Billing")
        print("2. Customer Management")
        print("3. Inventory Management")
        print("4. Sales Analytics")
        print("5. Returns & Refunds")
        print("6. Admin Panel")
        print("7. Customer Segmentation")
        print("8. Product Recommendation")
        print("9. Exit")
        print("=" * 60)
        choice = input("Enter your choice: ").strip()
        if choice == "1":
            run_program("billing.py")
        elif choice == "2":
            run_program("crm.py")
        elif choice == "3":
            run_program("inventory.py")
        elif choice == "4":
            run_program("analytics.py")
        elif choice == "5":
            run_program("returns.py")
        elif choice == "6":
            run_program("admin.py")
        elif choice == "7":
            run_program("customer_segmentation.py")
        elif choice == "8":
            run_program("product_recommendation.py")
        elif choice == "9":
            print()
            print("Thank you for using")
            print("SMART RETAIL SYSTEM!")
            break
        else:
            print()
            print("Invalid choice.")
if __name__ == "__main__":
    main()