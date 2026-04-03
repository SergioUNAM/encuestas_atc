import { useParams } from "react-router-dom";
import { useForm } from "react-hook-form";

import { usePublicSurvey, useSubmitPublicSurvey } from "./use-public-survey";
import type { PublicSurveyFormValues } from "./public-survey-api";

export function PublicSurveyPage() {
  const { token = "" } = useParams();
  const { register, handleSubmit } = useForm<PublicSurveyFormValues>({
    defaultValues: {
      respondent_name: "",
      respondent_email: "",
      respondent_phone: "",
      answers: {},
    },
  });

  const surveyQuery = usePublicSurvey(token);
  const submitMutation = useSubmitPublicSurvey(token);

  return (
    <div className="public-screen">
      <section className="panel public-panel">
        <p className="eyebrow">Survey Builder</p>
        <h1>{surveyQuery.data?.template_name ?? "Cargando..."}</h1>
        <p className="muted">{surveyQuery.data?.template_description}</p>
        <p className="muted">
          {surveyQuery.data?.link_type === "open"
            ? "Comparte tu experiencia con la encuesta recibida."
            : `Invitacion enviada a ${surveyQuery.data?.recipient_name ?? "tu interaccion reciente"}.`}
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
                  <input
                    {...register("respondent_email")}
                    type="email"
                    placeholder="Opcional"
                  />
                </label>
                <label>
                  Telefono
                  <input
                    {...register("respondent_phone")}
                    type="tel"
                    placeholder="Opcional"
                  />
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
                {question.helper_text ? (
                  <span className="muted">{question.helper_text}</span>
                ) : null}
              </label>
            ))}

            {submitMutation.error ? (
              <p className="field-error">{submitMutation.error.message}</p>
            ) : null}
            <button
              type="submit"
              className="primary-button"
              disabled={submitMutation.isPending}
            >
              {submitMutation.isPending ? "Enviando..." : "Enviar"}
            </button>
          </form>
        )}
      </section>
    </div>
  );
}
