from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from flowforge.domain.step_execution import StepExecution, StepExecutionStatus


class RetryPolicySchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model_config = {"extra": "forbid"}

    max_attempts: int = Field(
        default=3, ge=1, le=20, description="The maximum number of attempts for the step execution."
    )
    initial_delay_seconds: float = Field(
        default=2.0,
        ge=0.0,
        le=3600,
        allow_inf_nan=False,
        description="The initial delay for the step execution.",
    )


class CreateStepExecutionRequest(BaseModel):
    step_id: UUID = Field(..., description="The ID of the step to execute.")
    retry_policy: RetryPolicySchema = Field(
        default_factory=RetryPolicySchema, description="The retry policy for the step execution."
    )
    initial_delay_seconds: float = Field(
        default=2.0,
        ge=0.0,
        le=3600,
        allow_inf_nan=False,
        description="The initial delay for the step execution.",
    )


class StepExecutionResponse(BaseModel):
    id: UUID = Field(..., description="The ID of the step execution.")
    step_id: UUID = Field(..., description="The ID of the step being executed.")
    status: StepExecutionStatus = Field(
        ..., description="The current status of the step execution."
    )
    attempts: int = Field(..., description="The number of attempts made for this step execution.")
    max_attempts: int = Field(
        ..., description="The maximum number of attempts allowed for this step execution."
    )
    last_error: str | None = Field(
        None, description="The last error message encountered during the step execution."
    )
    initial_delay_seconds: float | None = Field(
        None,
        description="The initial delay in seconds before the first attempt of the step execution.",
    )

    @classmethod
    def from_domain(cls, step_execution: StepExecution) -> StepExecutionResponse:
        return cls(
            id=step_execution.id,
            step_id=step_execution.step_id,
            status=step_execution.status,
            attempts=step_execution.attempts,
            max_attempts=step_execution.retry_policy.max_attempts,
            last_error=step_execution.last_error,
            initial_delay_seconds=step_execution.retry_policy.initial_delay_seconds,
        )
