import { useDeferredValue, useState } from "react";
import { useQuery } from "@tanstack/react-query";

import { apiFetch } from "../../api/client";
import type { SurveyResponse } from "../../api/types";

export function SurveyResponsesPage() {
  const [search, setSearch] = useState("");
  const deferredSearch = useDeferredValue(search);

  const responsesQuery = useQuery({
    queryKey: ["responses", deferredSearch],
    queryFn: () => {
      const params = new URLSearchParams();
      if (deferredSearch) params.set("search", deferredSearch);
      const suffix = params.toString() ? `?${params.toString()}` : "";
      return apiFetch<SurveyResponse[]>(`/responses${suffix}`);
    },
  });

  return (
    <div className="page">
      <section className="panel">
        <div className="section-heading">
          <div>
            <h2>Respuestas</h2>
            <p className="muted">
              Busca por referencia, encuesta, participante o telefono.
            </p>
          </div>
          <label className="search-box">
            Buscar
            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Referencia, encuesta, participante o telefono"
            />
          </label>
        </div>

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Fecha</th>
                <th>Participante</th>
                <th>Telefono</th>
                <th>Tipo</th>
                <th>Encuesta</th>
                <th>Referencia</th>
                <th>CSAT</th>
                <th>NPS</th>
              </tr>
            </thead>
            <tbody>
              {responsesQuery.data?.map((response) => (
                <tr key={response.id}>
                  <td>
                    {new Date(response.submitted_at).toLocaleString("es-MX")}
                  </td>
                  <td>{response.respondent_name}</td>
                  <td>{response.respondent_phone ?? "-"}</td>
                  <td>
                    {response.link_type === "open" ? "Masivo" : "Individual"}
                  </td>
                  <td>{response.template_name}</td>
                  <td>{response.interaction_reference ?? "-"}</td>
                  <td>{response.csat_score ?? "-"}</td>
                  <td>{response.nps_score ?? "-"}</td>
                </tr>
              ))}
              {!responsesQuery.data?.length ? (
                <tr>
                  <td colSpan={8}>
                    No hay respuestas para los filtros seleccionados.
                  </td>
                </tr>
              ) : null}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
