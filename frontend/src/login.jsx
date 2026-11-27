
import { useState } from "react";

const API = "http://localhost:8000";

export default function Login({ onLogin }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setLoading(true);

    try {
      const response = await fetch(`${API}/api/auth/login`, {
        method: "POST",
        credentials: "include",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ username, password }),
      });

      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(
          data.detail || data.message || "Invalid username or password"
        );
      }

      await onLogin();
    } catch (err) {
      setError(err.message || "Unable to log in. Check the backend.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main style={styles.page}>
      <form onSubmit={handleSubmit} style={styles.card}>
        <div style={styles.logo}>SR</div>

        <h1 style={styles.title}>Smart Retail System</h1>
        <p style={styles.subtitle}>Admin Login</p>

        <label style={styles.label} htmlFor="username">
          Username
        </label>

        <input
          id="username"
          style={styles.input}
          type="text"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          placeholder="Enter admin username"
          autoComplete="username"
          required
        />

        <label style={styles.label} htmlFor="password">
          Password
        </label>

        <input
          id="password"
          style={styles.input}
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="Enter password"
          autoComplete="current-password"
          required
        />

        {error && (
          <div style={styles.error}>
            {error}
          </div>
        )}

        <button
          type="submit"
          disabled={loading}
          style={{
            ...styles.button,
            opacity: loading ? 0.7 : 1,
          }}
        >
          {loading ? "Signing in..." : "Sign In"}
        </button>

        <p style={styles.footer}>
          Authorized administrator access only
        </p>
      </form>
    </main>
  );
}

const styles = {
  page: {
    minHeight: "100vh",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    padding: "24px",
    background: "#f3f6fb",
    fontFamily: "Arial, sans-serif",
  },

  card: {
    width: "100%",
    maxWidth: "400px",
    boxSizing: "border-box",
    padding: "36px",
    background: "#ffffff",
    borderRadius: "16px",
    boxShadow: "0 12px 40px rgba(15, 23, 42, 0.10)",
  },

  logo: {
    width: "54px",
    height: "54px",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    borderRadius: "14px",
    background: "#2563eb",
    color: "#ffffff",
    fontSize: "20px",
    fontWeight: "bold",
    marginBottom: "20px",
  },

  title: {
    margin: "0 0 8px",
    fontSize: "25px",
    color: "#172033",
  },

  subtitle: {
    margin: "0 0 20px",
    color: "#64748b",
  },

  label: {
    display: "block",
    margin: "16px 0 8px",
    fontSize: "14px",
    fontWeight: "600",
    color: "#334155",
  },

  input: {
    width: "100%",
    boxSizing: "border-box",
    padding: "12px 14px",
    border: "1px solid #cbd5e1",
    borderRadius: "8px",
    fontSize: "15px",
    outlineColor: "#2563eb",
    background: "#ffffff",
  },

  error: {
    marginTop: "16px",
    padding: "10px",
    borderRadius: "8px",
    background: "#fef2f2",
    color: "#b91c1c",
    fontSize: "14px",
  },

  button: {
    width: "100%",
    marginTop: "24px",
    padding: "13px",
    border: "none",
    borderRadius: "8px",
    background: "#2563eb",
    color: "#ffffff",
    fontSize: "16px",
    fontWeight: "bold",
    cursor: "pointer",
  },

  footer: {
    margin: "20px 0 0",
    textAlign: "center",
    color: "#64748b",
    fontSize: "12px",
  },
};
