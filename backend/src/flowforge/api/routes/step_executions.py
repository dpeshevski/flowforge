from uuid import UUID

from fastapi import APIRouter, HTTPException, status

from flowforge.api.dependencies import (
    RepositoryDep,
    StartStepExecutionUseCaseDep,
)
from flowforge.api.schemas.step_executions import CreateStepExecutionRequest, StepExecutionResponse
from flowforge.application.exceptions import StepExecutionNotFound
from flowforge.application.use_cases.start_step import StartStepCommand
from flowforge.domain.retry_policy import RetryPolicy
from flowforge.domain.step_execution import InvalidStepTransition, StepExecution

router = APIRouter(
    prefix="/step-executions",
    tags=["step-executions"],
)


@router.post("/", response_model=StepExecutionResponse, status_code=status.HTTP_201_CREATED)
def create_step_execution(
    payload: CreateStepExecutionRequest,
    step_execution_repository: RepositoryDep,
) -> StepExecutionResponse:
    step_execution = StepExecution(
        step_id=payload.step_id,
        retry_policy=RetryPolicy(
            max_attempts=payload.retry_policy.max_attempts,
            initial_delay_seconds=payload.retry_policy.initial_delay_seconds,
        ),
    )
    step_execution_repository.create_step_execution(step_execution)
    return StepExecutionResponse.from_domain(step_execution)


@router.get("/{step_execution_id}", response_model=StepExecutionResponse)
def get_step_execution(
    step_execution_id: UUID,
    step_execution_repository: RepositoryDep,
) -> StepExecutionResponse:
    step_execution = step_execution_repository.get_step_execution(step_execution_id)
    if not step_execution:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Step execution not found"
        )
    return StepExecutionResponse.from_domain(step_execution)


@router.post("/{step_execution_id}/start", response_model=StepExecutionResponse)
def start_step_execution(
    step_execution_id: UUID, step_execution_use_case: StartStepExecutionUseCaseDep
) -> StepExecutionResponse:
    try:
        step_execution = step_execution_use_case.execute(
            command=StartStepCommand(step_execution_id=step_execution_id)
        )
    except StepExecutionNotFound as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Step execution not found"
        ) from e
    except InvalidStepTransition as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    return StepExecutionResponse.from_domain(step_execution)
