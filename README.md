# AI Retail Billing System – SmartBill AI

## Project Description

AI Retail Billing System is a web-based retail management application designed to simplify and automate daily shop operations. It provides an integrated platform for managing products, inventory, customers, suppliers, billing, invoices, and sales analytics.

The system is developed using **Python, FastAPI, React.js, JavaScript, and SQLite**. It follows a three-layer architecture consisting of a React frontend, a FastAPI backend, and an SQLite database.

The application helps shopkeepers manage their business efficiently by reducing manual work, maintaining accurate stock records, generating bills, and monitoring sales performance. It also includes AI-assisted features that help shopkeepers understand business data and make better decisions.

## Key Features

### 1. User Authentication
- Secure admin login and logout.
- Session-based authentication.
- Protected application features.

### 2. Dashboard
- Displays an overview of shop activities.
- Provides important sales and inventory information.
- Shows low-stock notifications.

### 3. Product Management
- Add new products.
- View and update product details.
- Delete products.
- Manage product prices and stock quantities.

### 4. Billing and Point of Sale (POS)
- Create customer bills.
- Add products to the billing cart.
- Calculate discounts and GST.
- Support Cash, UPI, and Card payment options.
- Generate and print invoices.
- Automatically update inventory after successful billing.

### 5. Inventory Management
- Track available product quantities.
- Update stock levels.
- Identify low-stock products.
- Maintain inventory records.

### 6. Customer Management
- Add, view, update, and delete customer details.
- Maintain customer purchase records.
- Analyse customer spending patterns.

### 7. Supplier Management
- Maintain supplier information.
- Map products to suppliers.
- Manage supplier-related records.
- View product reorder information.

### 8. Sales Analytics
- View sales summaries.
- Monitor daily sales trends.
- Identify top-selling products.
- Analyse revenue and business performance.

### 9. AI-Assisted Features
- **Demand Prediction:** Estimates future product demand using historical sales averages.
- **Product Recommendations:** Suggests products based on previous purchase patterns.
- **Customer Segmentation:** Groups customers based on their purchasing behaviour and spending.
- **Waste-Risk Estimation:** Uses predefined rules and stock information to identify products that may have a higher risk of wastage.
- **AI Shopkeeper Assistant:** Provides database-based answers to common shop-related questions, such as today's sales, total revenue, low-stock products, and best-selling items.

### 10. Voice-Based Billing
- Supports voice input using browser speech recognition.
- Helps users add products through basic English voice commands.

### 11. Grocery List Scanner
- Uses EasyOCR to extract text from uploaded grocery-list images.
- Provides an experimental way to identify grocery items from handwritten or printed lists.

### 12. Returns and Refunds
- Supports basic product return and refund operations.
- Helps maintain return-related records.

## Technologies Used

| Component | Technology |
|---|---|
| Frontend | React.js, JavaScript, HTML, CSS |
| Backend | Python, FastAPI |
| Database | SQLite |
| API Communication | REST API |
| Server | Uvicorn |
| OCR | EasyOCR, Pillow |
| Frontend Development Server | Vite |

## System Architecture

The application follows a three-layer architecture:

1. **Presentation Layer:** React.js provides the user interface and allows users to interact with the system.
2. **Application Layer:** Python and FastAPI handle business logic, authentication, billing operations, analytics, and API requests.
3. **Database Layer:** SQLite stores product, customer, supplier, billing, inventory, and transaction information.

The frontend communicates with the backend through REST APIs using HTTP requests and JSON responses. The backend processes requests and interacts with the SQLite database.

## Project Objectives

- To simplify retail billing and shop management.
- To automate inventory and stock management.
- To reduce manual errors in billing operations.
- To maintain customer and supplier records.
- To provide useful sales and business analytics.
- To assist shopkeepers with data-based business insights.
- To improve the efficiency of daily retail operations.

## Future Enhancements

- Integration of a more advanced machine learning-based demand forecasting model.
- Improved multilingual voice billing.
- More accurate handwritten grocery-list recognition.
- Cloud-based database and data backup.
- Mobile application support.
- Advanced business analytics and reporting.

## Conclusion

AI Retail Billing System – SmartBill AI provides an integrated solution for managing essential retail activities through a user-friendly web application. By combining billing, inventory management, customer and supplier management, analytics, and AI-assisted features, the system aims to make retail operations more organised, efficient, and convenient.

**Project Goal:** Smart Billing, Smarter Retail Management.
