import { useMutation, useQuery } from "@tanstack/react-query";
import { useParams } from "react-router-dom";
import { useForm } from "react-hook-form";

import { apiFetch } from "../../api/client";
import type { PublicSurvey } from "../../api/types";

type SurveyFormValues = {
  respondent_name: string;
  respondent_email: string;
  answers: Record<string, string>;
};

export function PublicSurveyPage() {
  const { token = "" } = useParams();
  const { register, handleSubmit } = useForm<SurveyFormValues>({
    defaultValues: {
      respondent_name: "",
      respondent_email: "",
      answers: {},
    },
  });

  const surveyQuery = useQuery({
    queryKey: ["public-survey", token],
    queryFn: () => apiFetch<PublicSurvey>(`/public/surveys/${token}`, { auth: false }),
  });

  const submitMutation = useMutation({
    mutationFn: async (values: SurveyFormValues) =>
      apiFetch(`/public/surveys/${token}/responses`, {
        method: "POST",
        auth: false,
        body: JSON.stringify({
          respondent_name: values.respondent_name || null,
          respondent_email: values.respondent_email || null,
          answers: Object.entries(values.answers ?? {})
            .filter(([, value]) => value !== "")
            .map(([questionId, value]) => ({
            question_id: questionId,
            value: /^\d+(\.\d+)?$/.test(value) ? Number(value) : value,
          })),
        }),
      }),
  });

  return (
    <div className="public-screen">
      <section className="panel public-panel">
        <p className="eyebrow">Encuesta ATC</p>
        <h1>{surveyQuery.data?.template_name ?? "Cargando..."}</h1>
        <p className="muted">{surveyQuery.data?.template_description}</p>
        <p className="muted">
          {surveyQuery.data?.link_type === "open"
            ? "Comparte tu experiencia con el servicio recibido."
            : `Encuesta enviada a ${surveyQuery.data?.customer_name ?? "tu atención reciente"}.`}
        </p>

        {submitMutation.isSuccess ? (
          <div className="success-box">
            <strong>Gracias por responder.</strong>
            <p>Tus respuestas ya quedaron registradas.</p>
          </div>
        ) : (
          <form
            className="stack"
            onSubmit={handleSubmit(async (values) => {
              await submitMutation.mutateAsync(values);
            })}
          >
            {surveyQuery.data?.link_type === "open" ? (
              <>
                <label>
                  Nombre
                  <input {...register("respondent_name")} placeholder="Opcional" />
                </label>
                <label>
                  Correo
                  <input {...register("respondent_email")} type="email" placeholder="Opcional" />
                </label>
              </>
            ) : null}
            {surveyQuery.data?.questions.map((question) => (
              <label key={question.id}>
                {question.prompt}
                {question.type === "text" ? (
                  <textarea {...register(`answers.${question.id}`)} rows={4} />
                ) : question.type === "single_choice" ? (
                  <select {...register(`answers.${question.id}`)}>
                    <option value="">Selecciona</option>
                    {question.options?.map((option) => (
                      <option key={option} value={option}>
                        {option}
                      </option>
                    ))}
                  </select>
                ) : (
                  <input
                    {...register(`answers.${question.id}`)}
                    type="number"
                    min={question.min_value ?? 0}
                    max={question.max_value ?? 10}
                    placeholder={`${question.min_value ?? 0} - ${question.max_value ?? 10}`}
                  />
                )}
                {question.helper_text ? <span className="muted">{question.helper_text}</span> : null}
              </label>
            ))}

            {submitMutation.error ? <p className="field-error">{submitMutation.error.message}</p> : null}
            <button type="submit" className="primary-button" disabled={submitMutation.isPending}>
              {submitMutation.isPending ? "Enviando..." : "Enviar"}
            </button>
          </form>
        )}
      </section>
    </div>
  );
}
