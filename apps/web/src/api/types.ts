export type Role = "admin" | "supervisor" | "agent";

export type SessionUser = {
  id: string;
  full_name: string;
  email: string;
  role: Role;
  supervisor_id: string | null;
  created_at: string;
};

export type LoginResponse = {
  access_token: string;
  token_type: string;
};

export type Customer = {
  id: string;
  full_name: string;
  email: string | null;
  phone: string | null;
  external_ref: string | null;
  created_at: string;
};

export type QuestionType = "scale" | "single_choice" | "text" | "nps";

export type SurveyQuestion = {
  id?: string;
  prompt: string;
  helper_text?: string | null;
  type: QuestionType;
  is_required: boolean;
  is_active: boolean;
  display_order: number;
  options?: string[] | null;
  min_value?: number | null;
  max_value?: number | null;
};

export type SurveyTemplate = {
  id: string;
  name: string;
  description: string | null;
  is_active: boolean;
  version: number;
  scoring_config: Record<string, unknown>;
  created_at: string;
  updated_at: string;
  questions: SurveyQuestion[];
};

export type SurveyLink = {
  id: string;
  token: string;
  url: string;
  status: string;
  interaction_reference: string | null;
  expires_at: string | null;
  created_at: string;
  customer_id: string;
  template_id: string;
  created_by_id: string;
};

export type DashboardPayload = {
  summary: {
    total_links: number;
    total_responses: number;
    response_rate: number;
    average_csat: number;
    nps: number;
  };
  agents: {
    agent_id: string;
    agent_name: string;
    supervisor_id: string | null;
    supervisor_name: string | null;
    links_sent: number;
    responses_count: number;
    response_rate: number;
    average_csat: number;
    nps: number;
  }[];
};

export type SurveyResponse = {
  id: string;
  submitted_at: string;
  csat_score: number | null;
  nps_score: number | null;
  customer_name: string;
  agent_name: string;
  supervisor_name: string | null;
  template_name: string;
  interaction_reference: string | null;
};

export type PublicSurvey = {
  customer_name: string;
  template_name: string;
  template_description: string | null;
  questions: {
    id: string;
    prompt: string;
    helper_text: string | null;
    type: QuestionType;
    is_required: boolean;
    display_order: number;
    options?: string[] | null;
    min_value?: number | null;
    max_value?: number | null;
  }[];
};
