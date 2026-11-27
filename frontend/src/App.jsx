import { useCallback, useEffect, useMemo, useState } from "react";
import "./App.css";
import AIShopkeeperAssistant from "./AIShopkeeperAssistant.jsx";

const API = "http://localhost:8000";
const LOW_STOCK_LIMIT = 10;


const NAV_ITEMS = [
  "Dashboard",
  "Billing",
  "Products",
  "Sales",
  "Customers",
  "Suppliers",
  "Returns",
  "Orders / Reordering",
  "AI Insights",
  "AI Shopkeeper Assistant",
  "Analytics",
];

const money = (value) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 2,
  }).format(Number(value) || 0);

const number = (value) => Number(value) || 0;

const getArray = (data) => {
  if (Array.isArray(data)) return data;

  if (Array.isArray(data?.items)) {
    return data.items;
  }

  if (Array.isArray(data?.products)) {
    return data.products;
  }

  if (Array.isArray(data?.customers)) {
    return data.customers;
  }

  if (Array.isArray(data?.invoices)) {
    return data.invoices;
  }

  if (Array.isArray(data?.returns)) {
    return data.returns;
  }

  if (Array.isArray(data?.suppliers)) {
    return data.suppliers;
  }

  if (Array.isArray(data?.supplier_products)) {
    return data.supplier_products;
  }
  if (Array.isArray(data?.reorders)) {
  return data.reorders;
  }
  if (Array.isArray(data?.predictions)) {
  return data.predictions;
  }
  if (Array.isArray(data?.recommendations)){
    return data.recommendations;
  }
  if (Array.isArray(data?.segments)) {
  return data.segments;
  }
  if (Array.isArray(data?.data)) {
    return data.data;
  }

  return [];
};

async function apiRequest(path, options = {}) {
  const response = await fetch(`${API}${path}`, {
    ...options,
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
  });

  const text = await response.text();
  let data = null;

  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = text;
  }

  if (!response.ok) {
    const detail =
      typeof data === "string"
        ? data
        : data?.detail || data?.message || "Request failed";

    throw new Error(detail);
  }

  return data;
}

function Field({ label, children }) {
  return (
    <label className="field">
      <span>{label}</span>
      {children}
    </label>
  );
}

function Notice({ notice }) {
  if (!notice) return null;

  return (
    <div className={`notice ${notice.type}`}>
      {notice.message}
    </div>
  );
}

function StatusPill({ stock }) {
  if (number(stock) <= 0) {
    return <span className="pill danger">Out of Stock</span>;
  }

  if (number(stock) <= LOW_STOCK_LIMIT) {
    return <span className="pill warning">Low Stock</span>;
  }

  return <span className="pill good">In Stock</span>;
}

function StatCard({ label, value }) {
  return (
    <div className="stat-card">
      <p>{label}</p>
      <h2>{value}</h2>
    </div>
  );
}

function EmptyRow({ colSpan, children = "No records found." }) {
  return (
    <tr>
      <td className="empty" colSpan={colSpan}>
        {children}
      </td>
    </tr>
  );
}

