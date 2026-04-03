import { apiFetch } from "../../api/client";
import type { DashboardPayload, Survey, SurveyTemplate } from "../../api/types";
import type { DashboardFilters } from "./use-dashboard";

export function getSurveys(): Promise<Survey[]> {
  return apiFetch<Survey[]>("/surveys");
}

export function getSurveyTemplates(): Promise<SurveyTemplate[]> {
  return apiFetch<SurveyTemplate[]>("/survey-templates");
}

export function getDashboard(
  filters: DashboardFilters,
): Promise<DashboardPayload> {
  const params = new URLSearchParams();
  if (filters.startDate) params.set("start_date", filters.startDate);
  if (filters.endDate) params.set("end_date", filters.endDate);
  if (filters.surveyId) params.set("survey_id", filters.surveyId);
  if (filters.templateId) params.set("template_id", filters.templateId);
  const suffix = params.toString() ? `?${params.toString()}` : "";
  return apiFetch<DashboardPayload>(`/dashboard${suffix}`);
}
