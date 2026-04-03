from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.error_handlers import register_exception_handlers
from app.api.routes import auth, customers, dashboard, public_surveys, responses, survey_links, survey_templates, surveys
from app.core.config import settings


app = FastAPI(title=settings.app_name)
register_exception_handlers(app)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:5140"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_prefix = "/api/v1"
app.include_router(auth.router, prefix=api_prefix)
app.include_router(customers.router, prefix=api_prefix)
app.include_router(surveys.router, prefix=api_prefix)
app.include_router(survey_templates.router, prefix=api_prefix)
app.include_router(survey_links.router, prefix=api_prefix)
app.include_router(responses.router, prefix=api_prefix)
app.include_router(dashboard.router, prefix=api_prefix)
app.include_router(public_surveys.router, prefix=api_prefix)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
