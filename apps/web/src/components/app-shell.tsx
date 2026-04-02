import { NavLink, Outlet } from "react-router-dom";

import { useAuth } from "../features/auth/auth-context";

const links = [
  { to: "/", label: "Dashboard" },
  { to: "/templates", label: "Plantillas" },
  { to: "/links", label: "Links" },
  { to: "/responses", label: "Respuestas" },
];

export function AppShell() {
  const { user, logout } = useAuth();

  return (
    <div className="shell">
      <aside className="sidebar">
        <div>
          <p className="eyebrow">ATC</p>
          <h1>Encuestas</h1>
          <p className="muted">
            Operacion enfocada en satisfaccion, productividad y lectura por agente.
          </p>
        </div>

        <nav className="nav">
          {links.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              className={({ isActive }) => (isActive ? "nav-link active" : "nav-link")}
              end={link.to === "/"}
            >
              {link.label}
            </NavLink>
          ))}
        </nav>

        <div className="sidebar-footer">
          <div>
            <strong>{user?.full_name}</strong>
            <p className="muted">{user?.role}</p>
          </div>
          <button type="button" className="ghost-button" onClick={logout}>
            Cerrar sesion
          </button>
        </div>
      </aside>

      <main className="content">
        <Outlet />
      </main>
    </div>
  );
}
