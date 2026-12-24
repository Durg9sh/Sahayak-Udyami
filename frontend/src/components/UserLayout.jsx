import { NavLink, Outlet, Link, useLocation } from "react-router-dom";
import { useAuth } from "../auth.jsx";
import { ThemeToggle } from "../theme.jsx";

function NavIcon({ name }) {
  const paths = {
    find: <><path d="M3 10.8 12 3l9 7.8" /><path d="M5.5 9.5V21h13V9.5M9.5 21v-7h5v7" /></>,
    matches: <><path d="m5 12 4 4L19 6" /><circle cx="12" cy="12" r="9" /></>,
    history: <><path d="M3 12a9 9 0 1 0 2.6-6.4L3 8" /><path d="M3 3v5h5m4-1v5l3 2" /></>,
    admin: <><rect x="4" y="4" width="7" height="7" rx="1" /><rect x="13" y="4" width="7" height="7" rx="1" /><rect x="4" y="13" width="7" height="7" rx="1" /><rect x="13" y="13" width="7" height="7" rx="1" /></>,
  };
  return <svg className="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{paths[name]}</svg>;
}

export function Brand() {
  return (
    <Link to="/" className="brand">
      <span className="brand-mark">स</span>
      <span>
        Sahayak-Udyami
        <small>Right scheme. Right support.</small>
      </span>
    </Link>
  );
}

export default function UserLayout() {
  const { user, logout } = useAuth();
  const location = useLocation();
  const resultState = location.state?.result ? { result: location.state.result, text: location.state.text || "" } : null;
  const detailState = location.state?.scheme ? location.state : null;
  const preservedResult = resultState || (detailState?.result ? { result: detailState.result, text: detailState.text || "" } : null);
  return (
    <div className="shell">
      <header className="topbar">
        <Brand />
        <nav className="topnav" aria-label="Main navigation">
          <NavLink to="/" end>
            Find schemes
          </NavLink>
          {preservedResult && <NavLink to="/results" state={preservedResult}>Your matches</NavLink>}
          <NavLink to="/history">My searches</NavLink>
          {user.role === "admin" && <NavLink to="/admin">Admin dashboard</NavLink>}
        </nav>
        <div className="topbar-user">
          <ThemeToggle />
          <span className="muted topbar-name">{user.name}</span>
          <button className="btn btn-ghost logout-button" onClick={logout} aria-label="Log out" title="Log out">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 17l5-5-5-5M15 12H3m9-8h8a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1h-8" /></svg>
            <span>Log out</span>
          </button>
        </div>
      </header>
      <main className="container">
        <Outlet />
      </main>
      <nav className="mobile-nav" aria-label="Mobile navigation">
        <NavLink to="/" end><NavIcon name="find" /><small>Find</small></NavLink>
        {preservedResult && (
          <NavLink to="/results" state={preservedResult}>
            <NavIcon name="matches" /><small>Matches</small>
          </NavLink>
        )}
        <NavLink to="/history"><NavIcon name="history" /><small>History</small></NavLink>
        {user.role === "admin" && <NavLink to="/admin"><NavIcon name="admin" /><small>Admin</small></NavLink>}
      </nav>
      <footer className="footer">
        Recommendations come from a rule engine over government scheme records. Always confirm details on the
        official website before applying.
      </footer>
    </div>
  );
}
