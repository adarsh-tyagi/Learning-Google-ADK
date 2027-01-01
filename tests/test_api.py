
import pytest

import httpx

from types import SimpleNamespace

from api import app, get_service

from hr_assistant.services.api_execution_service import (
    SessionNotFound,
)


class FakeAgentService:

    def __init__(self):

        self.sessions = {

            ("user_101", "session-101"),

            ("user_102", "session-102"),
        }

    async def create_session(
        self,
        principal,
    ):

        session_id = (
            f"session-{principal.employee_id}"
        )

        self.sessions.add(
            (principal.user_id, session_id)
        )

        return SimpleNamespace(
            id=session_id
        )

    async def get_session(
        self,
        principal,
        session_id,
    ):

        key = (
            principal.user_id,
            session_id,
        )

        if key not in self.sessions:

            raise SessionNotFound()

        return SimpleNamespace(
            id=session_id
        )

    async def chat(
        self,
        principal,
        session_id,
        message,
    ):

        await self.get_session(
            principal,
            session_id,
        )

        return {

            "session_id": session_id,

            "response": (
                "Employees receive 20 annual leave days."
            ),
        }


@pytest.fixture
def configured_app(monkeypatch):

    monkeypatch.setenv(

        "HR_USER_101_TOKEN",

        "unit-test-token-101",
    )

    monkeypatch.setenv(

        "HR_USER_102_TOKEN",

        "unit-test-token-102",
    )

    fake_service = FakeAgentService()

    app.dependency_overrides[get_service] = (
        lambda: fake_service
    )

    yield app

    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_authenticated_chat(
    configured_app,
):

    transport = httpx.ASGITransport(
        app=configured_app
    )

    async with httpx.AsyncClient(

        transport=transport,

        base_url="http://test",
    ) as client:

        response = await client.post(

            "/chat",

            headers={

                "Authorization":
                    "Bearer unit-test-token-101",
            },

            json={

                "session_id": "session-101",

                "message": "Annual leave policy?",
            },
        )

    assert response.status_code == 200

    assert "20" in response.json()["response"]


@pytest.mark.asyncio
async def test_missing_authentication(
    configured_app,
):

    transport = httpx.ASGITransport(
        app=configured_app
    )

    async with httpx.AsyncClient(

        transport=transport,

        base_url="http://test",
    ) as client:

        response = await client.post(

            "/sessions"
        )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_cross_user_session_access(
    configured_app,
):

    transport = httpx.ASGITransport(
        app=configured_app
    )

    async with httpx.AsyncClient(

        transport=transport,

        base_url="http://test",
    ) as client:

        response = await client.get(

            "/sessions/session-101",

            headers={

                "Authorization":
                    "Bearer unit-test-token-102",
            },
        )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_invalid_chat_request(
    configured_app,
):

    transport = httpx.ASGITransport(
        app=configured_app
    )

    async with httpx.AsyncClient(

        transport=transport,

        base_url="http://test",
    ) as client:

        response = await client.post(

            "/chat",

            headers={

                "Authorization":
                    "Bearer unit-test-token-101",
            },

            json={

                "session_id": "session-101",

                "message": "",
            },
        )

    assert response.status_code == 422
