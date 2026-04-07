import { NavLink, Outlet } from "react-router-dom";

import { useAuth } from "../features/auth/use-auth";
import { ROLE_LABELS } from "../lib/ui-labels";
import { ROUTES } from "../lib/routes";

const links = [
  { to: ROUTES.templates, label: "Encuestas" },
  { to: ROUTES.responses, label: "Respuestas" },
];

export function AppShell() {
  const { user, logout } = useAuth();

  return (
    <div className="shell">
      <aside className="sidebar">
        <div>
          <div className="sidebar-brand">
            <svg width="30" height="30" viewBox="0 0 30 30" fill="none" aria-hidden="true">
              <rect x="1" y="17" width="7" height="12" rx="2.5" fill="#eb5e28" opacity="0.65"/>
              <rect x="11.5" y="10" width="7" height="19" rx="2.5" fill="#eb5e28"/>
              <rect x="22" y="3" width="7" height="26" rx="2.5" fill="#eb5e28" opacity="0.65"/>
            </svg>
            <p className="eyebrow">Panel de encuestas</p>
          </div>
          <h1>Encuestas</h1>
          <p className="muted">
            Crea encuestas, comparte enlaces y revisa respuestas.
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
            <p className="muted">{ROLE_LABELS[user?.role ?? ""] ?? user?.role}</p>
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
