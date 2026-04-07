import { startTransition, useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { ROUTES } from "../../lib/routes";

import {
  type DashboardFilters,
  deriveTemplatesForSurvey,
  findFirstActiveSurvey,
  useDashboard,
  useSurveys,
  useSurveyTemplates,
} from "./use-dashboard";
import { SkeletonCard } from "../../components/skeleton-card";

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
              ? "Consulta los resultados de esta encuesta."
              : "Selecciona una encuesta para ver sus resultados."}
          </p>
        </div>
        <button
          type="button"
          className="ghost-button"
          onClick={() => navigate(ROUTES.templates)}
        >
          Volver a encuestas
        </button>
      </section>

      <section className="panel">
        <div className="filter-presets">
          {(
            [
              { label: "Hoy", days: 0 },
              { label: "7 días", days: 7 },
              { label: "30 días", days: 30 },
              { label: "Todo", days: null },
            ] as { label: string; days: number | null }[]
          ).map(({ label, days }) => (
            <button
              key={label}
              type="button"
              className="ghost-button"
              onClick={() =>
                startTransition(() => {
                  if (days === null) {
                    setFilters((c) => ({ ...c, startDate: "", endDate: "" }));
                  } else {
                    const today = new Date();
                    const start = new Date();
                    if (days > 0) start.setDate(start.getDate() - days);
                    setFilters((c) => ({
                      ...c,
                      startDate: start.toISOString().slice(0, 10),
                      endDate: today.toISOString().slice(0, 10),
                    }));
                  }
                })
              }
            >
              {label}
            </button>
          ))}
        </div>
        <div className="filters-inline">
          <label>
            Encuesta
            <select
              value={filters.surveyId}
              onChange={(event) =>
                startTransition(() => {
                  setFilters((current) => ({
                    ...current,
                    surveyId: event.target.value,
                    templateId: "",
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
            Versión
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
                  Versión {template.version}
                </option>
              ))}
            </select>
          </label>
        </div>
      </section>

      <section className="metric-grid">
        <article className="panel metric-card">
          <span>Enlaces publicados</span>
          <strong>{dashboardQuery.isLoading ? "—" : (summary?.total_links ?? 0)}</strong>
        </article>
        <article className="panel metric-card">
          <span>Respuestas</span>
          <strong>{dashboardQuery.isLoading ? "—" : (summary?.total_responses ?? 0)}</strong>
        </article>
        <article className="panel metric-card">
          <span>Respuestas por enlace</span>
          <strong>{dashboardQuery.isLoading ? "—" : responsesPerLink}</strong>
        </article>
        <article className="panel metric-card">
          <span>CSAT promedio</span>
          <strong>{dashboardQuery.isLoading ? "—" : `${summary?.average_csat ?? 0}%`}</strong>
        </article>
        <article className="panel metric-card accent-card">
          <span>NPS</span>
          <strong>{dashboardQuery.isLoading ? "—" : (summary?.nps ?? 0)}</strong>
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
          {dashboardQuery.isLoading ? (
            Array.from({ length: 4 }).map((_, i) => (
              <SkeletonCard key={i} />
            ))
          ) : (
            questions.map((question) => (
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
            ))
          )}
          {!dashboardQuery.isLoading && !questions.length ? (
            <p>No hay resultados por pregunta para esta encuesta.</p>
          ) : null}
        </div>
      </section>
    </div>
  );
}
