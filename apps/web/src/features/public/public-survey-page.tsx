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
        <p className="eyebrow">Encuesta</p>
        <h1>{surveyQuery.data?.template_name ?? "Cargando..."}</h1>
        <p className="muted">{surveyQuery.data?.template_description}</p>
        <p className="muted">
          {surveyQuery.data?.link_type === "open"
            ? "Responde esta encuesta. Si quieres, puedes dejar tus datos de contacto."
            : "Responde esta encuesta. Te tomara solo unos minutos."}
        </p>

        {submitMutation.isSuccess ? (
          <div className="success-box">
            <svg width="36" height="36" viewBox="0 0 36 36" fill="none" aria-hidden="true">
              <circle cx="18" cy="18" r="17" stroke="#66c7a5" strokeWidth="2"/>
              <path d="M10 18.5l5.5 5.5L26 13" stroke="#66c7a5" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
            <strong>¡Gracias por responder!</strong>
            <p>Tus respuestas ya quedaron registradas.</p>
            <p className="muted">Puedes cerrar esta página.</p>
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
            {surveyQuery.data?.questions.map((question) => {
              const isRating =
                question.type === "scale" || question.type === "nps";

              if (isRating) {
                const min = question.min_value ?? 0;
                const max = question.max_value ?? 10;
                const values = Array.from(
                  { length: max - min + 1 },
                  (_, i) => min + i,
                );
                return (
                  <div key={question.id} className="question-block">
                    <p className="question-prompt">
                      {question.prompt}
                      {question.is_required ? (
                        <span className="required-mark" aria-label="obligatorio"> *</span>
                      ) : null}
                    </p>
                    {question.helper_text ? (
                      <span className="muted">{question.helper_text}</span>
                    ) : null}
                    <div
                      className="rating-buttons"
                      role="radiogroup"
                      aria-label={question.prompt}
                    >
                      {values.map((val) => (
                        <label key={val} className="rating-option">
                          <input
                            type="radio"
                            {...register(`answers.${question.id}`)}
                            value={String(val)}
                          />
                          <span>{val}</span>
                        </label>
                      ))}
                    </div>
                  </div>
                );
              }

              return (
                <label key={question.id}>
                  <span>
                    {question.prompt}
                    {question.is_required ? (
                      <span className="required-mark" aria-label="obligatorio"> *</span>
                    ) : null}
                  </span>
                  {question.type === "text" ? (
                    <textarea
                      {...register(`answers.${question.id}`)}
                      rows={4}
                    />
                  ) : (
                    <select {...register(`answers.${question.id}`)}>
                      <option value="">Selecciona</option>
                      {question.options?.map((option) => (
                        <option key={option} value={option}>
                          {option}
                        </option>
                      ))}
                    </select>
                  )}
                  {question.helper_text ? (
                    <span className="muted">{question.helper_text}</span>
                  ) : null}
                </label>
              );
            })}

            {submitMutation.error ? (
              <p className="field-error">{submitMutation.error.message}</p>
            ) : null}
            <button
              type="submit"
              className="primary-button"
              disabled={submitMutation.isPending}
            >
              {submitMutation.isPending ? "Enviando..." : "Enviar respuestas"}
            </button>
          </form>
        )}
      </section>
    </div>
  );
}
