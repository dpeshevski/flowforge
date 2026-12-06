from collections.abc import Iterator
from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from flowforge.api.main import create_app


@pytest.fixture
def client() -> Iterator[TestClient]:
    app: FastAPI = create_app()

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def step_execution_id(client: TestClient) -> str:
    response = client.post(
        "/api/v1/step-executions",
        json={
            "step_id": str(uuid4()),
            "retry_policy": {
                "max_attempts": 3,
                "initial_delay_seconds": 5,
            },
        },
    )

    assert response.status_code == 201, response.text

    execution_id: object = response.json()["id"]

    assert isinstance(execution_id, str)

    return execution_id


def test_health(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_step_execution(
    client: TestClient,
) -> None:
    step_id = uuid4()

    response = client.post(
        "/api/v1/step-executions",
        json={
            "step_id": str(step_id),
            "retry_policy": {
                "max_attempts": 3,
                "initial_delay_seconds": 5,
            },
        },
    )

    assert response.status_code == 201, response.text

    data = response.json()

    assert data["step_id"] == str(step_id)
    assert data["status"] == "pending"
    assert data["attempts"] == 0


def test_get_step_execution(
    client: TestClient,
    step_execution_id: str,
) -> None:
    response = client.get(f"/api/v1/step-executions/{step_execution_id}")

    assert response.status_code == 200
    assert response.json()["id"] == step_execution_id


def test_start_step_execution(
    client: TestClient,
    step_execution_id: str,
) -> None:
    response = client.post(f"/api/v1/step-executions/{step_execution_id}/start")

    assert response.status_code == 200
    assert response.json()["status"] == "running"
    assert response.json()["attempts"] == 1


def test_cannot_start_twice(
    client: TestClient,
    step_execution_id: str,
) -> None:
    url = f"/api/v1/step-executions/{step_execution_id}/start"

    first_response = client.post(url)
    second_response = client.post(url)

    assert first_response.status_code == 200
    assert second_response.status_code == 409


def test_missing_execution_returns_404(
    client: TestClient,
) -> None:
    response = client.get(f"/api/v1/step-executions/{uuid4()}")

    assert response.status_code == 404


def test_start_missing_execution_returns_404(
    client: TestClient,
) -> None:
    response = client.post(f"/api/v1/step-executions/{uuid4()}/start")

    assert response.status_code == 404


def test_invalid_request_returns_422(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/step-executions",
        json={
            "step_id": "invalid",
        },
    )

    assert response.status_code == 422


def test_invalid_retry_policy_returns_422(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/step-executions",
        json={
            "step_id": str(uuid4()),
            "retry_policy": {
                "max_attempts": -1,
            },
        },
    )

    assert response.status_code == 422
