import { startTransition, useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";

import {
  type DashboardFilters,
  deriveTemplatesForSurvey,
  findFirstActiveSurvey,
  useDashboard,
  useSurveys,
  useSurveyTemplates,
} from "./use-dashboard";

export function DashboardPage() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const initialSurveyId = searchParams.get("surveyId") ?? "";
  const initialTemplateId = searchParams.get("templateId") ?? "";
  const [filters, setFilters] = useState<DashboardFilters>({
    startDate: "",
    endDate: "",
    surveyId: initialSurveyId,
    templateId: initialTemplateId,
  });

  const surveysQuery = useSurveys();
  const templatesQuery = useSurveyTemplates();
  const dashboardQuery = useDashboard(filters);

  useEffect(() => {
    if (filters.surveyId || !surveysQuery.data?.length) return;
    const first = findFirstActiveSurvey(surveysQuery.data);
    if (first) {
      setFilters((current) => ({
        ...current,
        surveyId: first.id,
        templateId: first.latest_template_id ?? "",
      }));
    }
  }, [filters.surveyId, surveysQuery.data]);

  useEffect(() => {
    if (!filters.surveyId || !templatesQuery.data?.length) return;
    const surveyTemplates = deriveTemplatesForSurvey(
      templatesQuery.data,
      filters.surveyId,
    );
    if (!surveyTemplates.length) return;
    const belongs = surveyTemplates.some((t) => t.id === filters.templateId);
    if (!belongs) {
      setFilters((current) => ({
        ...current,
        templateId: surveyTemplates[0].id,
      }));
    }
  }, [filters.surveyId, filters.templateId, templatesQuery.data]);

  const selectedSurvey = surveysQuery.data?.find(
    (s) => s.id === filters.surveyId,
  );
  const surveyTemplates = deriveTemplatesForSurvey(
    templatesQuery.data,
    filters.surveyId,
  );
  const selectedTemplate = surveyTemplates.find(
    (t) => t.id === filters.templateId,
  );
  const summary = dashboardQuery.data?.summary;
  const questions = dashboardQuery.data?.questions ?? [];
  const responsesPerLink = summary?.total_links
    ? (summary.total_responses / summary.total_links).toFixed(2)
    : "0";

  return (
    <div className="page">
      <section className="page-header">
        <div>
          <p className="eyebrow">Resultados</p>
          <h2>
            {selectedSurvey ? selectedSurvey.name : "Selecciona una encuesta"}
          </h2>
          <p className="muted">
            {selectedSurvey
              ? selectedTemplate
                ? `Consulta los resultados de esta encuesta. Version ${selectedTemplate.version}.`
                : "Consulta los resultados de esta encuesta."
              : "Selecciona una encuesta para ver sus resultados."}
          </p>
        </div>
        <button
          type="button"
          className="ghost-button"
          onClick={() => navigate("/templates")}
        >
          Volver a encuestas
        </button>
      </section>

      <section className="panel">
        <div className="filters-inline">
          <label>
            Desde
            <input
              type="date"
              value={filters.startDate}
              onChange={(event) =>
                startTransition(() => {
                  setFilters((current) => ({
                    ...current,
                    startDate: event.target.value,
                  }));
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
                  setFilters((current) => ({
                    ...current,
                    endDate: event.target.value,
                  }));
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
                  const nextSurvey = surveysQuery.data?.find(
                    (survey) => survey.id === event.target.value,
                  );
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
            Version
            <select
              value={filters.templateId}
              onChange={(event) =>
                startTransition(() => {
                  setFilters((current) => ({
                    ...current,
                    templateId: event.target.value,
                  }));
                })
              }
            >
              <option value="">Todas</option>
              {surveyTemplates.map((template) => (
                <option key={template.id} value={template.id}>
                  Version {template.version}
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
              {survey.latest_version
                ? `Version ${survey.latest_version}`
                : "Sin versiones"}{" "}
              - {survey.is_active ? "Activa" : "Inactiva"}
            </p>
            <span className="badge">{survey.versions_count} versiones</span>
          </button>
        ))}
      </section>

      <section className="metric-grid">
        <article className="panel metric-card">
          <span>Enlaces publicados</span>
          <strong>{summary?.total_links ?? 0}</strong>
        </article>
        <article className="panel metric-card">
          <span>Respuestas</span>
          <strong>{summary?.total_responses ?? 0}</strong>
        </article>
        <article className="panel metric-card">
          <span>Respuestas por enlace</span>
          <strong>{responsesPerLink}</strong>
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
          <h3>Resultados por pregunta</h3>
          <p className="muted">
            Revisa calificaciones, opciones elegidas y comentarios.
          </p>
        </div>

        <div className="question-analytics-grid">
          {questions.map((question) => (
            <article key={question.question_id} className="subpanel stack">
              <div className="template-header">
                <div>
                  <strong>{question.prompt}</strong>
                  <p className="muted">{question.responses_count} respuestas</p>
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
                          {item.count} - {item.percentage}%
                        </span>
                      </div>
                      <div className="answer-breakdown-bar">
                        <div
                          className="answer-breakdown-fill"
                          style={{ width: `${item.percentage}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              ) : null}

              {question.comments.length ? (
                <div className="stack">
                  <strong>Comentarios recientes</strong>
                  {question.comments.map((comment, index) => (
                    <p
                      key={`${question.question_id}-${index}`}
                      className="comment-chip"
                    >
                      {comment}
                    </p>
                  ))}
                </div>
              ) : null}

              {!question.breakdown.length && !question.comments.length ? (
                <p className="muted">Aun no hay datos para esta pregunta.</p>
              ) : null}
            </article>
          ))}
          {!questions.length ? (
            <p>No hay resultados por pregunta para esta encuesta.</p>
          ) : null}
        </div>
      </section>
    </div>
  );
}