export default function App() {
  const [activePage, setActivePage] = useState("Dashboard");
  const [products, setProducts] = useState([]);
  const [customers, setCustomers] = useState([]);
  const [suppliers, setSuppliers] = useState([]);
  const [supplierProducts, setSupplierProducts] = useState([]);
  const [reorders, setReorders] = useState([]);
  const [demandPredictions, setDemandPredictions] = useState([]);
  const [productRecommendations, setProductRecommendations] = useState([]);
  const [wastePredictions, setWastePredictions] = useState([]);
  const [customerSegments, setCustomerSegments] = useState([]);
  const [supplierProductForm, setSupplierProductForm] = useState({
  supplier_id: "",
  product_id: "",
  purchase_price: "",
  });
  const [editingSupplier, setEditingSupplier] = useState(null);

  const [supplierForm, setSupplierForm] = useState({
  name: "",
  company: "",
  phone: "",
  email: "",
  address: "",
  });
  const [invoices, setInvoices] = useState([]);
  const [returns, setReturns] = useState([]);
  const [salesSummary, setSalesSummary] = useState(null);
  const [dailySales, setDailySales] = useState([]);
  const [topProducts, setTopProducts] = useState([]);
  const [paymentMethods, setPaymentMethods] = useState([]);
  const [connected, setConnected] = useState(false);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState(null);

  const [productForm, setProductForm] = useState({
    product_name: "",
    category: "",
    price: "",
    stock: "",
  });
  const [editingProductId, setEditingProductId] = useState(null);
  const [productSearch, setProductSearch] = useState("");
  const [voiceListening, setVoiceListening] = useState(false);
  const [voiceText, setVoiceText] = useState(""); 
  const [stockAdjustmentProduct, setStockAdjustmentProduct] = useState(null);
  const [stockAdjustmentForm, setStockAdjustmentForm] = useState({
  adjustment_type: "add",
  quantity: "1",
  reason: "",
});
  const [customerForm, setCustomerForm] = useState({
    name: "",
    phone: "",
    email: "",
  });
  const [editingCustomerId, setEditingCustomerId] = useState(null);
  const [customerSearch, setCustomerSearch] = useState("");

  const [cart, setCart] = useState([]);
  const [billingCustomer, setBillingCustomer] = useState("");
  const [paymentMethod, setPaymentMethod] = useState("UPI");
  const [discountPercent, setDiscountPercent] = useState("0");
  const [lastInvoice, setLastInvoice] = useState(null);

  // Handwritten grocery-list OCR state
  const [groceryImage, setGroceryImage] = useState(null);
  const [groceryPreview, setGroceryPreview] = useState("");
  const [scanningGrocery, setScanningGrocery] = useState(false);
  const [scannedGroceryItems, setScannedGroceryItems] = useState([]);
  const [unmatchedGroceryLines, setUnmatchedGroceryLines] = useState([]);
  const [groceryRawText, setGroceryRawText] = useState("");

  const [returnForm, setReturnForm] = useState({
    invoice_number: "",
    product_id: "",
    quantity: "1",
    reason: "",
  });

  const [invoiceSearch, setInvoiceSearch] = useState("");

  const showNotice = (message, type = "success") => {
    setNotice({ message, type });
    window.setTimeout(() => setNotice(null), 4500);
  };

  const loadData = useCallback(async (showLoader = true) => {
    if (showLoader) setLoading(true);

    try {
      const results = await Promise.allSettled([
  apiRequest("/api/health"),
  apiRequest("/api/products"),
  apiRequest("/api/customers"),
  apiRequest("/api/invoices"),
  apiRequest("/api/returns"),
  apiRequest("/api/suppliers"),
  apiRequest("/api/supplier-products"),
  apiRequest("/api/reorders"),
  apiRequest("/api/ai/demand-prediction"),
  apiRequest("/api/ai/product-recommendations"),
  apiRequest("/api/sales/summary"),
  apiRequest("/api/sales/daily"),
  apiRequest("/api/sales/top-products"),
  apiRequest("/api/sales/payment-methods"),
  apiRequest("/api/ai/waste-prediction"),
  apiRequest("/api/ai/customer-segmentation"),
]);

     const health = results[0];
     const productResult = results[1];
     const customerResult = results[2];
     const invoiceResult = results[3];
     const returnResult = results[4];
     const supplierResult = results[5];
     const supplierProductResult = results[6];
     const reorderResult = results[7];
     const demandPredictionResult = results[8];
     const productRecommendationResult = results[9];
     const salesSummaryResult = results[10];
     const dailySalesResult = results[11];
     const topProductsResult = results[12];
     const paymentMethodsResult = results[13];
     const wastePredictionResult = results[14];
     const customerSegmentationResult = results[15];

      setConnected(health?.status === "fulfilled");

      if (productResult?.status === "fulfilled") {
        setProducts(getArray(productResult.value));
      }

      if (customerResult?.status === "fulfilled") {
        setCustomers(getArray(customerResult.value));
      }

      if (invoiceResult?.status === "fulfilled") {
        setInvoices(getArray(invoiceResult.value));
      }

      if (returnResult?.status === "fulfilled") {
        setReturns(getArray(returnResult.value));
      }
      if (supplierResult?.status === "fulfilled") {
         setSuppliers(getArray(supplierResult.value));
      }
      if (supplierProductResult?.status === "fulfilled") {
         setSupplierProducts(
          getArray(supplierProductResult.value)
      );
      }
      if (reorderResult?.status === "fulfilled") {
         setReorders(getArray(reorderResult.value));
      }
      if (demandPredictionResult?.status === "fulfilled") {
          setDemandPredictions(getArray(demandPredictionResult.value));
      }
      if (productRecommendationResult?.status === "fulfilled") {
         setProductRecommendations(getArray(productRecommendationResult.value));
      }
      if (wastePredictionResult?.status === "fulfilled") {
           setWastePredictions(getArray(wastePredictionResult.value));
      }
      if (customerSegmentationResult?.status === "fulfilled") {
          setCustomerSegments(getArray(customerSegmentationResult.value));
      }
     
      if (salesSummaryResult?.status === "fulfilled") {
         setSalesSummary(salesSummaryResult.value);
      }

      if (dailySalesResult?.status === "fulfilled") {
        setDailySales(dailySalesResult.value);
      }

      if (topProductsResult?.status === "fulfilled") {
        setTopProducts(topProductsResult.value);
       }

      if (paymentMethodsResult?.status === "fulfilled") {
  setPaymentMethods(paymentMethodsResult.value);
      }

      const failed = results
        .slice(1)
        .filter((result) => result.status === "rejected");

      if (failed.length > 0) {
        console.error("Some API requests failed:", failed);
      }
    } catch (error) {
      setConnected(false);
      showNotice(error.message || "Could not connect to the backend.", "error");
    } finally {
      if (showLoader) setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const totalStock = useMemo(
    () => products.reduce((sum, product) => sum + number(product.stock), 0),
    [products]
  );

  const inventoryValue = useMemo(
    () =>
      products.reduce(
        (sum, product) =>
          sum + number(product.price) * number(product.stock),
        0
      ),
    [products]
  );

  const lowStockProducts = useMemo(
    () => products.filter((product) => number(product.stock) <= LOW_STOCK_LIMIT),
    [products]
  );

  const outOfStockProducts = useMemo(
    () => products.filter((product) => number(product.stock) <= 0),
    [products]
  );

  const totalRevenue = useMemo(
    () =>
      invoices.reduce(
        (sum, invoice) => sum + number(invoice.grand_total),
        0
      ),
    [invoices]
  );

  const cartSubtotal = useMemo(
    () =>
      cart.reduce(
        (sum, item) => sum + number(item.price) * number(item.quantity),
        0
      ),
    [cart]
  );

  const discountAmount = useMemo(() => {
    const percentage = Math.min(
      100,
      Math.max(0, number(discountPercent))
    );
    return (cartSubtotal * percentage) / 100;
  }, [cartSubtotal, discountPercent]);

  const cartTotal = Math.max(0, cartSubtotal - discountAmount);

  const filteredProducts = useMemo(() => {
    const search = productSearch.toLowerCase().trim();

    return products.filter((product) =>
      [
        product.product_id,
        product.product_name,
        product.category,
      ]
        .join(" ")
        .toLowerCase()
        .includes(search)
    );
  }, [products, productSearch]);

  const filteredCustomers = useMemo(() => {
    const search = customerSearch.toLowerCase().trim();

    return customers.filter((customer) =>
      [
        customer.customer_id,
        customer.name,
        customer.phone,
        customer.email,
      ]
        .join(" ")
        .toLowerCase()
        .includes(search)
    );
  }, [customers, customerSearch]);

  const filteredInvoices = useMemo(() => {
    const search = invoiceSearch.toLowerCase().trim();

    return invoices.filter((invoice) =>
      [
        invoice.invoice_number,
        invoice.customer_id,
        invoice.payment_method,
        invoice.invoice_date,
      ]
        .join(" ")
        .toLowerCase()
        .includes(search)
    );
  }, [invoices, invoiceSearch]);

  const resetProductForm = () => {
    setProductForm({
      product_name: "",
      category: "",
      price: "",
      stock: "",
    });
    setEditingProductId(null);
  };

  const saveProduct = async (event) => {
    event.preventDefault();

    const payload = {
      product_name: productForm.product_name.trim(),
      category: productForm.category.trim(),
      price: Number(productForm.price),
      stock: Number(productForm.stock),
    };

    if (
      !payload.product_name ||
      !payload.category ||
      payload.price < 0 ||
      payload.stock < 0 ||
      productForm.price === "" ||
      productForm.stock === ""
    ) {
      showNotice("Enter a valid product name, category, price and stock.", "error");
      return;
    }

    setBusy(true);

    try {
      if (editingProductId !== null) {
        await apiRequest(`/api/products/${editingProductId}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        showNotice("Product updated successfully.");
      } else {
        await apiRequest("/api/products", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        showNotice("Product added successfully.");
      }

      resetProductForm();
      await loadData(false);
    } catch (error) {
      showNotice(error.message || "Could not save product.", "error");
    } finally {
      setBusy(false);
    }
  };

  const editProduct = (product) => {
    setEditingProductId(product.product_id);
    setProductForm({
      product_name: product.product_name || "",
      category: product.category || "",
      price: String(product.price ?? ""),
      stock: String(product.stock ?? ""),
    });

    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const deleteProduct = async (product) => {
    const confirmed = window.confirm(
      `Delete ${product.product_name}? Products used in invoices may not be deletable.`
    );

    if (!confirmed) return;

    setBusy(true);

    try {
      await apiRequest(`/api/products/${product.product_id}`, {
        method: "DELETE",
      });
      showNotice("Product deleted.");
      await loadData(false);
    } catch (error) {
      showNotice(error.message || "Could not delete product.", "error");
    } finally {
      setBusy(false);
    }
  };
  const openStockAdjustment = (product) => {
  setStockAdjustmentProduct(product);
  setStockAdjustmentForm({
    adjustment_type: "add",
    quantity: "1",
    reason: "",
  });
};

const closeStockAdjustment = () => {
  setStockAdjustmentProduct(null);
  setStockAdjustmentForm({
    adjustment_type: "add",
    quantity: "1",
    reason: "",
  });
};

const submitStockAdjustment = async (event) => {
  event.preventDefault();

  if (!stockAdjustmentProduct) return;

  const quantity = Number(stockAdjustmentForm.quantity);
  const reason = stockAdjustmentForm.reason.trim();

  if (!Number.isInteger(quantity) || quantity <= 0) {
    showNotice("Enter a valid quantity.", "error");
    return;
  }

  if (!reason) {
    showNotice("Enter a reason for the stock adjustment.", "error");
    return;
  }

  if (
    stockAdjustmentForm.adjustment_type === "remove" &&
    quantity > number(stockAdjustmentProduct.stock)
  ) {
    showNotice("Cannot remove more stock than available.", "error");
    return;
  }

  setBusy(true);

  try {
    await apiRequest(
      `/api/products/${stockAdjustmentProduct.product_id}/stock-adjustment`,
      {
        method: "POST",
        body: JSON.stringify({
          quantity,
          adjustment_type: stockAdjustmentForm.adjustment_type,
          reason,
        }),
      }
    );

    showNotice("Stock adjusted successfully.");
    closeStockAdjustment();
    await loadData(false);
  } catch (error) {
    showNotice(
      error.message || "Could not adjust stock.",
      "error"
    );
  } finally {
    setBusy(false);
  }
};

  const resetCustomerForm = () => {
    setCustomerForm({ name: "", phone: "", email: "" });
    setEditingCustomerId(null);
  };

  const saveCustomer = async (event) => {
    event.preventDefault();

    const payload = {
      name: customerForm.name.trim(),
      phone: customerForm.phone.trim(),
      email: customerForm.email.trim() || null,
    };

    if (!payload.name || !payload.phone) {
      showNotice("Customer name and phone number are required.", "error");
      return;
    }

    setBusy(true);

    try {
      if (editingCustomerId !== null) {
        await apiRequest(`/api/customers/${editingCustomerId}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        showNotice("Customer updated successfully.");
      } else {
        await apiRequest("/api/customers", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        showNotice("Customer added successfully.");
      }

      resetCustomerForm();
      await loadData(false);
    } catch (error) {
      showNotice(error.message || "Could not save customer.", "error");
    } finally {
      setBusy(false);
    }
  };

  const editCustomer = (customer) => {
    setEditingCustomerId(customer.customer_id);
    setCustomerForm({
      name: customer.name || "",
      phone: customer.phone || "",
      email: customer.email || "",
    });

    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const deleteCustomer = async (customer) => {
    const confirmed = window.confirm(
      `Delete customer ${customer.name}?`
    );

    if (!confirmed) return;

    setBusy(true);

    try {
      await apiRequest(`/api/customers/${encodeURIComponent(customer.customer_id)}`, {
        method: "DELETE",
      });
      showNotice("Customer deleted.");
      await loadData(false);
    } catch (error) {
      showNotice(error.message || "Could not delete customer.", "error");
    } finally {
      setBusy(false);
    }
  };

  const startVoiceBilling = () => {
    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
      showNotice(
        "Voice recognition is not supported in this browser. Please use Chrome or Edge.",
        "error"
      );
      return;
    }

    const recognition = new SpeechRecognition();

    recognition.lang = "en-IN";
    recognition.continuous = false;
    recognition.interimResults = false;

    setVoiceListening(true);
    setVoiceText("");

    recognition.onresult = (event) => {
      const text = event.results[0][0].transcript
        .toLowerCase()
        .trim();

      setVoiceText(text);

      // Clear bill
      if (
        text.includes("clear bill") ||
        text.includes("clear cart")
      ) {
        setCart([]);
        showNotice("Bill cleared.");
        return;
      }

      // Show current bill / total
      if (
        text.includes("what is the total") ||
        text.includes("show current bill") ||
        text.includes("show bill")
      ) {
        showNotice(`Current bill total is ${money(cartTotal)}.`);
        return;
      }

      // Remove product
      if (text.startsWith("remove")) {
        const productName = text
          .replace("remove", "")
          .trim();

        const product = products.find((item) =>
          productName.includes(
            String(item.product_name).toLowerCase()
          )
        );

        if (product) {
          removeFromCart(product.product_id);
          showNotice(`${product.product_name} removed from the bill.`);
        } else {
          showNotice("Product not found.", "error");
        }

        return;
      }

      // Add product
      if (text.startsWith("add")) {
        let command = text.replace("add", "").trim();

        const quantityWords = {
          one: 1,
          two: 2,
          three: 3,
          four: 4,
          five: 5,
          six: 6,
          seven: 7,
          eight: 8,
          nine: 9,
          ten: 10,
        };

        let quantity = 1;

        const numberMatch = command.match(
          /^(one|two|three|four|five|six|seven|eight|nine|ten|\d+)/
        );

        if (numberMatch) {
          quantity = quantityWords[numberMatch[1]]
            || Number(numberMatch[1])
            || 1;

          command = command
            .replace(numberMatch[0], "")
            .trim();
        }

        command = command
          .replace(
            /^(packet|packets|piece|pieces|bottle|bottles|bag|bags|box|boxes)\s+/,
            ""
          )
          .trim();

        const product = products.find((item) =>
          command.includes(
            String(item.product_name).toLowerCase()
          )
        );

        if (!product) {
          showNotice("Product not found.", "error");
          return;
        }

        for (let i = 0; i < quantity; i++) {
          addToCart(product);
        }

        showNotice(
          `Added ${quantity} ${product.product_name} to the bill.`
        );

        return;
      }

      showNotice(
        "Command not recognized. Try: Add two milk."
      );
    };

    recognition.onerror = () => {
      showNotice("Could not understand the voice command.", "error");
    };

    recognition.onend = () => {
      setVoiceListening(false);
    };

    recognition.start();
  };

  const addToCart = (product) => {
    if (number(product.stock) <= 0) {
      showNotice("This product is out of stock.", "error");
      return;
    }

    setCart((current) => {
      const existing = current.find(
        (item) => item.product_id === product.product_id
      );

      if (existing) {
        if (number(existing.quantity) >= number(product.stock)) {
          showNotice("You cannot add more than the available stock.", "error");
          return current;
        }

        return current.map((item) =>
          item.product_id === product.product_id
            ? { ...item, quantity: number(item.quantity) + 1 }
            : item
        );
      }

      return [
        ...current,
        {
          product_id: product.product_id,
          product_name: product.product_name,
          price: number(product.price),
          stock: number(product.stock),
          quantity: 1,
        },
      ];
    });
  };

  const changeCartQuantity = (productId, quantityValue) => {
    const quantity = Math.floor(Number(quantityValue));

    if (!Number.isFinite(quantity) || quantity < 1) {
      setCart((current) =>
        current.filter((item) => item.product_id !== productId)
      );
      return;
    }

    setCart((current) =>
      current.map((item) => {
        if (item.product_id !== productId) return item;

        return {
          ...item,
          quantity: Math.min(quantity, number(item.stock)),
        };
      })
    );
  };

  const removeFromCart = (productId) => {
    setCart((current) =>
      current.filter((item) => item.product_id !== productId)
    );
  };

  const handleGroceryImageChange = (event) => {
    const file = event.target.files?.[0] || null;
    setGroceryImage(file);
    setScannedGroceryItems([]);
    setUnmatchedGroceryLines([]);
    setGroceryRawText("");

    if (groceryPreview) URL.revokeObjectURL(groceryPreview);
    setGroceryPreview(file ? URL.createObjectURL(file) : "");
  };

  const scanGroceryList = async () => {
    if (!groceryImage) {
      showNotice("Please choose a grocery-list image first.", "error");
      return;
    }

    const formData = new FormData();
    formData.append("image", groceryImage);

    setScanningGrocery(true);
    setScannedGroceryItems([]);
    setUnmatchedGroceryLines([]);

    try {
      const response = await fetch(`${API}/api/ai/grocery-list/scan`, {
        method: "POST",
        credentials: "include",
        body: formData,
      });

      const responseText = await response.text();
      let result;
      try {
        result = responseText ? JSON.parse(responseText) : {};
      } catch {
        result = { detail: responseText };
      }

      if (!response.ok) {
        throw new Error(
          result?.detail || result?.message || "Could not scan the grocery list."
        );
      }

      const detectedItems = Array.isArray(result?.items) ? result.items : [];
      setGroceryRawText(result?.raw_text || "");
      setScannedGroceryItems(
        detectedItems.map((item, index) => ({
          ...item,
          quantity: Math.max(1, Number(item.quantity) || 1),
          selected: true,
          scan_key: `${item.product_id}-${index}`,
        }))
      );
      setUnmatchedGroceryLines(
        Array.isArray(result?.unmatched_lines) ? result.unmatched_lines : []
      );

      if (detectedItems.length === 0) {
        showNotice(
          "Scan completed, but no inventory products were matched. Check the extracted text below.",
          "error"
        );
      } else {
        showNotice(`Scan complete. Found ${detectedItems.length} matched product(s).`);
      }
    } catch (error) {
      showNotice(error.message || "Grocery-list scan failed.", "error");
    } finally {
      setScanningGrocery(false);
    }
  };

  const updateScannedGroceryItem = (scanKey, changes) => {
    setScannedGroceryItems((current) =>
      current.map((item) =>
        item.scan_key === scanKey ? { ...item, ...changes } : item
      )
    );
  };

  const addSelectedGroceryItemsToCart = () => {
    const selectedItems = scannedGroceryItems.filter((item) => item.selected);

    if (selectedItems.length === 0) {
      showNotice("Select at least one matched grocery item.", "error");
      return;
    }

    const validItems = selectedItems.filter((item) => {
      const quantity = Math.floor(Number(item.quantity));
      if (!Number.isInteger(quantity) || quantity < 1) return false;
      if (Number(item.stock) < quantity) return false;
      return products.some(
        (product) => String(product.product_id) === String(item.product_id)
      );
    });

    if (validItems.length !== selectedItems.length) {
      showNotice(
        "Some selected items have invalid quantities, insufficient stock, or are no longer in inventory. Correct them before adding.",
        "error"
      );
      return;
    }

    setCart((current) => {
      const updated = [...current];

      validItems.forEach((scannedItem) => {
        const product = products.find(
          (item) => String(item.product_id) === String(scannedItem.product_id)
        );
        if (!product) return;

        const existingIndex = updated.findIndex(
          (item) => String(item.product_id) === String(product.product_id)
        );
        const requestedQuantity = Math.floor(Number(scannedItem.quantity));

        if (existingIndex >= 0) {
          const nextQuantity =
            Number(updated[existingIndex].quantity) + requestedQuantity;
          if (nextQuantity > Number(product.stock)) {
            showNotice(
              `Not enough stock for ${product.product_name}.`,
              "error"
            );
            return;
          }
          updated[existingIndex] = {
            ...updated[existingIndex],
            quantity: nextQuantity,
          };
        } else {
          updated.push({
            product_id: product.product_id,
            product_name: product.product_name,
            price: Number(product.price) || 0,
            stock: Number(product.stock) || 0,
            quantity: requestedQuantity,
          });
        }
      });

      return updated;
    });

    setScannedGroceryItems((current) =>
      current.map((item) => ({ ...item, selected: false }))
    );
    showNotice("Selected grocery items were added to the billing cart.");
  };

  const checkout = async () => {
    if (!billingCustomer) {
      showNotice("Please select a customer before checkout.", "error");
      return;
    }

    if (cart.length === 0) {
      showNotice("Add at least one product to the bill.", "error");
      return;
    }

    const payload = {
      customer_id: billingCustomer,
      payment_method: paymentMethod,
      items: cart.map((item) => ({
        product_id: item.product_id,
        quantity: number(item.quantity),
      })),
      discount_percent: Math.min(
        100,
        Math.max(0, number(discountPercent))
      ),
    };

    setBusy(true);

    try {
      const result = await apiRequest("/api/checkout", {
        method: "POST",
        body: JSON.stringify(payload),
      });

      setLastInvoice(result);
      setCart([]);
      setDiscountPercent("0");
      showNotice("Checkout completed. Invoice created successfully.");
      await loadData(false);
    } catch (error) {
      showNotice(error.message || "Checkout failed.", "error");
    } finally {
      setBusy(false);
    }
  };

  const submitReturn = async (event) => {
    event.preventDefault();

    const payload = {
      invoice_number: returnForm.invoice_number.trim(),
      product_id: Number(returnForm.product_id),
      quantity: Number(returnForm.quantity),
      reason: returnForm.reason.trim() || null,
    };

    if (
      !payload.invoice_number ||
      !payload.product_id ||
      !Number.isInteger(payload.quantity) ||
      payload.quantity < 1
    ) {
      showNotice("Enter a valid invoice number, product and quantity.", "error");
      return;
    }

    setBusy(true);

    try {
      await apiRequest("/api/returns", {
        method: "POST",
        body: JSON.stringify(payload),
      });

      setReturnForm({
        invoice_number: "",
        product_id: "",
        quantity: "1",
        reason: "",
      });

      showNotice("Return recorded. Stock and refund have been updated.");
      await loadData(false);
    } catch (error) {
      showNotice(error.message || "Could not process return.", "error");
    } finally {
      setBusy(false);
    }
  };

  const printInvoice = () => {
    if (!lastInvoice) return;
    window.print();
  };

  const renderDashboard = () => (
    <>
      <div className="stats">
        <StatCard label="Total Products" value={products.length} />
        <StatCard label="Total Stock" value={totalStock} />
        <StatCard label="Inventory Value" value={money(inventoryValue)} />
        <StatCard
          label="System Status"
          value={connected ? "Connected" : "Disconnected"}
        />
      </div>

      <section className="content-card">
        <div className="section-heading">
          <div>
            <h2>Product Inventory</h2>
            <p>Current stock levels and product availability.</p>
          </div>
          <button
            className="button secondary"
            onClick={() => setActivePage("Products")}
          >
            Manage Products
          </button>
        </div>

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Product</th>
                <th>Category</th>
                <th>Price</th>
                <th>Stock</th>
                <th>Stock Alert</th>
              </tr>
            </thead>
            <tbody>
              {products.length === 0 ? (
                <EmptyRow colSpan={6}>
                  {loading ? "Loading products..." : "No products found."}
                </EmptyRow>
              ) : (
                products.map((product) => (
                  <tr key={product.product_id}>
                    <td>{product.product_id}</td>
                    <td>{product.product_name}</td>
                    <td>{product.category}</td>
                    <td>{money(product.price)}</td>
                    <td>{product.stock}</td>
                    <td><StatusPill stock={product.stock} /></td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </section>

      <section className="content-card">
        <h2>Stock Summary</h2>
        <div className="alert-grid">
          <div className="alert-box good">
            <span>In Stock</span>
            <strong>
              {products.filter((p) => number(p.stock) > LOW_STOCK_LIMIT).length}
            </strong>
            <small>Products</small>
          </div>

          <div className="alert-box warning">
            <span>Low Stock</span>
            <strong>
              {
                products.filter(
                  (p) => number(p.stock) > 0 && number(p.stock) <= LOW_STOCK_LIMIT
                ).length
              }
            </strong>
            <small>Products with 10 or fewer units</small>
          </div>

          <div className="alert-box danger">
            <span>Out of Stock</span>
            <strong>{outOfStockProducts.length}</strong>
            <small>Products</small>
          </div>
        </div>

        {lowStockProducts.length > 0 && (
          <>
            <h2>Stock Alerts</h2>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Product</th>
                    <th>Current Stock</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {lowStockProducts.map((product) => (
                    <tr key={product.product_id}>
                      <td>{product.product_name}</td>
                      <td>{product.stock}</td>
                      <td><StatusPill stock={product.stock} /></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </section>
    </>
  );
  
  const renderProducts = () => (
    <>
      <section className="content-card">
        <h2>{editingProductId !== null ? "Edit Product" : "Add Product"}</h2>

        <form onSubmit={saveProduct}>
          <div className="form-grid">
            <Field label="Product Name">
              <input
                value={productForm.product_name}
                onChange={(event) =>
                  setProductForm({
                    ...productForm,
                    product_name: event.target.value,
                  })
                }
                placeholder="Enter product name"
                required
              />
            </Field>

            <Field label="Category">
              <input
                value={productForm.category}
                onChange={(event) =>
                  setProductForm({
                    ...productForm,
                    category: event.target.value,
                  })
                }
                placeholder="e.g. Grocery"
                required
              />
            </Field>

            <Field label="Price (₹)">
              <input
                type="number"
                min="0"
                step="0.01"
                value={productForm.price}
                onChange={(event) =>
                  setProductForm({
                    ...productForm,
                    price: event.target.value,
                  })
                }
                required
              />
            </Field>

            <Field label="Stock Quantity">
              <input
                type="number"
                min="0"
                step="1"
                value={productForm.stock}
                onChange={(event) =>
                  setProductForm({
                    ...productForm,
                    stock: event.target.value,
                  })
                }
                required
              />
            </Field>
          </div>

          <div className="form-actions" style={{ marginTop: 18 }}>
            <button className="button" type="submit" disabled={busy}>
              {busy
                ? "Saving..."
                : editingProductId !== null
                ? "Update Product"
                : "Add Product"}
            </button>

            {editingProductId !== null && (
              <button
                className="button secondary"
                type="button"
                onClick={resetProductForm}
              >
                Cancel Edit
              </button>
            )}
          </div>
        </form>
      </section>

      <section className="content-card">
        <div className="section-heading">
          <div>
            <h2>Products</h2>
            <p>Manage product details, prices and stock.</p>
          </div>
          <input
            aria-label="Search products"
            placeholder="Search products..."
            value={productSearch}
            onChange={(event) => setProductSearch(event.target.value)}
          />
        </div>

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Product</th>
                <th>Category</th>
                <th>Price</th>
                <th>Stock</th>
                <th>Alert</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {filteredProducts.length === 0 ? (
                <EmptyRow colSpan={7}>No matching products.</EmptyRow>
              ) : (
                filteredProducts.map((product) => (
                  <tr key={product.product_id}>
                    <td>{product.product_id}</td>
                    <td>{product.product_name}</td>
                    <td>{product.category}</td>
                    <td>{money(product.price)}</td>
                    <td>{product.stock}</td>
                    <td><StatusPill stock={product.stock} /></td>
                    <td>
  <div className="actions">
    <button
      className="button secondary small"
      onClick={() => editProduct(product)}
    >
      Edit
    </button>

    <button
      className="button small"
      onClick={() => openStockAdjustment(product)}
      disabled={busy}
    >
      Adjust Stock
    </button>

    <button
      className="button small danger-button"
      onClick={() => deleteProduct(product)}
      disabled={busy}
    >
      Delete
    </button>
  </div>
</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </section>

      {stockAdjustmentProduct && (
        <section className="content-card">
          <div className="section-heading">
            <div>
              <h2>Adjust Stock</h2>
              <p>
                Update stock for{" "}
                <strong>{stockAdjustmentProduct.product_name}</strong>
              </p>
            </div>
          </div>

          <form onSubmit={submitStockAdjustment}>
            <div className="form-grid">
              <Field label="Current Stock">
                <input
                  value={stockAdjustmentProduct.stock}
                  readOnly
                />
              </Field>

              <Field label="Action">
                <select
                  value={stockAdjustmentForm.adjustment_type}
                  onChange={(event) =>
                    setStockAdjustmentForm({
                      ...stockAdjustmentForm,
                      adjustment_type: event.target.value,
                    })
                  }
                >
                  <option value="add">Add Stock</option>
                  <option value="remove">Remove Stock</option>
                </select>
              </Field>

              <Field label="Quantity">
                <input
                  type="number"
                  min="1"
                  step="1"
                  value={stockAdjustmentForm.quantity}
                  onChange={(event) =>
                    setStockAdjustmentForm({
                      ...stockAdjustmentForm,
                      quantity: event.target.value,
                    })
                  }
                  required
                />
              </Field>

              <Field label="Reason">
                <input
                  value={stockAdjustmentForm.reason}
                  onChange={(event) =>
                    setStockAdjustmentForm({
                      ...stockAdjustmentForm,
                      reason: event.target.value,
                    })
                  }
                  placeholder="e.g. New Purchase"
                  required
                />
              </Field>
            </div>

            <div className="form-actions" style={{ marginTop: 18 }}>
              <button
                className="button"
                type="submit"
                disabled={busy}
              >
                {busy ? "Updating..." : "Update Stock"}
              </button>

              <button
                className="button secondary"
                type="button"
                onClick={closeStockAdjustment}
                disabled={busy}
              >
                Cancel
              </button>
            </div>
          </form>
        </section>
      )}
    </>
  );

const renderSuppliers = () => {
  return (
    <>
      {/* SUPPLIER LIST */}
      <section className="content-card">
        <div className="section-heading">
          <div>
            <h2>Suppliers</h2>
            <p>Manage your retail suppliers and contact information.</p>
          </div>
        </div>

        {suppliers.length === 0 ? (
          <p className="page-description">
            No suppliers found.
          </p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Supplier ID</th>
                  <th>Name</th>
                  <th>Company</th>
                  <th>Phone</th>
                  <th>Email</th>
                  <th>Address</th>
                  <th>Actions</th>
                </tr>
              </thead>

              <tbody>
                {suppliers.map((supplier) => (
                  <tr key={supplier.supplier_id}>
                    <td>{supplier.supplier_id}</td>
                    <td>{supplier.name}</td>
                    <td>{supplier.company}</td>
                    <td>{supplier.phone}</td>
                    <td>{supplier.email || "-"}</td>
                    <td>{supplier.address || "-"}</td>
                    <td>
  <button
    className="button secondary small"
    onClick={() => {
      setEditingSupplier(supplier);

      setSupplierForm({
        name: supplier.name || "",
        company: supplier.company || "",
        phone: supplier.phone || "",
        email: supplier.email || "",
        address: supplier.address || "",
      });
    }}
  >
    Edit
  </button>

  <button
    className="button danger small"
    style={{ marginLeft: 8 }}
    onClick={async () => {
      const confirmed = window.confirm(
        `Are you sure you want to delete ${supplier.name}?`
      );

      if (!confirmed) return;

      setBusy(true);

      try {
        await apiRequest(
          `/api/suppliers/${supplier.supplier_id}`,
          {
            method: "DELETE",
          }
        );

        showNotice("Supplier deleted successfully.");

        if (
          editingSupplier &&
          editingSupplier.supplier_id === supplier.supplier_id
        ) {
          setEditingSupplier(null);
        }

        await loadData(false);
      } catch (error) {
        showNotice(
          error.message || "Could not delete supplier.",
          "error"
        );
      } finally {
        setBusy(false);
      }
    }}
    disabled={busy}
  >
    Delete
  </button>
</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* EDIT SUPPLIER */}
      {editingSupplier && (
        <section className="content-card">
          <div className="section-heading">
            <div>
              <h2>Edit Supplier</h2>
              <p>
                Update details for{" "}
                <strong>{editingSupplier.name}</strong>
              </p>
            </div>
          </div>

          <form
            onSubmit={async (event) => {
              event.preventDefault();

              setBusy(true);

              try {
                await apiRequest(
                  `/api/suppliers/${editingSupplier.supplier_id}`,
                  {
                    method: "PUT",
                    body: JSON.stringify({
                      name: supplierForm.name.trim(),
                      company: supplierForm.company.trim(),
                      phone: supplierForm.phone.trim(),
                      email:
                        supplierForm.email.trim() || null,
                      address:
                        supplierForm.address.trim() || null,
                    }),
                  }
                );

                showNotice(
                  "Supplier updated successfully."
                );

                setEditingSupplier(null);

                setSupplierForm({
                  name: "",
                  company: "",
                  phone: "",
                  email: "",
                  address: "",
                });

                await loadData(false);
              } catch (error) {
                showNotice(
                  error.message ||
                    "Could not update supplier.",
                  "error"
                );
              } finally {
                setBusy(false);
              }
            }}
          >
            <div className="form-grid">
              <Field label="Supplier Name">
                <input
                  value={supplierForm.name}
                  onChange={(event) =>
                    setSupplierForm({
                      ...supplierForm,
                      name: event.target.value,
                    })
                  }
                  required
                />
              </Field>

              <Field label="Company">
                <input
                  value={supplierForm.company}
                  onChange={(event) =>
                    setSupplierForm({
                      ...supplierForm,
                      company: event.target.value,
                    })
                  }
                  required
                />
              </Field>

              <Field label="Phone">
                <input
                  value={supplierForm.phone}
                  onChange={(event) =>
                    setSupplierForm({
                      ...supplierForm,
                      phone: event.target.value,
                    })
                  }
                  required
                />
              </Field>

              <Field label="Email">
                <input
                  type="email"
                  value={supplierForm.email}
                  onChange={(event) =>
                    setSupplierForm({
                      ...supplierForm,
                      email: event.target.value,
                    })
                  }
                />
              </Field>

              <Field label="Address">
                <input
                  value={supplierForm.address}
                  onChange={(event) =>
                    setSupplierForm({
                      ...supplierForm,
                      address: event.target.value,
                    })
                  }
                />
              </Field>
            </div>

            <div
              className="form-actions"
              style={{ marginTop: 18 }}
            >
              <button
                className="button"
                type="submit"
                disabled={busy}
              >
                {busy
                  ? "Updating..."
                  : "Update Supplier"}
              </button>

              <button
                className="button secondary"
                type="button"
                onClick={() =>
                  setEditingSupplier(null)
                }
                disabled={busy}
              >
                Cancel
              </button>
            </div>
          </form>
        </section>
      )}

      {/* ADD SUPPLIER */}
      <section className="content-card">
        <div className="section-heading">
          <div>
            <h2>Add Supplier</h2>
            <p>Add a new supplier to your store.</p>
          </div>
        </div>

        <form
          onSubmit={async (event) => {
            event.preventDefault();

            const form = event.currentTarget;
            const formData = new FormData(form);

            const payload = {
              name: String(
                formData.get("name") || ""
              ).trim(),

              company: String(
                formData.get("company") || ""
              ).trim(),

              phone: String(
                formData.get("phone") || ""
              ).trim(),

              email:
                String(
                  formData.get("email") || ""
                ).trim() || null,

              address:
                String(
                  formData.get("address") || ""
                ).trim() || null,
            };

            if (
              !payload.name ||
              !payload.company ||
              !payload.phone
            ) {
              showNotice(
                "Name, company and phone are required.",
                "error"
              );
              return;
            }

            setBusy(true);

            try {
              await apiRequest("/api/suppliers", {
                method: "POST",
                body: JSON.stringify(payload),
              });

              showNotice(
                "Supplier added successfully."
              );

              form.reset();

              await loadData(false);
            } catch (error) {
              showNotice(
                error.message ||
                  "Could not add supplier.",
                "error"
              );
            } finally {
              setBusy(false);
            }
          }}
        >
          <div className="form-grid">
            <Field label="Supplier Name">
              <input
                name="name"
                placeholder="Enter supplier name"
                required
              />
            </Field>

            <Field label="Company">
              <input
                name="company"
                placeholder="Enter company name"
                required
              />
            </Field>

            <Field label="Phone">
              <input
                name="phone"
                placeholder="Enter phone number"
                required
              />
            </Field>

            <Field label="Email">
              <input
                name="email"
                type="email"
                placeholder="supplier@example.com"
              />
            </Field>

            <Field label="Address">
              <input
                name="address"
                placeholder="Enter supplier address"
              />
            </Field>
          </div>

          <div
            className="form-actions"
            style={{ marginTop: 18 }}
          >
            <button
              className="button"
              type="submit"
              disabled={busy}
            >
              {busy ? "Adding..." : "Add Supplier"}
            </button>
          </div>
        </form>
      </section>

      {/* PRODUCTS SUPPLIED */}
      <section className="content-card">
        <div className="section-heading">
          <div>
            <h2>Products Supplied</h2>
            <p>
              Assign products to suppliers and record
              their purchase prices.
            </p>
          </div>
        </div>

        <form
          onSubmit={async (event) => {
            event.preventDefault();

            if (
              !supplierProductForm.supplier_id ||
              !supplierProductForm.product_id ||
              supplierProductForm.purchase_price === ""
            ) {
              showNotice(
                "Select a supplier, product and purchase price.",
                "error"
              );
              return;
            }

            setBusy(true);

            try {
              await apiRequest(
                "/api/supplier-products",
                {
                  method: "POST",
                  body: JSON.stringify({
                    supplier_id: Number(
                      supplierProductForm.supplier_id
                    ),
                    product_id: Number(
                      supplierProductForm.product_id
                    ),
                    purchase_price: Number(
                      supplierProductForm.purchase_price
                    ),
                  }),
                }
              );

              showNotice(
                "Product assigned to supplier successfully."
              );

              setSupplierProductForm({
                supplier_id: "",
                product_id: "",
                purchase_price: "",
              });

              await loadData(false);
            } catch (error) {
              showNotice(
                error.message ||
                  "Could not assign product to supplier.",
                "error"
              );
            } finally {
              setBusy(false);
            }
          }}
        >
          <div className="form-grid">
            <Field label="Supplier">
              <select
                value={
                  supplierProductForm.supplier_id
                }
                onChange={(event) =>
                  setSupplierProductForm({
                    ...supplierProductForm,
                    supplier_id:
                      event.target.value,
                  })
                }
                required
              >
                <option value="">
                  Select supplier
                </option>

                {suppliers.map((supplier) => (
                  <option
                    key={supplier.supplier_id}
                    value={supplier.supplier_id}
                  >
                    {supplier.name}
                    {supplier.company
                      ? ` - ${supplier.company}`
                      : ""}
                  </option>
                ))}
              </select>
            </Field>

            <Field label="Product">
              <select
                value={
                  supplierProductForm.product_id
                }
                onChange={(event) =>
                  setSupplierProductForm({
                    ...supplierProductForm,
                    product_id:
                      event.target.value,
                  })
                }
                required
              >
                <option value="">
                  Select product
                </option>

                {products.map((product) => (
                  <option
                    key={product.product_id}
                    value={product.product_id}
                  >
                    {product.product_name}
                  </option>
                ))}
              </select>
            </Field>

            <Field label="Purchase Price (₹)">
              <input
                type="number"
                min="0"
                step="0.01"
                placeholder="Enter purchase price"
                value={
                  supplierProductForm.purchase_price
                }
                onChange={(event) =>
                  setSupplierProductForm({
                    ...supplierProductForm,
                    purchase_price:
                      event.target.value,
                  })
                }
                required
              />
            </Field>
          </div>

          <div
            className="form-actions"
            style={{ marginTop: 18 }}
          >
            <button
              className="button"
              type="submit"
              disabled={busy}
            >
              {busy
                ? "Assigning..."
                : "Assign Product"}
            </button>
          </div>
        </form>
      </section>
    </>
  );
};
  const renderCustomers = () => (
    <>
      <section className="content-card">
        <h2>{editingCustomerId !== null ? "Edit Customer" : "Add Customer"}</h2>

        <form onSubmit={saveCustomer}>
          <div className="form-grid">
            <Field label="Customer Name">
              <input
                value={customerForm.name}
                onChange={(event) =>
                  setCustomerForm({
                    ...customerForm,
                    name: event.target.value,
                  })
                }
                placeholder="Enter customer name"
                required
              />
            </Field>

            <Field label="Phone Number">
              <input
                value={customerForm.phone}
                onChange={(event) =>
                  setCustomerForm({
                    ...customerForm,
                    phone: event.target.value,
                  })
                }
                placeholder="Enter phone number"
                required
              />
            </Field>

            <Field label="Email (optional)">
              <input
                type="email"
                value={customerForm.email}
                onChange={(event) =>
                  setCustomerForm({
                    ...customerForm,
                    email: event.target.value,
                  })
                }
                placeholder="customer@example.com"
              />
            </Field>
          </div>

          <div className="form-actions" style={{ marginTop: 18 }}>
            <button className="button" type="submit" disabled={busy}>
              {busy
                ? "Saving..."
                : editingCustomerId !== null
                ? "Update Customer"
                : "Add Customer"}
            </button>

            {editingCustomerId !== null && (
              <button
                className="button secondary"
                type="button"
                onClick={resetCustomerForm}
              >
                Cancel Edit
              </button>
            )}
          </div>
        </form>
      </section>

      <section className="content-card">
        <div className="section-heading">
          <div>
            <h2>Customer Directory</h2>
            <p>{customers.length} registered customers</p>
          </div>
          <input
            aria-label="Search customers"
            placeholder="Search customers..."
            value={customerSearch}
            onChange={(event) => setCustomerSearch(event.target.value)}
          />
        </div>

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Customer ID</th>
                <th>Name</th>
                <th>Phone</th>
                <th>Email</th>
                <th>Joined</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {filteredCustomers.length === 0 ? (
                <EmptyRow colSpan={6}>No matching customers.</EmptyRow>
              ) : (
                filteredCustomers.map((customer) => (
                  <tr key={customer.customer_id}>
                    <td>{customer.customer_id}</td>
                    <td>{customer.name}</td>
                    <td>{customer.phone}</td>
                    <td>{customer.email || "—"}</td>
                    <td>{customer.created_at || "—"}</td>
                    <td>
                      <div className="actions">
                        <button
                          className="button secondary small"
                          onClick={() => editCustomer(customer)}
                        >
                          Edit
                        </button>
                        <button
                          className="button small danger-button"
                          onClick={() => deleteCustomer(customer)}
                          disabled={busy}
                        >
                          Delete
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </section>
    </>
  );

  const renderBilling = () => (
    <>
      <section className="content-card">
        <div className="section-heading">
  <div>
    <h2>Create Bill</h2>
    <p>Select a customer and add products to the cart.</p>
  </div>

  <button
    className="button"
    onClick={startVoiceBilling}
    disabled={voiceListening}
  >
    {voiceListening ? "🎤 Listening..." : "🎤 Voice Billing"}
  </button>
</div>

        <div className="form-grid billing-fields">
          {voiceText && (
  <div className="alert-box good">
    <span>Voice Command</span>
    <strong>{voiceText}</strong>
  </div>
)}
          <Field label="Customer">
            <select
              value={billingCustomer}
              onChange={(event) => setBillingCustomer(event.target.value)}
              required
            >
              <option value="">Select customer</option>
              {customers.map((customer) => (
                <option
                  key={customer.customer_id}
                  value={customer.customer_id}
                >
                  {customer.name} — {customer.phone}
                </option>
              ))}
            </select>
          </Field>

          <Field label="Payment Method">
            <select
              value={paymentMethod}
              onChange={(event) => setPaymentMethod(event.target.value)}
            >
              <option value="UPI">UPI</option>
              <option value="Cash">Cash</option>
              <option value="Card">Card</option>
            </select>
          </Field>

          <Field label="Discount (%)">
            <input
              type="number"
              min="0"
              max="100"
              step="0.01"
              value={discountPercent}
              onChange={(event) => setDiscountPercent(event.target.value)}
            />
          </Field>
        </div>

        <section className="content-card grocery-ocr-card">
          <div className="section-heading">
            <div>
              <h2>Handwritten Grocery List Scanner</h2>
              <p>Upload a handwritten list, scan it, review the matches, and add selected products to the bill.</p>
            </div>
          </div>

          <div className="form-grid">
            <Field label="Choose Grocery List Image (JPG, PNG or WEBP)">
              <input
                type="file"
                accept="image/jpeg,image/png,image/webp"
                onChange={handleGroceryImageChange}
                disabled={scanningGrocery || busy}
              />
            </Field>
          </div>

          {groceryPreview && (
            <div style={{ marginTop: 14 }}>
              <img
                src={groceryPreview}
                alt="Selected handwritten grocery list"
                style={{
                  display: "block",
                  maxWidth: "100%",
                  maxHeight: 260,
                  objectFit: "contain",
                  borderRadius: 10,
                  border: "1px solid #ddd",
                }}
              />
            </div>
          )}

          <div className="form-actions" style={{ marginTop: 16 }}>
            <button
              className="button"
              type="button"
              onClick={scanGroceryList}
              disabled={!groceryImage || scanningGrocery || busy}
            >
              {scanningGrocery ? "Scanning list..." : "Scan Grocery List"}
            </button>
            <button
              className="button secondary"
              type="button"
              disabled={scanningGrocery}
              onClick={() => {
                if (groceryPreview) URL.revokeObjectURL(groceryPreview);
                setGroceryImage(null);
                setGroceryPreview("");
                setScannedGroceryItems([]);
                setUnmatchedGroceryLines([]);
                setGroceryRawText("");
              }}
            >
              Clear
            </button>
          </div>

          {scannedGroceryItems.length > 0 && (
            <div style={{ marginTop: 22 }}>
              <h3>Review Matched Products</h3>
              <p className="page-description">
                Confirm the product and quantity. Only selected items will be added to the cart.
              </p>
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Select</th>
                      <th>Product</th>
                      <th>Recognized Text</th>
                      <th>Quantity</th>
                      <th>Price</th>
                      <th>Stock</th>
                      <th>Match</th>
                    </tr>
                  </thead>
                  <tbody>
                    {scannedGroceryItems.map((item) => {
                      const enoughStock = Number(item.stock) >= Number(item.quantity);
                      return (
                        <tr key={item.scan_key}>
                          <td>
                            <input
                              type="checkbox"
                              checked={Boolean(item.selected)}
                              onChange={(event) =>
                                updateScannedGroceryItem(item.scan_key, {
                                  selected: event.target.checked,
                                })
                              }
                              aria-label={`Select ${item.product_name}`}
                            />
                          </td>
                          <td>{item.product_name}</td>
                          <td>{item.recognized_text || "—"}</td>
                          <td>
                            <input
                              className="qty-input"
                              type="number"
                              min="1"
                              step="1"
                              value={item.quantity}
                              onChange={(event) =>
                                updateScannedGroceryItem(item.scan_key, {
                                  quantity: event.target.value,
                                })
                              }
                            />
                          </td>
                          <td>{money(item.price)}</td>
                          <td>{item.stock}</td>
                          <td>
                            <span className={`pill ${enoughStock ? "good" : "danger"}`}>
                              {enoughStock ? `${Math.round(Number(item.confidence || 0) * 100)}% match` : "Insufficient stock"}
                            </span>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
              <button
                className="button"
                type="button"
                style={{ marginTop: 14 }}
                onClick={addSelectedGroceryItemsToCart}
                disabled={busy || scanningGrocery}
              >
                Add Selected Items to Billing Cart
              </button>
            </div>
          )}

          {unmatchedGroceryLines.length > 0 && (
            <div className="alert-box warning" style={{ marginTop: 18 }}>
              <strong>Items not matched with inventory</strong>
              <ul>
                {unmatchedGroceryLines.map((line, index) => (
                  <li key={`${line.text}-${index}`}>
                    {line.text} (quantity detected: {line.suggested_quantity || 1})
                  </li>
                ))}
              </ul>
            </div>
          )}

          {groceryRawText && (
            <details style={{ marginTop: 16 }}>
              <summary>View all text extracted by OCR</summary>
              <pre style={{ whiteSpace: "pre-wrap", marginTop: 8 }}>{groceryRawText}</pre>
            </details>
          )}
        </section>

        <h2>Available Products</h2>

        <div className="product-picker">
          {products.map((product) => (
            <div className="pick-card" key={product.product_id}>
              <div>
                <span className="muted">{product.category}</span>
                <h3>{product.product_name}</h3>
                <p>{money(product.price)} per unit</p>
              </div>

              <div className="pick-bottom">
                <span>Stock: {product.stock}</span>
                <strong>{money(product.price)}</strong>
              </div>

              <button
                className="button"
                onClick={() => addToCart(product)}
                disabled={busy || number(product.stock) <= 0}
              >
                {number(product.stock) <= 0 ? "Out of Stock" : "Add to Bill"}
              </button>
            </div>
          ))}
        </div>
      </section>

      <section className="content-card">
        <div className="section-heading">
          <div>
            <h2>Current Bill</h2>
            <p>{cart.length} product type(s) in your cart</p>
          </div>
          {cart.length > 0 && (
            <button
              className="button secondary"
              onClick={() => setCart([])}
            >
              Clear Cart
            </button>
          )}
        </div>

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Product</th>
                <th>Price</th>
                <th>Quantity</th>
                <th>Total</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {cart.length === 0 ? (
                <EmptyRow colSpan={5}>
                  Your cart is empty. Add products above.
                </EmptyRow>
              ) : (
                cart.map((item) => (
                  <tr key={item.product_id}>
                    <td>{item.product_name}</td>
                    <td>{money(item.price)}</td>
                    <td>
                      <input
                        className="qty-input"
                        type="number"
                        min="1"
                        max={item.stock}
                        value={item.quantity}
                        onChange={(event) =>
                          changeCartQuantity(
                            item.product_id,
                            event.target.value
                          )
                        }
                      />
                    </td>
                    <td>{money(item.price * item.quantity)}</td>
                    <td>
                      <button
                        className="button small danger-button"
                        onClick={() => removeFromCart(item.product_id)}
                      >
                        Remove
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        <div className="bill-total">
          <div>
            <span>Subtotal</span>
            <strong>{money(cartSubtotal)}</strong>
          </div>
          <div>
            <span>Discount ({number(discountPercent)}%)</span>
            <strong>− {money(discountAmount)}</strong>
          </div>
          <div className="grand-total">
            <span>Grand Total</span>
            <strong>{money(cartTotal)}</strong>
          </div>
        </div>

        <button
          className="button checkout-button"
          onClick={checkout}
          disabled={busy || cart.length === 0 || customers.length === 0}
        >
          {busy ? "Processing..." : "Complete Checkout"}
        </button>

        {customers.length === 0 && (
          <p className="page-description">
            Add a customer in the Customers page before creating a bill.
          </p>
        )}
      </section>
      {lastInvoice && (
  <section className="content-card invoice-print">
    <div className="section-heading no-print">
      <div>
        <h2>Latest Invoice</h2>
        <p>Checkout completed successfully.</p>
      </div>

      <button className="button" onClick={printInvoice}>
        Print Invoice
      </button>
    </div>

    <div className="invoice-paper">
      <div className="invoice-header">
        <div>
          <h1>SMART RETAIL SYSTEM</h1>
          <p>Retail Management & Billing</p>
        </div>

        <div className="invoice-title">
          <h2>INVOICE</h2>
          <p>{lastInvoice.invoice_number}</p>
        </div>
      </div>

      <div className="invoice-info">
        <div>
          <strong>Customer ID</strong>
          <span>{lastInvoice.customer_id}</span>
        </div>

        <div>
          <strong>Payment Method</strong>
          <span>{lastInvoice.payment_method}</span>
        </div>

        <div>
          <strong>Date</strong>
          <span>{new Date().toLocaleString("en-IN")}</span>
        </div>
      </div>

      <div className="table-wrap">
        <table className="invoice-table">
          <thead>
            <tr>
              <th>Product</th>
              <th>Price</th>
              <th>Qty</th>
              <th>Total</th>
            </tr>
          </thead>

          <tbody>
            {lastInvoice.items?.map((item, index) => (
              <tr key={`${item.product_id}-${index}`}>
                <td>{item.product_name}</td>
                <td>{money(item.price)}</td>
                <td>{item.quantity}</td>
                <td>{money(item.total)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="invoice-summary">
        <div>
          <span>Subtotal</span>
          <strong>{money(lastInvoice.subtotal)}</strong>
        </div>

        <div>
          <span>Discount</span>
          <strong>{money(lastInvoice.discount)}</strong>
        </div>
        <div>
          <span>GST (5%)</span>
          <strong>{money(lastInvoice.tax)}</strong>
        </div>

        <div className="invoice-grand-total">
          <span>Grand Total</span>
          <strong>{money(lastInvoice.grand_total)}</strong>
        </div>
      </div>

      <div className="invoice-footer">
        <p>Thank you for shopping with us!</p>
        <p>This is a computer-generated invoice.</p>
      </div>
    </div>
  </section>
)}

      <section className="content-card">
        <div className="section-heading">
          <div>
            <h2>Invoice History</h2>
            <p>Previously created invoices.</p>
          </div>
          <input
            placeholder="Search invoices..."
            aria-label="Search invoices"
            value={invoiceSearch}
            onChange={(event) => setInvoiceSearch(event.target.value)}
          />
        </div>

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Invoice No.</th>
                <th>Date</th>
                <th>Customer ID</th>
                <th>Payment</th>
                <th>Total</th>
              </tr>
            </thead>
            <tbody>
              {filteredInvoices.length === 0 ? (
                <EmptyRow colSpan={5}>No invoices found.</EmptyRow>
              ) : (
                filteredInvoices.map((invoice) => (
                  <tr key={invoice.invoice_id}>
                    <td>{invoice.invoice_number}</td>
                    <td>{invoice.invoice_date}</td>
                    <td>{invoice.customer_id || "—"}</td>
                    <td>{invoice.payment_method}</td>
                    <td>{money(invoice.grand_total)}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </section>
    </>
  );

  const renderReturns = () => (
    <>
      <section className="content-card">
        <h2>Process Product Return</h2>
        <p className="page-description">
          Enter the invoice number and the product being returned. The backend
          should validate the original purchase, calculate the refund and
          restore stock.
        </p>

        <form onSubmit={submitReturn}>
          <div className="form-grid">
            <Field label="Invoice Number">
              <input
                value={returnForm.invoice_number}
                onChange={(event) =>
                  setReturnForm({
                    ...returnForm,
                    invoice_number: event.target.value,
                  })
                }
                placeholder="e.g. INV..."
                required
              />
            </Field>

            <Field label="Product">
              <select
                value={returnForm.product_id}
                onChange={(event) =>
                  setReturnForm({
                    ...returnForm,
                    product_id: event.target.value,
                  })
                }
                required
              >
                <option value="">Select product</option>
                {products.map((product) => (
                  <option
                    key={product.product_id}
                    value={product.product_id}
                  >
                    {product.product_name} (ID: {product.product_id})
                  </option>
                ))}
              </select>
            </Field>

            <Field label="Quantity to Return">
              <input
                type="number"
                min="1"
                step="1"
                value={returnForm.quantity}
                onChange={(event) =>
                  setReturnForm({
                    ...returnForm,
                    quantity: event.target.value,
                  })
                }
                required
              />
            </Field>

            <Field label="Reason">
              <input
                value={returnForm.reason}
                onChange={(event) =>
                  setReturnForm({
                    ...returnForm,
                    reason: event.target.value,
                  })
                }
                placeholder="Optional reason"
              />
            </Field>
          </div>

          <div className="form-actions" style={{ marginTop: 18 }}>
            <button className="button" type="submit" disabled={busy}>
              {busy ? "Processing..." : "Process Return"}
            </button>
          </div>
        </form>
      </section>

      <section className="content-card">
        <h2>Return Summary</h2>

        <div className="stats">
          <StatCard label="Total Returns" value={returns.length} />
          <StatCard
            label="Units Returned"
            value={returns.reduce(
              (sum, item) => sum + number(item.quantity),
              0
            )}
          />
          <StatCard
            label="Total Refunds"
            value={money(
              returns.reduce(
                (sum, item) => sum + number(item.refund_amount),
                0
              )
            )}
          />
          <StatCard label="Products" value={products.length} />
        </div>

        <h2>Return History</h2>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Return ID</th>
                <th>Invoice ID</th>
                <th>Product</th>
                <th>Quantity</th>
                <th>Refund</th>
                <th>Date</th>
                <th>Reason</th>
              </tr>
            </thead>
            <tbody>
              {returns.length === 0 ? (
                <EmptyRow colSpan={7}>No returns recorded.</EmptyRow>
              ) : (
                returns.map((item) => (
                  <tr key={item.return_id}>
                    <td>{item.return_id}</td>
                    <td>{item.invoice_id}</td>
                    <td>{item.product_name}</td>
                    <td>{item.quantity}</td>
                    <td>{money(item.refund_amount)}</td>
                    <td>{item.return_date}</td>
                    <td>{item.reason || "—"}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </section>
    </>
  );
const renderSales = () => {
  const summary = salesSummary || {};

  const maxSales =
    dailySales.length > 0
      ? Math.max(...dailySales.map((sale) => Number(sale.sales) || 0))
      : 0;

  return (
    <>
      <div className="stats">
        <StatCard
          label="Today's Sales"
          value={money(summary.today_sales || 0)}
        />

        <StatCard
          label="Today's Orders"
          value={summary.today_orders || 0}
        />

        <StatCard
          label="Total Sales"
          value={money(summary.total_sales || 0)}
        />

        <StatCard
          label="Total Orders"
          value={summary.total_orders || 0}
        />

        <StatCard
          label="Average Bill"
          value={money(summary.average_bill || 0)}
        />
      </div>

      {/* SALES TREND */}
      <section className="content-card">
        <div className="section-heading">
          <div>
            <h2>Sales Trend</h2>
            <p>Daily sales based on completed invoices.</p>
          </div>
        </div>

        {dailySales.length === 0 ? (
          <p className="page-description">
            No sales data available yet.
          </p>
        ) : (
          <div
            style={{
              width: "100%",
              overflowX: "auto",
              padding: "20px 0",
            }}
          >
            <div
              style={{
                minWidth: `${Math.max(dailySales.length * 90, 600)}px`,
                height: "300px",
                display: "flex",
                alignItems: "flex-end",
                gap: "18px",
                padding: "20px 10px 10px",
              }}
            >
              {[...dailySales].reverse().map((sale) => {
                const value = Number(sale.sales) || 0;

                const height =
                  maxSales > 0
                    ? Math.max((value / maxSales) * 220, 8)
                    : 8;

                return (
                  <div
                    key={sale.date}
                    style={{
                      flex: "1 0 60px",
                      height: "260px",
                      display: "flex",
                      flexDirection: "column",
                      justifyContent: "flex-end",
                      alignItems: "center",
                    }}
                  >
                    <div
                      style={{
                        fontSize: "13px",
                        fontWeight: "600",
                        marginBottom: "8px",
                      }}
                    >
                      {money(value)}
                    </div>

                    <div
                      style={{
                        width: "42px",
                        height: `${height}px`,
                        borderRadius: "8px 8px 0 0",
                        background: "#0f766e",
                        transition: "height 0.3s ease",
                      }}
                      title={`${sale.date}: ${money(value)}`}
                    />

                    <div
                      style={{
                        marginTop: "10px",
                        fontSize: "12px",
                        color: "#64748b",
                        whiteSpace: "nowrap",
                      }}
                    >
                      {sale.date}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </section>

      {/* TOP-SELLING PRODUCTS */}
      <section className="content-card">
        <div className="section-heading">
          <div>
            <h2>Top-Selling Products</h2>
            <p>Products ranked by units sold.</p>
          </div>
        </div>

        {topProducts.length === 0 ? (
          <p className="page-description">
            No product sales data available yet.
          </p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Product</th>
                  <th>Units Sold</th>
                  <th>Revenue</th>
                </tr>
              </thead>

              <tbody>
                {topProducts.map((product) => (
                  <tr key={product.product_id}>
                    <td>{product.product_name}</td>
                    <td>{product.units_sold}</td>
                    <td>{money(product.revenue)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </>
  );
};
const renderReorders = () => {
  return (
    <div className="page-section">
      <div className="section-header">
        <div>
          <div className="eyebrow">INVENTORY MANAGEMENT</div>
          <h2>Orders / Reordering</h2>
          <p>
            Review products that need to be reordered.
          </p>
        </div>

        <button
          className="button primary"
          onClick={async () => {
            setBusy(true);

            try {
              await apiRequest("/api/reorders/generate", {
                method: "POST",
              });

              showNotice(
                "Reorder recommendations generated successfully."
              );

              await loadData(false);
            } catch (error) {
              showNotice(
                error.message ||
                  "Could not generate reorder recommendations.",
                "error"
              );
            } finally {
              setBusy(false);
            }
          }}
          disabled={busy}
        >
          Generate Recommendations
        </button>
      </div>

      <div className="table-card">
        <table>
          <thead>
            <tr>
              <th>Product</th>
              <th>Category</th>
              <th>Current Stock</th>
              <th>Suggested Qty</th>
              <th>Supplier</th>
              <th>Purchase Price</th>
              <th>Status</th>
              <th>Action</th>
              
            </tr>
          </thead>

          <tbody>
            {reorders.length === 0 ? (
              <tr>
                <td colSpan="8">
                  No reorder recommendations available.
                </td>
              </tr>

            ) : (
              reorders.map((reorder) => (
                <tr key={reorder.reorder_id}>
                  <td>{reorder.product_name}</td>

                  <td>{reorder.category}</td>

                  <td>{reorder.stock}</td>

                  <td>{reorder.suggested_quantity}</td>

                  <td>
                    {reorder.supplier_name || "Not assigned"}
                  </td>

                  <td>
                    {reorder.purchase_price != null
                      ? money(reorder.purchase_price)
                      : "—"}
                  </td>

                  <td>
  <span
    className={
      reorder.status === "Approved"
        ? "status-badge good"
        : "status-badge warning"
    }
  >
    {reorder.status}
  </span>
</td>

<td>
  {reorder.status === "Pending" ? (
    <button
      className="button primary small"
      onClick={async () => {
        setBusy(true);

        try {
          await apiRequest(
            `/api/reorders/${reorder.reorder_id}/approve`,
            {
              method: "PUT",
            }
          );

          showNotice("Reorder approved successfully.");

          await loadData(false);
        } catch (error) {
          showNotice(
            error.message || "Could not approve reorder.",
            "error"
          );
        } finally {
          setBusy(false);
        }
      }}
      disabled={busy}
    >
      Approve
    </button>
  ) : (
    <span>Approved</span>
  )}
</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};
const renderAIInsights = () => {
  return (
    <div className="page-section">
      <div className="section-header">
        <div>
          <div className="eyebrow">AI / ML ANALYSIS</div>
          <h2>AI Demand Prediction</h2>
          <p>
            Estimate product demand using recent historical sales.
          </p>
        </div>
      </div>

      <section className="content-card">
        <div className="alert-box good">
          <span>Prediction Type</span>
          <strong>Predicted Demand</strong>
          <small>
            Estimated demand for the next 7 days based on historical sales.
          </small>
        </div>
      </section>

      <section className="content-card">
        <h2>Demand Predictions</h2>

        {demandPredictions.length === 0 ? (
          <p className="page-description">
            No demand prediction data available yet.
          </p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Product</th>
                  <th>Historical Units</th>
                  <th>Avg. Daily Demand</th>
                  <th>Prediction Period</th>
                  <th>Predicted Demand</th>
                </tr>
              </thead>

              <tbody>
                {demandPredictions.map((prediction) => (
                  <tr key={prediction.product_id}>
                    <td>{prediction.product_name}</td>

                    <td>{prediction.historical_units}</td>

                    <td>{prediction.average_daily_demand}</td>

                    <td>{prediction.prediction_period}</td>

                    <td>
                      <strong>
                        {prediction.predicted_demand} units
                      </strong>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
            <section className="content-card">
        <h2>Product Recommendations</h2>
        <p className="page-description">
          Products frequently purchased together based on transaction history.
        </p>

        {productRecommendations.length === 0 ? (
          <p className="page-description">
            No product recommendation data available yet.
          </p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Product</th>
                  <th>Recommended Product</th>
                  <th>Purchase Count</th>
                </tr>
              </thead>

              <tbody>
                {productRecommendations.map((recommendation, index) => (
                  <tr
                    key={`${recommendation.product_id}-${recommendation.recommended_product_id}-${index}`}
                  >
                    <td>{recommendation.product_name}</td>

                    <td>
                      <strong>
                        {recommendation.recommended_product_name}
                      </strong>
                    </td>

                    <td>{recommendation.purchase_count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
      <section className="content-card">
  <h2>Sales Trends</h2>

  <p className="page-description">
    Analyze recent sales activity and identify products contributing to sales.
  </p>

  {dailySales.length === 0 ? (
    <p className="page-description">
      No sales trend data available yet.
    </p>
  ) : (
    <>
      <div className="stats">
        <StatCard
          label="Today's Sales"
          value={money(salesSummary?.today_sales || 0)}
        />

        <StatCard
          label="Today's Orders"
          value={salesSummary?.today_orders || 0}
        />

        <StatCard
          label="Average Bill"
          value={money(salesSummary?.average_bill || 0)}
        />
      </div>

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Date</th>
              <th>Sales</th>
            </tr>
          </thead>

          <tbody>
            {[...dailySales].reverse().map((sale) => (
              <tr key={sale.date}>
                <td>{sale.date}</td>
                <td>
                  <strong>{money(Number(sale.sales) || 0)}</strong>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  )}
</section>
<section className="content-card">
  <h2>Waste Prediction</h2>

  <p className="page-description">
    Identifies products that may remain unsold based on current stock
    and recent sales patterns.
  </p>

  {wastePredictions.length === 0 ? (
    <p className="page-description">
      No waste prediction data available yet.
    </p>
  ) : (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Product</th>
            <th>Current Stock</th>
            <th>Units Sold</th>
            <th>Estimated Days to Sell</th>
            <th>Waste Risk</th>
          </tr>
        </thead>

        <tbody>
          {wastePredictions.map((prediction) => (
            <tr key={prediction.product_id}>
              <td>{prediction.product_name}</td>

              <td>{prediction.current_stock}</td>

              <td>{prediction.units_sold}</td>

              <td>
                {prediction.estimated_days_to_sell === null
                  ? "No sales"
                  : `${prediction.estimated_days_to_sell} days`}
              </td>

              <td>
                <strong>{prediction.waste_risk}</strong>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )}
</section>
<section className="content-card">
  <h2>Customer Segmentation</h2>

  <p className="page-description">
    Customers are grouped based on their purchase activity and spending.
  </p>

  {customerSegments.length === 0 ? (
    <p className="page-description">
      No customer segmentation data available yet.
    </p>
  ) : (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Customer</th>
            <th>Total Orders</th>
            <th>Total Spent</th>
            <th>Segment</th>
          </tr>
        </thead>

        <tbody>
          {customerSegments.map((customer) => (
            <tr key={customer.customer_id}>
              <td>{customer.customer_name}</td>

              <td>{customer.total_orders}</td>

              <td>{money(customer.total_spent)}</td>

              <td>
                <strong>{customer.segment}</strong>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )}
</section>
    </div>
  );
};
  const renderAnalytics = () => {
    const averageInvoice =
      invoices.length > 0 ? totalRevenue / invoices.length : 0;

    const productSales = {};

    invoices.forEach((invoice) => {
      const items = invoice.items || invoice.invoice_items || [];

      items.forEach((item) => {
        const name = item.product_name || `Product ${item.product_id}`;
        productSales[name] =
          (productSales[name] || 0) + number(item.quantity);
      });
    });

    const topProducts = Object.entries(productSales)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 5);

    return (
      <>
        <div className="stats">
          <StatCard label="Total Revenue" value={money(totalRevenue)} />
          <StatCard label="Invoices" value={invoices.length} />
          <StatCard label="Customers" value={customers.length} />
          <StatCard label="Average Invoice" value={money(averageInvoice)} />
        </div>

        <section className="content-card">
          <h2>Inventory Analytics</h2>
          <div className="alert-grid">
            <div className="alert-box good">
              <span>Inventory Value</span>
              <strong>{money(inventoryValue)}</strong>
              <small>Current stock × price</small>
            </div>

            <div className="alert-box warning">
              <span>Low Stock Items</span>
              <strong>{lowStockProducts.length}</strong>
              <small>At or below {LOW_STOCK_LIMIT} units</small>
            </div>

            <div className="alert-box danger">
              <span>Out of Stock</span>
              <strong>{outOfStockProducts.length}</strong>
              <small>Products requiring restock</small>
            </div>
          </div>
        </section>

        <section className="content-card">
          <h2>Top-Selling Products</h2>
          {topProducts.length === 0 ? (
            <p className="page-description">
              Product-level sales data is not included in the invoice list
              returned by the API yet.
            </p>
          ) : (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Product</th>
                    <th>Units Sold</th>
                  </tr>
                </thead>
                <tbody>
                  {topProducts.map(([name, quantity]) => (
                    <tr key={name}>
                      <td>{name}</td>
                      <td>{quantity}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>

        <section className="content-card">
          <h2>Recent Invoices</h2>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Invoice No.</th>
                  <th>Date</th>
                  <th>Payment</th>
                  <th>Total</th>
                </tr>
              </thead>
              <tbody>
                {invoices.length === 0 ? (
                  <EmptyRow colSpan={4}>No sales recorded yet.</EmptyRow>
                ) : (
                  [...invoices]
                    .sort((a, b) =>
                      String(b.invoice_date || "").localeCompare(
                        String(a.invoice_date || "")
                      )
                    )
                    .slice(0, 10)
                    .map((invoice) => (
                      <tr key={invoice.invoice_id}>
                        <td>{invoice.invoice_number}</td>
                        <td>{invoice.invoice_date}</td>
                        <td>{invoice.payment_method}</td>
                        <td>{money(invoice.grand_total)}</td>
                      </tr>
                    ))
                )}
              </tbody>
            </table>
          </div>
        </section>
      </>
    );
  };
  const renderShopkeeperAssistant = () => <AIShopkeeperAssistant apiRequest={apiRequest} />;

  const pageContent = {
    Dashboard: renderDashboard,
    Products: renderProducts,
    Customers: renderCustomers,
    Suppliers: renderSuppliers,
    Billing: renderBilling,
    Sales: renderSales,
    Returns: renderReturns,
    "Orders / Reordering": renderReorders,
    Analytics: renderAnalytics,
    "AI Insights": renderAIInsights,
    "AI Shopkeeper Assistant": renderShopkeeperAssistant,
  };

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">SR</div>
          <div>
            <h2>Smart Retail</h2>
            <p>Management System</p>
          </div>
        </div>

        <nav className="nav-list">
          {NAV_ITEMS.map((item) => (
            <button
              key={item}
              className={`nav-item ${activePage === item ? "active" : ""}`}
              onClick={() => {
                setActivePage(item);
                setNotice(null);
              }}
            >
              <span className="nav-dot" />
              {item}
            </button>
          ))}
        </nav>

        <div className="sidebar-footer">
          <span className={`connection-dot ${connected ? "online" : ""}`} />
          {connected ? "Backend connected" : "Backend disconnected"}
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div>
            <p className="eyebrow">SMART RETAIL MANAGEMENT</p>
            <h1>{activePage}</h1>
            <p>
              {activePage === "Dashboard"
                ? "Welcome to your Smart Retail System"
                : `Manage your retail ${activePage.toLowerCase()} here.`}
            </p>
          </div>

          <div className="topbar-actions">
            <button
              className="button secondary"
              onClick={() => loadData()}
              disabled={loading}
            >
              {loading ? "Refreshing..." : "Refresh"}
            </button>
            <span className="admin-badge">Admin</span>
          </div>
        </header>

        <Notice notice={notice} />

        {loading ? (
          <section className="content-card">
            <p className="page-description">Loading your retail data...</p>
          </section>
        ) : (
          (pageContent[activePage] || renderDashboard)()
        )}

        <footer className="footer">
          Smart Retail Management System
        </footer>
      </main>
    </div>
  );
}