import { useQuery } from "@tanstack/react-query";
import type { Survey, SurveyTemplate } from "../../api/types";
import { getDashboard, getSurveys, getSurveyTemplates } from "./dashboard-api";

export type DashboardFilters = {
  startDate: string;
  endDate: string;
  surveyId: string;
  templateId: string;
};

export function useSurveys() {
  return useQuery({
    queryKey: ["surveys"],
    queryFn: getSurveys,
  });
}

export function useSurveyTemplates() {
  return useQuery({
    queryKey: ["templates"],
    queryFn: getSurveyTemplates,
  });
}

export function useDashboard(filters: DashboardFilters) {
  return useQuery({
    queryKey: ["dashboard", filters],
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
