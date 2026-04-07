/**
 * Regla 7: apiFetch solo en hooks — movido fuera de SurveyResponsesPage.
 */
import { useQuery } from "@tanstack/react-query";

import { apiFetch } from "../../api/client";
import type { SurveyResponse } from "../../api/types";
import { QK } from "../../lib/query-keys";

export function useSurveyResponses(search: string) {
  return useQuery({
    queryKey: QK.responses(search),
    queryFn: () => {
      const params = new URLSearchParams();
      if (search) params.set("search", search);
      const suffix = params.toString() ? `?${params.toString()}` : "";
      return apiFetch<SurveyResponse[]>(`/responses${suffix}`);
    },
  });
}
