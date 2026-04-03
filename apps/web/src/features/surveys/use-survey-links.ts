import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  createSurveyLink,
  getSurveyLinks,
  getSurveyTemplates,
  updateSurveyLink,
} from "./survey-links-api";
import type { SurveyLink } from "../../api/types";

export function useSurveyTemplates() {
  return useQuery({
    queryKey: ["templates"],
    queryFn: getSurveyTemplates,
  });
}

export function useSurveyLinks() {
  return useQuery({
    queryKey: ["links"],
    queryFn: getSurveyLinks,
  });
}

export function useCreateSurveyLink(onSuccess?: (link: SurveyLink) => void) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: createSurveyLink,
    onSuccess: (link) => {
      void queryClient.invalidateQueries({ queryKey: ["links"] });
      onSuccess?.(link);
    },
  });
}

export function useUpdateSurveyLink(onSuccess?: (link: SurveyLink) => void) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({
      linkId,
      payload,
    }: {
      linkId: string;
      payload: {
        interaction_reference?: string | null;
        expires_at?: string | null;
      };
    }) => updateSurveyLink(linkId, payload),
    onSuccess: (link) => {
      void queryClient.invalidateQueries({ queryKey: ["links"] });
      onSuccess?.(link);
    },
  });
}
