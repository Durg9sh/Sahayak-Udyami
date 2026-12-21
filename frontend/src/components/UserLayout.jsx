import { NavLink, Outlet, Link } from "react-router-dom";
import { useAuth } from "../auth.jsx";
import { ThemeToggle } from "../theme.jsx";

export function Brand() {
  return (
    <Link to="/" className="brand">
      <span className="brand-mark">सा</span>
      <span>
        Sahayak-Udyami
        <small>Right scheme. Right support.</small>
      </span>
    </Link>
  );
}

export default function UserLayout() {
  const { user, logout } = useAuth();
  return (
    <div className="shell">
      <header className="topbar">
        <Brand />
        <nav className="topnav">
          <NavLink to="/" end>
            Find schemes
          </NavLink>
          <NavLink to="/history">My searches</NavLink>
          {user.role === "admin" && <NavLink to="/admin">Admin dashboard</NavLink>}
        </nav>
        <div className="topbar-user">
          <ThemeToggle />
          <span className="muted">{user.name}</span>
          <button className="btn btn-ghost" onClick={logout}>
            Log out
          </button>
        </div>
      </header>
      <main className="container">
        <Outlet />
      </main>
      <footer className="footer">
        Recommendations come from a rule engine over government scheme records. Always confirm details on the
        official website before applying.
      </footer>
    </div>
  );
}
