import { useDeferredValue, useState } from "react";

import type { SurveyResponse } from "../../api/types";
import { formatDateTime } from "../../lib/formatters";
import { LINK_TYPE_LABELS } from "../../lib/ui-labels";
import { useSurveyResponses } from "./use-survey-responses";

function exportToCsv(data: SurveyResponse[]) {
  const headers = [
    "Fecha", "Participante", "Teléfono", "Tipo de enlace",
    "Encuesta", "Referencia interna", "CSAT", "NPS",
  ];
  const rows = data.map((r) => [
    formatDateTime(r.submitted_at),
    r.respondent_name ?? "",
    r.respondent_phone ?? "",
    LINK_TYPE_LABELS[r.link_type] ?? r.link_type,
    r.template_name ?? "",
    r.interaction_reference ?? "",
    r.csat_score ?? "",
    r.nps_score ?? "",
  ]);
  const csv = [headers, ...rows]
    .map((row) =>
      row.map((cell) => `"${String(cell).replace(/"/g, '""')}"`).join(",")
    )
    .join("\n");
  const blob = new Blob(["\uFEFF" + csv], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `respuestas-${new Date().toISOString().slice(0, 10)}.csv`;
  a.click();
  URL.revokeObjectURL(url);
}

export function SurveyResponsesPage() {
  const [search, setSearch] = useState("");
  const deferredSearch = useDeferredValue(search);

  const responsesQuery = useSurveyResponses(deferredSearch);

  return (
    <div className="page">
      <section className="panel">
        <div className="section-heading">
          <div>
            <h2>Respuestas</h2>
            <p className="muted">
              Busca por referencia, encuesta, participante o teléfono.
            </p>
            {!responsesQuery.isLoading && responsesQuery.data != null ? (
              <p className="muted response-count">
                {responsesQuery.data.length}{" "}
                {responsesQuery.data.length === 1 ? "resultado" : "resultados"}
              </p>
            ) : null}
          </div>
          <div className="table-toolbar">
            <label className="search-box">
              Buscar
              <input
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder="Referencia, encuesta, participante o teléfono"
              />
            </label>
            {responsesQuery.data?.length ? (
              <button
                type="button"
                className="ghost-button"
                onClick={() => exportToCsv(responsesQuery.data!)}
              >
                Exportar CSV
              </button>
            ) : null}
          </div>
        </div>

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Fecha</th>
                <th>Participante</th>
                <th>Teléfono</th>
                <th>Tipo de enlace</th>
                <th>Encuesta</th>
                <th>Referencia interna</th>
                <th>CSAT</th>
                <th>NPS</th>
              </tr>
            </thead>
            <tbody>
              {responsesQuery.isLoading ? (
                <tr>
                  <td colSpan={8} className="td-empty">
                    <div className="spinner" />
                  </td>
                </tr>
              ) : (
                <>
                  {responsesQuery.data?.map((response) => (
                    <tr key={response.id}>
                      <td>
                        {formatDateTime(response.submitted_at)}
                      </td>
                      <td>{response.respondent_name}</td>
                      <td>{response.respondent_phone ?? "-"}</td>
                      <td>
                        {LINK_TYPE_LABELS[response.link_type] ?? response.link_type}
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
                </>
              )}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
