import { useMutation, useQuery } from "@tanstack/react-query";
import { useParams } from "react-router-dom";
import { useForm } from "react-hook-form";

import { apiFetch } from "../../api/client";
import type { PublicSurvey } from "../../api/types";

type DynamicAnswers = Record<string, string>;

export function PublicSurveyPage() {
  const { token = "" } = useParams();
  const { register, handleSubmit } = useForm<DynamicAnswers>();

  const surveyQuery = useQuery({
    queryKey: ["public-survey", token],
    queryFn: () => apiFetch<PublicSurvey>(`/public/surveys/${token}`, { auth: false }),
  });

  const submitMutation = useMutation({
    mutationFn: async (values: DynamicAnswers) =>
      apiFetch(`/public/surveys/${token}/responses`, {
        method: "POST",
        auth: false,
        body: JSON.stringify({
          answers: Object.entries(values).map(([questionId, value]) => ({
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
        <h1>{surveyQuery.data?.template_name ?? "Cargando encuesta..."}</h1>
        <p className="muted">{surveyQuery.data?.template_description}</p>

        {submitMutation.isSuccess ? (
          <div className="success-box">
            <strong>Gracias por responder.</strong>
            <p>Tu opinion ya fue registrada correctamente.</p>
          </div>
        ) : (
          <form
            className="stack"
            onSubmit={handleSubmit(async (values) => {
              await submitMutation.mutateAsync(values);
            })}
          >
            {surveyQuery.data?.questions.map((question) => (
              <label key={question.id}>
                {question.prompt}
                {question.type === "text" ? (
                  <textarea {...register(question.id)} rows={4} />
                ) : question.type === "single_choice" ? (
                  <select {...register(question.id)}>
                    <option value="">Selecciona</option>
                    {question.options?.map((option) => (
                      <option key={option} value={option}>
                        {option}
                      </option>
                    ))}
                  </select>
                ) : (
                  <input
                    {...register(question.id)}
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
              {submitMutation.isPending ? "Enviando..." : "Enviar respuestas"}
            </button>
          </form>
        )}
      </section>
    </div>
  );
}
