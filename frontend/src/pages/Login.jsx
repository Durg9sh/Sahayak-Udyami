import { useState } from "react";
import { useAuth } from "../auth.jsx";
import { ThemeToggle } from "../theme.jsx";

const FLOW = [
  ["01", "Describe your plan", "Tell us what you want to build and what support you need."],
  ["02", "See what may fit", "We compare your details against each scheme’s rules."],
  ["03", "Choose your next step", "Review benefits, documents and official application links."],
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
    <div className={`auth-page ${mode === "register" ? "auth-register" : ""}`}>
      <section className="auth-hero">
        <div className="auth-hero-top">
          <div className="brand brand-light">
            <span className="brand-mark">स</span>
            <span>
              Sahayak-Udyami
              <small>Business support, made easier</small>
            </span>
          </div>
          <ThemeToggle className="theme-toggle-sm" />
        </div>
        <div className="auth-hero-copy">
          <span className="auth-kicker"><span /> GOVERNMENT SCHEME DISCOVERY</span>
          <h1>Take the next step in your business journey.</h1>
          <p>Find support that fits your plans, your needs and your circumstances.</p>
        </div>
        <ol className="flow">
          {FLOW.map(([number, title, description]) => (
            <li key={number}>
              <span className="flow-number">{number}</span>
              <span className="flow-copy"><b>{title}</b><small>{description}</small></span>
            </li>
          ))}
        </ol>
        <div className="auth-trust-note">
          <span className="trust-icon" aria-hidden="true">✓</span>
          Eligibility is checked against scheme rules—not guessed by AI.
        </div>
      </section>

      <section className="auth-card-wrap">
        <form className="card auth-card" onSubmit={submit}>
          <div className="auth-card-heading">
            <span className="eyebrow">{mode === "login" ? "WELCOME BACK" : "GET STARTED"}</span>
            <h2>{mode === "login" ? "Sign in to continue" : "Create your account"}</h2>
            <p>{mode === "login" ? "Your next opportunity is a few steps away." : "Save your searches and explore support options."}</p>
          </div>

          <div className="tabs auth-tabs" role="tablist" aria-label="Account options">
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
              <input value={form.name} onChange={set("name")} required minLength={2} autoComplete="name" placeholder="Your name" />
            </label>
          )}
          <label className="field">
            Email
            <input type="email" value={form.email} onChange={set("email")} required autoComplete="email" placeholder="you@example.com" />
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
              placeholder="Enter your password"
            />
            {mode === "register" && (
              <span className="hint">At least 8 characters, with upper-case, lower-case and a number</span>
            )}
          </label>

          {error && <div className="alert alert-error">{error}</div>}

          <button className="btn btn-primary btn-block" disabled={busy}>
            {busy ? "Please wait…" : mode === "login" ? "Sign in" : "Create account"}
            {!busy && <span aria-hidden="true">→</span>}
          </button>
          <p className="auth-form-note">Admins can sign in here too.</p>
        </form>
      </section>
    </div>
  );
}
