import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import type { Customer, SurveyLink } from "../../api/types";
import {
  createCustomer,
  createSurveyLink,
  getCustomers,
  getSurveyLinks,
  getSurveyTemplates,
} from "./survey-links-api";

export function useCustomers() {
  return useQuery({
    queryKey: ["customers"],
    queryFn: getCustomers,
  });
}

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

export function useCreateCustomer(onSuccess?: (customer: Customer) => void) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: createCustomer,
    onSuccess: (customer) => {
      void queryClient.invalidateQueries({ queryKey: ["customers"] });
      onSuccess?.(customer);
    },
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
