import { useQuery } from "@tanstack/react-query";
import type { Survey, SurveyTemplate } from "../../api/types";
import { getDashboard, getSurveys, getSurveyTemplates } from "./dashboard-api";
import { QK } from "../../lib/query-keys";

export type DashboardFilters = {
  startDate: string;
  endDate: string;
  surveyId: string;
  templateId: string;
};

export function useSurveys() {
  return useQuery({
    queryKey: QK.surveys(),
    queryFn: getSurveys,
  });
}

export function useSurveyTemplates() {
  return useQuery({
    queryKey: QK.templates(),
    queryFn: getSurveyTemplates,
  });
}

export function useDashboard(filters: DashboardFilters) {
  return useQuery({
    queryKey: QK.dashboard(filters),
    enabled: Boolean(filters.surveyId),
    queryFn: () => getDashboard(filters),
  });
}

export function deriveTemplatesForSurvey(
  templates: SurveyTemplate[] | undefined,
  surveyId: string,
): SurveyTemplate[] {
  return (templates ?? [])
    .filter((t) => t.survey_id === surveyId)
    .sort((a, b) => b.version - a.version);
}

export function findFirstActiveSurvey(
  surveys: Survey[] | undefined,
): Survey | undefined {
  if (!surveys?.length) return undefined;
  return surveys.find((s) => s.is_active) ?? surveys[0];
}
