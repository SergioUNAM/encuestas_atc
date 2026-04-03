import { apiFetch } from "../../api/client";
import type { PublicSurvey } from "../../api/types";

export type PublicSurveyFormValues = {
  respondent_name: string;
  respondent_email: string;
  respondent_phone: string;
  answers: Record<string, string>;
};

export type PublicSurveySubmissionPayload = {
  respondent_name: string | null;
  respondent_email: string | null;
  respondent_phone: string | null;
  answers: Array<{
    question_id: string;
    value: string | number;
  }>;
};

const numericAnswerPattern = /^\d+(\.\d+)?$/;

export function buildPublicSurveySubmissionPayload(
  values: PublicSurveyFormValues,
): PublicSurveySubmissionPayload {
  return {
    respondent_name: values.respondent_name || null,
    respondent_email: values.respondent_email || null,
    respondent_phone: values.respondent_phone || null,
    answers: Object.entries(values.answers ?? {})
      .filter(([, value]) => value !== "")
      .map(([questionId, value]) => ({
        question_id: questionId,
        value: numericAnswerPattern.test(value) ? Number(value) : value,
      })),
  };
}

export function getPublicSurvey(token: string): Promise<PublicSurvey> {
  return apiFetch<PublicSurvey>(`/public/surveys/${token}`, { auth: false });
}

export function submitPublicSurvey(
  token: string,
  values: PublicSurveyFormValues,
): Promise<{ status: string; response_id: string }> {
  return apiFetch(`/public/surveys/${token}/responses`, {
    method: "POST",
    auth: false,
    body: JSON.stringify(buildPublicSurveySubmissionPayload(values)),
  });
}
