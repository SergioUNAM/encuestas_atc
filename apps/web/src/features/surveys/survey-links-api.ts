import { apiFetch } from "../../api/client";
import type { SurveyLink, SurveyTemplate } from "../../api/types";

export type CreateSurveyLinkPayload = {
  template_id: string;
  interaction_reference?: string | null;
  expires_at?: string | null;
};

export type UpdateSurveyLinkPayload = {
  interaction_reference?: string | null;
  expires_at?: string | null;
};

export function getSurveyTemplates(): Promise<SurveyTemplate[]> {
  return apiFetch<SurveyTemplate[]>("/survey-templates");
}

export function getSurveyLinks(): Promise<SurveyLink[]> {
  return apiFetch<SurveyLink[]>("/survey-links");
}

function toUtcIsoDatetime(value: string | null | undefined): string | null {
  if (!value) return null;
  return new Date(value).toISOString();
}

export function createSurveyLink(
  payload: CreateSurveyLinkPayload,
): Promise<SurveyLink> {
  return apiFetch<SurveyLink>("/survey-links", {
    method: "POST",
    body: JSON.stringify({
      ...payload,
      link_type: "open",
      interaction_reference: payload.interaction_reference || null,
      expires_at: toUtcIsoDatetime(payload.expires_at),
    }),
  });
}

export function updateSurveyLink(
  linkId: string,
  payload: UpdateSurveyLinkPayload,
): Promise<SurveyLink> {
  return apiFetch<SurveyLink>(`/survey-links/${linkId}`, {
    method: "PATCH",
    body: JSON.stringify({
      interaction_reference: payload.interaction_reference || null,
      expires_at: toUtcIsoDatetime(payload.expires_at),
    }),
  });
}
