import { useMutation, useQuery } from "@tanstack/react-query";

import {
  getPublicSurvey,
  submitPublicSurvey,
  type PublicSurveyFormValues,
} from "./public-survey-api";
import { QK } from "../../lib/query-keys";

export function usePublicSurvey(token: string) {
  return useQuery({
    queryKey: QK.publicSurvey(token),
    enabled: Boolean(token),
    queryFn: () => getPublicSurvey(token),
  });
}

export function useSubmitPublicSurvey(token: string) {
  return useMutation({
    mutationFn: (values: PublicSurveyFormValues) =>
      submitPublicSurvey(token, values),
  });
}
