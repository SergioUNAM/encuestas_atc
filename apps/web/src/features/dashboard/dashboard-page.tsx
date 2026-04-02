import { startTransition, useEffect, useState } from "react";
import { useQuery } from "@tanstack/react-query";

import { apiFetch } from "../../api/client";
import type { DashboardPayload, Survey, SurveyTemplate } from "../../api/types";

type Filters = {
  startDate: string;
  endDate: string;
  surveyId: string;
  templateId: string;
};

export function DashboardPage() {
  const [filters, setFilters] = useState<Filters>({ startDate: "", endDate: "", surveyId: "", templateId: "" });

  const surveysQuery = useQuery({
    queryKey: ["surveys"],
    queryFn: () => apiFetch<Survey[]>("/surveys"),
  });
  const templatesQuery = useQuery({
    queryKey: ["templates"],
    queryFn: () => apiFetch<SurveyTemplate[]>("/survey-templates"),
  });

  useEffect(() => {
    if (filters.surveyId || !surveysQuery.data?.length) {
      return;
    }
    const firstActiveSurvey = surveysQuery.data.find((survey) => survey.is_active) ?? surveysQuery.data[0];
    setFilters((current) => ({
      ...current,
      surveyId: firstActiveSurvey.id,
      templateId: firstActiveSurvey.latest_template_id ?? "",
    }));
  }, [filters.surveyId, surveysQuery.data]);

  useEffect(() => {
    if (!filters.surveyId || !templatesQuery.data?.length) {
      return;
    }
    const surveyTemplates = templatesQuery.data
      .filter((template) => template.survey_id === filters.surveyId)
      .sort((left, right) => right.version - left.version);
    if (!surveyTemplates.length) {
      return;
    }

    const currentTemplateBelongsToSurvey = surveyTemplates.some((template) => template.id === filters.templateId);
    if (!currentTemplateBelongsToSurvey) {
      setFilters((current) => ({ ...current, templateId: surveyTemplates[0].id }));
    }
  }, [filters.surveyId, filters.templateId, templatesQuery.data]);

  const dashboardQuery = useQuery({
    queryKey: ["dashboard", filters],
    enabled: Boolean(filters.surveyId),
    queryFn: () => {
      const params = new URLSearchParams();
      if (filters.startDate) params.set("start_date", filters.startDate);
      if (filters.endDate) params.set("end_date", filters.endDate);
      if (filters.surveyId) params.set("survey_id", filters.surveyId);
      if (filters.templateId) params.set("template_id", filters.templateId);
      const suffix = params.toString() ? `?${params.toString()}` : "";
      return apiFetch<DashboardPayload>(`/dashboard${suffix}`);
    },
  });

  const selectedSurvey = surveysQuery.data?.find((survey) => survey.id === filters.surveyId);
  const surveyTemplates = (templatesQuery.data ?? [])
    .filter((template) => template.survey_id === filters.surveyId)
    .sort((left, right) => right.version - left.version);
  const selectedTemplate = surveyTemplates.find((template) => template.id === filters.templateId);
  const summary = dashboardQuery.data?.summary;
  const agents = dashboardQuery.data?.agents ?? [];
  const questions = dashboardQuery.data?.questions ?? [];

  return (
    <div className="page">
      <section className="page-header">
        <div>
          <p className="eyebrow">Tableros</p>
          <h2>{selectedSurvey ? selectedSurvey.name : "Selecciona una encuesta"}</h2>
          <p className="muted">
            {selectedSurvey
              ? `Consulta resultados por encuesta.${selectedTemplate ? ` Versión ${selectedTemplate.version}.` : ""}`
              : "Selecciona una encuesta para ver sus resultados."}
          </p>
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
          <label>
            Encuesta
            <select
              value={filters.surveyId}
              onChange={(event) =>
                startTransition(() => {
                  const nextSurvey = surveysQuery.data?.find((survey) => survey.id === event.target.value);
                  setFilters((current) => ({
                    ...current,
                    surveyId: event.target.value,
                    templateId: nextSurvey?.latest_template_id ?? "",
                  }));
                })
              }
            >
              <option value="">Selecciona</option>
              {surveysQuery.data?.map((survey) => (
                <option key={survey.id} value={survey.id}>
                  {survey.name}
                </option>
              ))}
            </select>
          </label>
          <label>
            Versión
            <select
              value={filters.templateId}
              onChange={(event) =>
                startTransition(() => {
                  setFilters((current) => ({ ...current, templateId: event.target.value }));
                })
              }
            >
              <option value="">Todas</option>
              {surveyTemplates.map((template) => (
                <option key={template.id} value={template.id}>
                  Versión {template.version}
                </option>
              ))}
            </select>
          </label>
        </div>
      </section>

      <section className="survey-grid">
        {surveysQuery.data?.map((survey) => (
          <button
            key={survey.id}
            type="button"
            className={`panel survey-card ${survey.id === filters.surveyId ? "selected" : ""}`}
            onClick={() =>
              startTransition(() => {
                setFilters((current) => ({
                  ...current,
                  surveyId: survey.id,
                  templateId: survey.latest_template_id ?? "",
                }));
              })
            }
          >
            <p className="eyebrow">Encuesta</p>
            <strong>{survey.name}</strong>
            <p className="muted">
              {survey.latest_version ? `Versión ${survey.latest_version}` : "Sin versiones"} ·{" "}
              {survey.is_active ? "Activa" : "Inactiva"}
            </p>
            <span className="badge">{survey.versions_count} versiones</span>
          </button>
        ))}
      </section>

      <section className="metric-grid">
        <article className="panel metric-card">
          <span>Enlaces enviados</span>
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
          <span>NPS</span>
          <strong>{summary?.nps ?? 0}</strong>
        </article>
      </section>

      <section className="panel">
        <div className="section-heading">
          <h3>Desempeño por agente</h3>
          <p className="muted">Compara envío de encuestas y respuestas por agente.</p>
        </div>

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Agente</th>
                <th>Supervisor</th>
                <th>Enlaces</th>
                <th>Respuestas</th>
                <th>Tasa</th>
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
                  <td colSpan={7}>No hay datos para los filtros seleccionados.</td>
                </tr>
              ) : null}
            </tbody>
          </table>
        </div>
      </section>

      <section className="panel">
        <div className="section-heading">
          <h3>Resultados por pregunta</h3>
          <p className="muted">Revisa calificaciones, opciones elegidas y comentarios.</p>
        </div>

        <div className="question-analytics-grid">
          {questions.map((question) => (
            <article key={question.question_id} className="subpanel stack">
              <div className="template-header">
                <div>
                  <strong>{question.prompt}</strong>
                  <p className="muted">
                    {question.responses_count} respuestas
                  </p>
                </div>
                {question.average_score !== null ? (
                  <span className="badge">
                    Promedio {question.average_score}
                  </span>
                ) : null}
              </div>

              {question.breakdown.length ? (
                <div className="stack">
                  {question.breakdown.map((item) => (
                    <div key={item.label} className="answer-breakdown-row">
                      <div className="answer-breakdown-label">
                        <span>{item.label}</span>
                        <span className="muted">
                          {item.count} · {item.percentage}%
                        </span>
                      </div>
                      <div className="answer-breakdown-bar">
                        <div className="answer-breakdown-fill" style={{ width: `${item.percentage}%` }} />
                      </div>
                    </div>
                  ))}
                </div>
              ) : null}

              {question.comments.length ? (
                <div className="stack">
                  <strong>Comentarios recientes</strong>
                  {question.comments.map((comment, index) => (
                    <p key={`${question.question_id}-${index}`} className="comment-chip">
                      {comment}
                    </p>
                  ))}
                </div>
              ) : null}

              {!question.breakdown.length && !question.comments.length ? (
                <p className="muted">Aún no hay datos para esta pregunta.</p>
              ) : null}
            </article>
          ))}
          {!questions.length ? <p>No hay resultados por pregunta para esta encuesta.</p> : null}
        </div>
      </section>
    </div>
  );
}
