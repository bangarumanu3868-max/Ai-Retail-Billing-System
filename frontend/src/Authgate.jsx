import { useCallback, useEffect, useState } from "react";
import Login from "./login.jsx";

const API = "http://localhost:8000";

export default function AuthGate({ children }) {
  const [authenticated, setAuthenticated] = useState(false);
  const [checking, setChecking] = useState(true);
  const [error, setError] = useState("");

  const checkSession = useCallback(async () => {
    try {
      const response = await fetch(`${API}/api/auth/me`, {
        method: "GET",
        credentials: "include",
      });

      if (!response.ok) {
        setAuthenticated(false);
        return;
      }

      setAuthenticated(true);
      setError("");
    } catch {
      setAuthenticated(false);
      setError("Cannot connect to the backend. Make sure FastAPI is running.");
    } finally {
      setChecking(false);
    }
  }, []);

  useEffect(() => {
    checkSession();
  }, [checkSession]);

  async function handleLogout() {
    try {
      const response = await fetch(`${API}/api/auth/me`, {
      method: "GET",
      credentials: "include",
      }); 

      if (!response.ok) {
        throw new Error("Logout failed");
      }

      setAuthenticated(false);
      setError("");
    } catch {
      setError("Could not log out. Please check the backend connection.");
    }
  }

  if (checking) {
    return (
      <div style={styles.message}>
        Checking admin session...
      </div>
    );
  }

  if (!authenticated) {
    return (
      <>
        {error && (
          <div style={styles.error}>
            {error}
            <button
              onClick={() => {
                setChecking(true);
                checkSession();
              }}
              style={styles.retry}
            >
              Retry
            </button>
          </div>
        )}
        <Login onLogin={checkSession} />
      </>
    );
  }

  return (
    <div>
      <div style={styles.topbar}>
        <span>Logged in as Admin</span>
        <button onClick={handleLogout} style={styles.logout}>
          Logout
        </button>
      </div>

      {children}
    </div>
  );
}

const styles = {
  message: {
    minHeight: "100vh",
    display: "grid",
    placeItems: "center",
    fontFamily: "Arial, sans-serif",
    color: "#334155",
  },
  error: {
    padding: "12px 20px",
    background: "#fef2f2",
    color: "#b91c1c",
    fontFamily: "Arial, sans-serif",
  },
  retry: {
    marginLeft: "12px",
    cursor: "pointer",
  },
  topbar: {
    minHeight: "44px",
    boxSizing: "border-box",
    display: "flex",
    alignItems: "center",
    justifyContent: "flex-end",
    gap: "14px",
    padding: "8px 24px",
    background: "#172033",
    color: "#ffffff",
    fontFamily: "Arial, sans-serif",
    fontSize: "14px",
  },
  logout: {
    padding: "7px 13px",
    border: "1px solid #64748b",
    borderRadius: "6px",
    background: "#ffffff",
    color: "#172033",
    cursor: "pointer",
  },
};