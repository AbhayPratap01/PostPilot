"""API tests with the platform integrations mocked, so no real messages are sent."""
from fastapi.testclient import TestClient

from app.main import app
from app.services.platform_manager import platform_manager

client = TestClient(app)


def _use(monkeypatch, **fns):
    monkeypatch.setattr(platform_manager, "platforms", fns)


async def _ok(message):
    return {"status": "Success"}


async def _fail(message):
    return {"status": "Failed", "error": "nope"}


async def _boom(message):
    raise RuntimeError("network down")


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_publish_all_success(monkeypatch):
    _use(monkeypatch, telegram=_ok, discord=_ok)
    body = client.post("/posting", json={"message": "hello"}).json()
    assert body["success"] is True
    assert [r["platform"] for r in body["results"]] == ["telegram", "discord"]


def test_partial_failure_is_reported(monkeypatch):
    _use(monkeypatch, telegram=_ok, discord=_fail)
    body = client.post("/posting", json={"message": "hello"}).json()
    assert body["success"] is False
    assert body["results"][1]["error"] == "nope"


def test_exception_in_one_platform_does_not_break_others(monkeypatch):
    _use(monkeypatch, telegram=_boom, discord=_ok)
    body = client.post("/posting", json={"message": "hello"}).json()
    assert body["results"][0] == {"platform": "telegram", "status": "Failed", "error": "network down"}
    assert body["results"][1]["status"] == "Success"


def test_empty_and_too_long_messages_rejected():
    assert client.post("/posting", json={"message": ""}).status_code == 422
    assert client.post("/posting", json={"message": "x" * 2001}).status_code == 422
