from typing import Annotated as Anno

from fastapi import Depends, Request

from flowforge.application.ports.repositories import StepExecutionRepository
from flowforge.application.use_cases.start_step import StartStepExecutionUseCase


def get_step_execution_repository(request: Request) -> StepExecutionRepository:
    return request.app.state.step_execution_repository


RepositoryDep = Anno[StepExecutionRepository, Depends(get_step_execution_repository)]


def get_start_step_execution_use_case(
    step_execution_repository: RepositoryDep,
) -> StartStepExecutionUseCase:
    return StartStepExecutionUseCase(step_execution_repository)


StartStepExecutionUseCaseDep = Anno[
    StartStepExecutionUseCase, Depends(get_start_step_execution_use_case)
]
