import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../../auth.jsx";
import { ThemeToggle } from "../../theme.jsx";

export default function AdminLayout() {
  const { user, logout } = useAuth();
  return (
    <div className="admin-shell">
      <aside className="sidebar">
        <div className="brand brand-light">
          <span className="brand-mark">सा</span>
          <span>
            Sahayak-Udyami
            <small>Admin console</small>
          </span>
        </div>
        <nav>
          <NavLink to="/admin" end>
            Dashboard
          </NavLink>
          <NavLink to="/admin/schemes">Scheme knowledge base</NavLink>
          <NavLink to="/admin/users">Users</NavLink>
          <NavLink to="/admin/activity">Activity &amp; audit</NavLink>
          <hr />
          <NavLink to="/" end>
            ← Open user app
          </NavLink>
        </nav>
        <div className="sidebar-foot">
          <ThemeToggle className="theme-toggle-sm" />
          <div>{user.name}</div>
          <small>{user.email}</small>
          <button className="btn btn-ghost-light" onClick={logout}>
            Log out
          </button>
        </div>
      </aside>
      <main className="admin-main">
        <Outlet />
      </main>
    </div>
  );
}
