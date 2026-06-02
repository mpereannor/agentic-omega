import { useState, useEffect } from "react";
import { Routes, Route, NavLink } from "react-router-dom";
import Monitor from "./pages/Monitor";
import Dashboard from "./pages/Dashboard";
import Scenarios from "./pages/Scenarios";
import AgentDesign from "./pages/AgentDesign";
import HRWorkflow from "./pages/HRWorkflow";

type Theme = "dark" | "light";

function useTheme(): [Theme, () => void] {
  const [theme, setTheme] = useState<Theme>(() => {
    return (localStorage.getItem("sentinel-theme") as Theme) ?? "dark";
  });

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("sentinel-theme", theme);
  }, [theme]);

  const toggle = () => setTheme((t) => (t === "dark" ? "light" : "dark"));
  return [theme, toggle];
}

const headerStyle: React.CSSProperties = {
  background: "var(--bg)",
  borderBottom: "1px solid var(--border)",
  padding: "0 32px",
  height: 72,
  display: "flex",
  alignItems: "center",
  justifyContent: "space-between",
  position: "sticky",
  top: 0,
  zIndex: 100,
  flexShrink: 0,
};

const linkStyle = (isActive: boolean): React.CSSProperties => ({
  background: "transparent",
  color: isActive ? "var(--accent)" : "var(--text-muted)",
  border: `1px solid ${isActive ? "var(--accent)" : "var(--border-strong)"}`,
  borderRadius: 4,
  padding: "4px 12px",
  fontSize: 11,
  fontFamily: "var(--mono)",
  fontWeight: isActive ? 600 : 400,
  textDecoration: "none",
  transition: "border-color 0.15s, color 0.15s",
});

export default function App() {
  const [theme, toggleTheme] = useTheme();

  return (
    <>
      <header style={headerStyle}>
        <span style={{ fontFamily: "var(--mono)", fontSize: 22, fontWeight: 700, letterSpacing: "0.08em", textTransform: "uppercase" }}>
          bci <span style={{ color: "var(--accent)" }}>hr onboarding</span>
        </span>
        <nav aria-label="Main navigation" style={{ display: "flex", gap: 6, alignItems: "center" }}>
          <NavLink to="/" end style={({ isActive }) => linkStyle(isActive)}>
            Dashboard
          </NavLink>
          <NavLink to="/pipeline" style={({ isActive }) => linkStyle(isActive)}>
            Pipeline
          </NavLink>
          <NavLink to="/scenarios" style={({ isActive }) => linkStyle(isActive)}>
            Scenarios
          </NavLink>
          <NavLink to="/architecture" style={({ isActive }) => linkStyle(isActive)}>
            Architecture
          </NavLink>
          <NavLink to="/workflow" style={({ isActive }) => linkStyle(isActive)}>
            Workflow
          </NavLink>
          <button
            onClick={toggleTheme}
            aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
            style={{
              background: "transparent",
              border: "1px solid var(--border-strong)",
              borderRadius: 4,
              color: "var(--text-muted)",
              cursor: "pointer",
              fontFamily: "var(--mono)",
              fontSize: 13,
              lineHeight: 1,
              padding: "4px 8px",
              marginLeft: 4,
            }}
          >
            <span aria-hidden="true">{theme === "dark" ? "☀" : "◑"}</span>
          </button>
        </nav>
      </header>
      <main id="main-content" style={{ flex: 1 }}>
        <Routes>
          <Route path="/"           element={<Dashboard />} />
          <Route path="/pipeline"   element={<Monitor />} />
          <Route path="/scenarios"     element={<Scenarios />} />
          <Route path="/architecture"  element={<AgentDesign />} />
          <Route path="/workflow"      element={<HRWorkflow />} />
        </Routes>
      </main>
    </>
  );
}
