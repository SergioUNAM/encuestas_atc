import { NavLink, Outlet } from "react-router-dom";

import { useAuth } from "../features/auth/use-auth";

const links = [
  { to: "/", label: "Tableros" },
  { to: "/templates", label: "Versiones" },
  { to: "/links", label: "Enlaces" },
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
            Seguimiento de satisfacción y desempeño por encuesta.
          </p>
        </div>

        <nav className="nav">
          {links.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              className={({ isActive }) =>
                isActive ? "nav-link active" : "nav-link"
              }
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
            Cerrar sesión
          </button>
        </div>
      </aside>

      <main className="content">
        <Outlet />
      </main>
    </div>
  );
}
