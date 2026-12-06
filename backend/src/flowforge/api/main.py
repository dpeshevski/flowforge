from fastapi import FastAPI

from flowforge.api.routes.step_executions import router as step_executions_router
from flowforge.infrastructure.persistence.in_memory import InMemoryStepExecutionRepository


def create_app() -> FastAPI:
    app = FastAPI(
        title="FlowForge API",
        version="0.1.0",
        description="Event-driven workflow orchestration platform",
    )

    app.state.step_execution_repository = InMemoryStepExecutionRepository()

    @app.get("/health", tags=["health"])
    def health_check() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(step_executions_router, prefix="/api/v1")
    return app


app = create_app()
