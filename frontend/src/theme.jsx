import { useSyncExternalStore, useCallback } from "react";

const STORAGE_KEY = "su_theme";
const listeners = new Set();
let initialized = false;

function readPreferred() {
  if (typeof window === "undefined") return "light";
  try {
    const saved = window.localStorage.getItem(STORAGE_KEY);
    if (saved === "light" || saved === "dark") return saved;
  } catch {
    /* localStorage unavailable — fall through */
  }
  if (typeof window.matchMedia === "function" && window.matchMedia("(prefers-color-scheme: dark)").matches) {
    return "dark";
  }
  return "light";
}

function apply(theme) {
  if (typeof document !== "undefined") {
    document.documentElement.dataset.theme = theme;
  }
}

function notify() {
  listeners.forEach((l) => l());
}

function setTheme(next, { persist = true } = {}) {
  if (persist) {
    try {
      window.localStorage.setItem(STORAGE_KEY, next);
    } catch {
      /* ignore */
    }
  }
  apply(next);
  notify();
}

function ensureInit() {
  if (initialized || typeof window === "undefined") return;
  initialized = true;
  apply(readPreferred());
  if (typeof window.matchMedia !== "function") return;
  const mq = window.matchMedia("(prefers-color-scheme: dark)");
  const onChange = () => {
    let saved = null;
    try {
      saved = window.localStorage.getItem(STORAGE_KEY);
    } catch {
      saved = null;
    }
    if (saved !== "light" && saved !== "dark") {
      setTheme(mq.matches ? "dark" : "light", { persist: false });
    }
  };
  mq.addEventListener("change", onChange);
}

function subscribe(listener) {
  ensureInit();
  listeners.add(listener);
  return () => listeners.delete(listener);
}

function getSnapshot() {
  return readPreferred();
}

function getServerSnapshot() {
  return "light";
}

export function useTheme() {
  const theme = useSyncExternalStore(subscribe, getSnapshot, getServerSnapshot);
  const set = useCallback((next) => setTheme(next), []);
  const toggle = useCallback(() => setTheme(readPreferred() === "dark" ? "light" : "dark"), []);
  return { theme, setTheme: set, toggle };
}

export function ThemeToggle({ className = "" }) {
  const { theme, toggle } = useTheme();
  const isDark = theme === "dark";
  return (
    <button
      type="button"
      className={"theme-toggle" + (className ? " " + className : "")}
      onClick={toggle}
      aria-label={isDark ? "Switch to light mode" : "Switch to dark mode"}
      aria-pressed={isDark}
      title={isDark ? "Switch to light mode" : "Switch to dark mode"}
    >
      <span aria-hidden="true" className="theme-toggle-icon">
        {isDark ? "☀️" : "🌙"}
      </span>
      <span className="theme-toggle-label">{isDark ? "Light" : "Dark"}</span>
    </button>
  );
}
