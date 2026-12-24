import { Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "./auth.jsx";
import Login from "./pages/Login.jsx";
import Matcher from "./pages/Matcher.jsx";
import MatchPreferences from "./pages/MatchPreferences.jsx";
import Results from "./pages/Results.jsx";
import SchemeDetail from "./pages/SchemeDetail.jsx";
import History from "./pages/History.jsx";
import UserLayout from "./components/UserLayout.jsx";
import AdminLayout from "./pages/admin/AdminLayout.jsx";
import Dashboard from "./pages/admin/Dashboard.jsx";
import Schemes from "./pages/admin/Schemes.jsx";
import Users from "./pages/admin/Users.jsx";
import Activity from "./pages/admin/Activity.jsx";

function Protected({ adminOnly = false, children }) {
  const { user, loading } = useAuth();
  if (loading) return <div className="center-screen">Loading…</div>;
  if (!user) return <Navigate to="/login" replace />;
  if (adminOnly && user.role !== "admin") return <Navigate to="/" replace />;
  return children;
}

export default function App() {
  const { user } = useAuth();
  return (
    <Routes>
      <Route path="/login" element={user ? <Navigate to={user.role === "admin" ? "/admin" : "/"} replace /> : <Login />} />

      <Route
        element={
          <Protected>
            <UserLayout />
          </Protected>
        }
      >
        <Route path="/" element={<Matcher />} />
        <Route path="/preferences" element={<MatchPreferences />} />
        <Route path="/results" element={<Results />} />
        <Route path="/schemes/:code" element={<SchemeDetail />} />
        <Route path="/history" element={<History />} />
      </Route>

      <Route
        path="/admin"
        element={
          <Protected adminOnly>
            <AdminLayout />
          </Protected>
        }
      >
        <Route index element={<Dashboard />} />
        <Route path="schemes" element={<Schemes />} />
        <Route path="users" element={<Users />} />
        <Route path="activity" element={<Activity />} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
