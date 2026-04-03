import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { useLocation, useNavigate } from "react-router-dom";

import { useAuth } from "./use-auth";

const schema = z.object({
  email: z.string().email("Correo invalido"),
  password: z.string().min(6, "Mínimo 6 caracteres"),
});

type LoginForm = z.infer<typeof schema>;

export function LoginPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const { login } = useAuth();

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
    setError,
  } = useForm<LoginForm>({
    resolver: zodResolver(schema),
    defaultValues: {
      email: "admin@atc.example.com",
      password: "Admin123!",
    },
  });

  const onSubmit = handleSubmit(async (values) => {
    try {
      await login(values.email, values.password);
      const nextPath =
        (location.state as { from?: { pathname?: string } } | null)?.from
          ?.pathname ?? "/";
      navigate(nextPath, { replace: true });
    } catch (error) {
      setError("root", {
        message:
          error instanceof Error
            ? error.message
            : "No fue posible iniciar sesión",
      });
    }
  });

  return (
    <div className="login-screen">
      <section className="login-hero">
        <p className="eyebrow">Survey Builder</p>
        <h1>Crea encuestas, compártelas por enlace y analiza las respuestas.</h1>
        <p>
          Diseña versiones, publica enlaces públicos y revisa resultados por
          encuesta sin depender de flujos operativos.
        </p>
      </section>

      <section className="panel auth-panel">
        <h2>Iniciar sesión</h2>
        <form onSubmit={onSubmit} className="stack">
          <label>
            Correo
            <input
              {...register("email")}
              type="email"
              placeholder="admin@atc.example.com"
            />
            {errors.email ? (
              <span className="field-error">{errors.email.message}</span>
            ) : null}
          </label>

          <label>
            Contraseña
            <input
              {...register("password")}
              type="password"
              placeholder="Tu contraseña"
            />
            {errors.password ? (
              <span className="field-error">{errors.password.message}</span>
            ) : null}
          </label>

          {errors.root ? (
            <p className="field-error">{errors.root.message}</p>
          ) : null}

          <button
            type="submit"
            className="primary-button"
            disabled={isSubmitting}
          >
            {isSubmitting ? "Entrando..." : "Entrar"}
          </button>
        </form>
      </section>
    </div>
  );
}
