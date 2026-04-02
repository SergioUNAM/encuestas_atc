import { startTransition, useState } from "react";
import { useQuery } from "@tanstack/react-query";

import { apiFetch } from "../../api/client";
import type { DashboardPayload } from "../../api/types";

type Filters = {
  startDate: string;
  endDate: string;
};

export function DashboardPage() {
  const [filters, setFilters] = useState<Filters>({ startDate: "", endDate: "" });

  const dashboardQuery = useQuery({
    queryKey: ["dashboard", filters],
    queryFn: () => {
      const params = new URLSearchParams();
      if (filters.startDate) params.set("start_date", filters.startDate);
      if (filters.endDate) params.set("end_date", filters.endDate);
      const suffix = params.toString() ? `?${params.toString()}` : "";
      return apiFetch<DashboardPayload>(`/dashboard${suffix}`);
    },
  });

  const summary = dashboardQuery.data?.summary;
  const agents = dashboardQuery.data?.agents ?? [];

  return (
    <div className="page">
      <section className="page-header">
        <div>
          <p className="eyebrow">Dashboard</p>
          <h2>Lectura operativa del equipo</h2>
        </div>
        <div className="filters-inline">
          <label>
            Desde
            <input
              type="date"
              value={filters.startDate}
              onChange={(event) =>
                startTransition(() => {
                  setFilters((current) => ({ ...current, startDate: event.target.value }));
                })
              }
            />
          </label>
          <label>
            Hasta
            <input
              type="date"
              value={filters.endDate}
              onChange={(event) =>
                startTransition(() => {
                  setFilters((current) => ({ ...current, endDate: event.target.value }));
                })
              }
            />
          </label>
        </div>
      </section>

      <section className="metric-grid">
        <article className="panel metric-card">
          <span>Links generados</span>
          <strong>{summary?.total_links ?? 0}</strong>
        </article>
        <article className="panel metric-card">
          <span>Respuestas</span>
          <strong>{summary?.total_responses ?? 0}</strong>
        </article>
        <article className="panel metric-card">
          <span>Tasa de respuesta</span>
          <strong>{summary?.response_rate ?? 0}%</strong>
        </article>
        <article className="panel metric-card">
          <span>CSAT promedio</span>
          <strong>{summary?.average_csat ?? 0}%</strong>
        </article>
        <article className="panel metric-card accent-card">
          <span>NPS operativo</span>
          <strong>{summary?.nps ?? 0}</strong>
        </article>
      </section>

      <section className="panel">
        <div className="section-heading">
          <h3>Desempeno por agente</h3>
          <p className="muted">Vista consolidada para seguimiento por supervisor.</p>
        </div>

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Agente</th>
                <th>Supervisor</th>
                <th>Links</th>
                <th>Respuestas</th>
                <th>Rate</th>
                <th>CSAT</th>
                <th>NPS</th>
              </tr>
            </thead>
            <tbody>
              {agents.map((agent) => (
                <tr key={agent.agent_id}>
                  <td>{agent.agent_name}</td>
                  <td>{agent.supervisor_name ?? "-"}</td>
                  <td>{agent.links_sent}</td>
                  <td>{agent.responses_count}</td>
                  <td>{agent.response_rate}%</td>
                  <td>{agent.average_csat}%</td>
                  <td>{agent.nps}</td>
                </tr>
              ))}
              {!agents.length ? (
                <tr>
                  <td colSpan={7}>No hay datos para el rango seleccionado.</td>
                </tr>
              ) : null}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
