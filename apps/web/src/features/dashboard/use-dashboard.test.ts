import { describe, expect, it } from "vitest";

import type { Survey, SurveyTemplate } from "../../api/types";
import {
  deriveTemplatesForSurvey,
  findFirstActiveSurvey,
} from "./use-dashboard";

function createTemplate(overrides: Partial<SurveyTemplate>): SurveyTemplate {
  return {
    id: "template-id",
    survey_id: "survey-id",
    name: "Template",
    description: null,
    category: null,
    is_active: true,
    version: 1,
    status: "published",
    scoring_config: {},
    published_at: null,
    created_at: "2026-04-02T00:00:00Z",
    updated_at: "2026-04-02T00:00:00Z",
    questions: [],
    ...overrides,
  };
}

function createSurvey(overrides: Partial<Survey>): Survey {
  return {
    id: "survey-id",
    code: "survey-code",
    name: "Survey",
    description: null,
    category: null,
    is_active: true,
    latest_template_id: null,
    latest_version: null,
    versions_count: 0,
    created_at: "2026-04-02T00:00:00Z",
    updated_at: "2026-04-02T00:00:00Z",
    ...overrides,
  };
}

describe("deriveTemplatesForSurvey", () => {
  it("filters by survey and sorts templates by version descending", () => {
    const templates = [
      createTemplate({ id: "t1", survey_id: "s1", version: 1 }),
      createTemplate({ id: "t2", survey_id: "s2", version: 3 }),
      createTemplate({ id: "t3", survey_id: "s1", version: 4 }),
      createTemplate({ id: "t4", survey_id: "s1", version: 2 }),
    ];

    expect(
      deriveTemplatesForSurvey(templates, "s1").map((template) => template.id),
    ).toEqual(["t3", "t4", "t1"]);
  });
});

describe("findFirstActiveSurvey", () => {
  it("returns the first active survey when one exists", () => {
    const surveys = [
      createSurvey({ id: "s1", is_active: false }),
      createSurvey({ id: "s2", is_active: true }),
      createSurvey({ id: "s3", is_active: true }),
    ];

    expect(findFirstActiveSurvey(surveys)?.id).toBe("s2");
  });

  it("falls back to the first survey when none are active", () => {
    const surveys = [
      createSurvey({ id: "s1", is_active: false }),
      createSurvey({ id: "s2", is_active: false }),
    ];

    expect(findFirstActiveSurvey(surveys)?.id).toBe("s1");
  });

  it("returns undefined when the list is empty", () => {
    expect(findFirstActiveSurvey([])).toBeUndefined();
    expect(findFirstActiveSurvey(undefined)).toBeUndefined();
  });
});
