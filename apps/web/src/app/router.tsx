import { createBrowserRouter, Navigate } from "react-router-dom";

import { AppShell } from "../components/app-shell";
import { ProtectedRoute } from "../components/protected-route";
import { LoginPage } from "../features/auth/login-page";
import { DashboardPage } from "../features/dashboard/dashboard-page";
import { SurveyResponsesPage } from "../features/surveys/survey-responses-page";
import { SurveyTemplatesPage } from "../features/surveys/survey-templates-page";
import { PublicSurveyPage } from "../features/public/public-survey-page";

export const router = createBrowserRouter([
  {
    path: "/login",
    element: <LoginPage />,
  },
  {
    path: "/public/surveys/:token",
    element: <PublicSurveyPage />,
  },
  {
    element: <ProtectedRoute />,
    children: [
      {
        element: <AppShell />,
        children: [
          { path: "/", element: <Navigate to="/templates" replace /> },
          { path: "/templates", element: <SurveyTemplatesPage /> },
          { path: "/links", element: <Navigate to="/templates" replace /> },
          { path: "/results", element: <DashboardPage /> },
          { path: "/responses", element: <SurveyResponsesPage /> },
        ],
      },
    ],
  },
  {
    path: "*",
    element: <Navigate to="/" replace />,
  },
]);
