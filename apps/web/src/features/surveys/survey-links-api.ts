import { apiFetch } from "../../api/client";
import type { Customer, SurveyLink, SurveyTemplate } from "../../api/types";

export type CreateCustomerPayload = {
  full_name: string;
  email?: string | null;
  phone?: string | null;
  external_ref?: string | null;
};

export type CreateSurveyLinkPayload = {
  link_type: "unique" | "open";
  customer_id?: string | null;
  template_id: string;
  interaction_reference?: string | null;
  expires_at?: string | null;
};

export function getCustomers(): Promise<Customer[]> {
  return apiFetch<Customer[]>("/customers");
}

export function getSurveyTemplates(): Promise<SurveyTemplate[]> {
  return apiFetch<SurveyTemplate[]>("/survey-templates");
}

export function getSurveyLinks(): Promise<SurveyLink[]> {
  return apiFetch<SurveyLink[]>("/survey-links");
}

export function createCustomer(
  payload: CreateCustomerPayload,
): Promise<Customer> {
  return apiFetch<Customer>("/customers", {
    method: "POST",
    body: JSON.stringify({
      ...payload,
      email: payload.email || null,
      phone: payload.phone || null,
      external_ref: payload.external_ref || null,
    }),
  });
}

export function createSurveyLink(
  payload: CreateSurveyLinkPayload,
): Promise<SurveyLink> {
  return apiFetch<SurveyLink>("/survey-links", {
    method: "POST",
    body: JSON.stringify({
      ...payload,
      customer_id: payload.link_type === "unique" ? payload.customer_id : null,
      interaction_reference: payload.interaction_reference || null,
      expires_at: payload.expires_at || null,
    }),
  });
}
