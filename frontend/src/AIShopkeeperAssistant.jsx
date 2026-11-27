import { useState } from "react";

const SUGGESTIONS = [
  "What are today's sales?",
  "What is this month's revenue?",
  "Which products are best-selling?",
  "Which products have low stock?",
  "Who are my top customers?",
  "Which product generated the highest revenue?",
  "How much stock is available?",
];

const money = (value) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 2,
  }).format(Number(value) || 0);

export default function AIShopkeeperAssistant({ apiRequest }) {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function askQuestion(value = question) {
    const cleanQuestion = value.trim();
    if (!cleanQuestion || loading) return;

    setMessages((current) => [...current, { role: "user", text: cleanQuestion }]);
    setQuestion("");
    setError("");
    setLoading(true);

    try {
      const result = await apiRequest("/api/ai/shopkeeper-assistant", {
        method: "POST",
        body: JSON.stringify({ question: cleanQuestion }),
      });
      setMessages((current) => [...current, { role: "assistant", result }]);
    } catch (err) {
      setError(err.message || "Could not get an answer. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  function renderData(data) {
    if (!Array.isArray(data) || data.length === 0) return null;
    const first = data[0];
    const columns = Object.keys(first);
    return (
      <div className="table-wrap" style={{ marginTop: 12 }}>
        <table>
          <thead><tr>{columns.map((key) => <th key={key}>{key.replaceAll("_", " ")}</th>)}</tr></thead>
          <tbody>
            {data.map((row, index) => (
              <tr key={index}>
                {columns.map((key) => (
                  <td key={key}>
                    {key === "revenue" || key === "total_spent" || key === "price"
                      ? money(row[key])
                      : String(row[key] ?? "—")}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  }

  return (
    <div className="page-section">
      <section className="content-card">
        <div className="section-heading">
          <div>
            <div className="eyebrow">SMARTBILL AI</div>
            <h2>AI Shopkeeper Assistant</h2>
            <p className="page-description">
              Ask questions about your store. Answers are calculated from your live billing and inventory database.
            </p>
          </div>
        </div>

        <div style={{ display: "flex", flexWrap: "wrap", gap: 8, margin: "18px 0" }}>
          {SUGGESTIONS.map((item) => (
            <button
              key={item}
              type="button"
              className="button secondary small"
              disabled={loading}
              onClick={() => askQuestion(item)}
            >
              {item}
            </button>
          ))}
        </div>

        <form
          onSubmit={(event) => { event.preventDefault(); askQuestion(); }}
          style={{ display: "flex", gap: 10, alignItems: "stretch" }}
        >
          <input
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            placeholder="Ask about sales, products, stock or customers..."
            maxLength={500}
            aria-label="Ask the shopkeeper assistant a question"
            style={{ flex: 1, minWidth: 0, padding: "12px 14px", border: "1px solid #cbd5e1", borderRadius: 8 }}
          />
          <button className="button primary" type="submit" disabled={loading || !question.trim()}>
            {loading ? "Thinking..." : "Ask"}
          </button>
        </form>

        {error && <p role="alert" style={{ color: "#b91c1c", marginTop: 12 }}>{error}</p>}

        <div aria-live="polite" style={{ display: "grid", gap: 14, marginTop: 22 }}>
          {messages.map((message, index) => (
            <div key={index} style={{ padding: 16, borderRadius: 10, background: message.role === "user" ? "#eff6ff" : "#f8fafc", border: "1px solid #e2e8f0" }}>
              <strong>{message.role === "user" ? "You" : "SmartBill Assistant"}</strong>
              {message.role === "user" ? (
                <p style={{ margin: "8px 0 0" }}>{message.text}</p>
              ) : (
                <>
                  <p style={{ margin: "8px 0 0", lineHeight: 1.6 }}>{message.result.answer}</p>
                  {renderData(message.result.data)}
                  <small style={{ display: "block", color: "#64748b", marginTop: 10 }}>
                    Data source: {message.result.source}
                  </small>
                </>
              )}
            </div>
          ))}
        </div>

        {messages.length === 0 && (
          <p className="page-description" style={{ marginTop: 20 }}>
            Try a suggested question or type your own. The first version supports specific store and sales questions; unsupported questions will be identified rather than guessed.
          </p>
        )}
      </section>
    </div>
  );
}
