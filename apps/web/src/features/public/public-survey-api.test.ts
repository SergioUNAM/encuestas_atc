import { describe, expect, it } from "vitest";

import { buildPublicSurveySubmissionPayload } from "./public-survey-api";

describe("buildPublicSurveySubmissionPayload", () => {
  it("normalizes optional fields and converts numeric answers", () => {
    const payload = buildPublicSurveySubmissionPayload({
      respondent_name: "",
      respondent_email: "respondente@example.com",
      respondent_phone: "5512345678",
      answers: {
        q1: "5",
        q2: "Excelente servicio",
        q3: "",
      },
    });

    expect(payload).toEqual({
      respondent_name: null,
      respondent_email: "respondente@example.com",
      respondent_phone: "5512345678",
      answers: [
        { question_id: "q1", value: 5 },
        { question_id: "q2", value: "Excelente servicio" },
      ],
    });
  });
});
