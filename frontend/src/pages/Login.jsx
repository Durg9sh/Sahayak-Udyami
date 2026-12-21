import { useState } from "react";
import { useAuth } from "../auth.jsx";
import { ThemeToggle } from "../theme.jsx";

const FLOW = [
  "You describe your situation in simple words",
  "AI turns it into a structured profile",
  "A rule engine checks real scheme eligibility",
  "Schemes are ranked by what matters to you",
  "You get financials, documents and where to apply",
];

export default function Login() {
  const { login, register } = useAuth();
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      if (mode === "login") await login(form.email, form.password);
      else await register(form.name, form.email, form.password);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth-page">
      <section className="auth-hero">
        <ThemeToggle className="theme-toggle-sm" />
        <div className="brand brand-light">
          <span className="brand-mark">सा</span>
          <span>
            Sahayak-Udyami
            <small>AI-driven scheme matching for entrepreneurs</small>
          </span>
        </div>
        <h1>Find the government scheme that actually fits your business.</h1>
        <p>
          Tell us about your business in your own words. We check verified scheme rules, rank what you qualify for,
          and show you the money, the documents and the exact next step.
        </p>
        <ol className="flow">
          {FLOW.map((t, i) => (
            <li key={t}>
              <span>{i + 1}</span>
              {t}
            </li>
          ))}
        </ol>
      </section>

      <section className="auth-card-wrap">
        <form className="card auth-card" onSubmit={submit}>
          <div className="tabs">
            <button type="button" className={mode === "login" ? "tab active" : "tab"} onClick={() => setMode("login")}>
              Log in
            </button>
            <button type="button" className={mode === "register" ? "tab active" : "tab"} onClick={() => setMode("register")}>
              Create account
            </button>
          </div>

          {mode === "register" && (
            <label className="field">
              Full name
              <input value={form.name} onChange={set("name")} required minLength={2} autoComplete="name" />
            </label>
          )}
          <label className="field">
            Email
            <input type="email" value={form.email} onChange={set("email")} required autoComplete="email" />
          </label>
          <label className="field">
            Password
            <input
              type="password"
              value={form.password}
              onChange={set("password")}
              required
              minLength={mode === "register" ? 8 : 1}
              autoComplete={mode === "login" ? "current-password" : "new-password"}
            />
            {mode === "register" && (
              <span className="hint">At least 8 characters, with upper-case, lower-case and a number</span>
            )}
          </label>

          {error && <div className="alert alert-error">{error}</div>}

          <button className="btn btn-primary btn-block" disabled={busy}>
            {busy ? "Please wait…" : mode === "login" ? "Log in" : "Create account"}
          </button>
          <p className="hint center">Admins log in here too and are taken to the admin dashboard.</p>
        </form>
      </section>
    </div>
  );
}
