import { useEffect, useState } from "react";
import { api, fmtDate } from "../../api.js";
import { useAuth } from "../../auth.jsx";

export default function Users() {
  const { user: me } = useAuth();
  const [rows, setRows] = useState(null);
  const [error, setError] = useState("");

  const load = () =>
    api("/admin/users")
      .then(setRows)
      .catch((e) => setError(e.message));

  useEffect(() => {
    load();
  }, []);

  const patch = async (id, body) => {
    setError("");
    try {
      await api(`/admin/users/${id}`, { method: "PATCH", body });
      await load();
    } catch (e) {
      setError(e.message);
    }
  };

  return (
    <div className="stack">
      <h2>Users</h2>
      {error && <div className="alert alert-error">{error}</div>}
      {rows === null ? (
        <p className="muted">Loading…</p>
      ) : (
        <div className="card table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Email</th>
                <th>Role</th>
                <th>Joined</th>
                <th>Status</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {rows.map((u) => (
                <tr key={u.id}>
                  <td>{u.name}</td>
                  <td>{u.email}</td>
                  <td>
                    <select value={u.role} disabled={u.id === me.id} onChange={(e) => patch(u.id, { role: e.target.value })}>
                      <option value="user">user</option>
                      <option value="admin">admin</option>
                    </select>
                  </td>
                  <td>{fmtDate(u.created_at)}</td>
                  <td>{u.is_active ? <span className="badge badge-green">Active</span> : <span className="badge badge-grey">Disabled</span>}</td>
                  <td>
                    {u.id !== me.id && (
                      <button className="btn btn-ghost" onClick={() => patch(u.id, { is_active: !u.is_active })}>
                        {u.is_active ? "Disable" : "Enable"}
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
