from datetime import UTC, datetime, timedelta

import jwt

from tests.conftest import register_and_login

# --- health & observability -------------------------------------------------


def test_liveness_and_readiness(client):
    assert client.get("/health/live").json() == {"status": "ok"}
    assert client.get("/health/ready").json()["database"] == "up"


def test_metrics_are_exposed(client):
    client.get("/health/live")
    body = client.get("/metrics").text
    assert "http_requests_total" in body


# --- authentication ---------------------------------------------------------


def test_register_and_me(client, auth_headers):
    me = client.get("/auth/me", headers=auth_headers).json()
    assert me["email"] == "alice@example.com"
    assert me["role"] == "user"


def test_duplicate_email_is_rejected(client):
    body = {"email": "bob@example.com", "password": "password123"}
    assert client.post("/auth/register", json=body).status_code == 201
    assert client.post("/auth/register", json=body).status_code == 409


def test_short_password_is_rejected(client):
    res = client.post("/auth/register", json={"email": "c@example.com", "password": "short"})
    assert res.status_code == 422


def test_wrong_password(client, auth_headers):
    res = client.post("/auth/token", data={"username": "alice@example.com", "password": "nope-nope"})
    assert res.status_code == 401


def test_protected_routes_need_a_token(client):
    assert client.get("/tasks").status_code == 401
    assert client.get("/tasks", headers={"Authorization": "Bearer garbage"}).status_code == 401


def test_expired_token_is_rejected(client, auth_headers):
    expired = jwt.encode(
        {"sub": "1", "exp": datetime.now(UTC) - timedelta(minutes=1)},
        "test-secret-key-with-at-least-32-bytes",
        algorithm="HS256",
    )
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {expired}"}).status_code == 401


# --- tasks CRUD -------------------------------------------------------------


def test_task_crud(client, auth_headers):
    created = client.post("/tasks", json={"title": "Write Terraform"}, headers=auth_headers)
    assert created.status_code == 201
    task_id = created.json()["id"]

    updated = client.patch(f"/tasks/{task_id}", json={"status": "done"}, headers=auth_headers)
    assert updated.json()["status"] == "done"

    assert len(client.get("/tasks?status=done", headers=auth_headers).json()) == 1
    assert client.get("/tasks?status=todo", headers=auth_headers).json() == []

    assert client.delete(f"/tasks/{task_id}", headers=auth_headers).status_code == 204
    assert client.get(f"/tasks/{task_id}", headers=auth_headers).status_code == 404


def test_users_cannot_access_each_other_tasks(client, auth_headers):
    task_id = client.post("/tasks", json={"title": "private"}, headers=auth_headers).json()["id"]
    mallory = register_and_login(client, "mallory@example.com")
    assert client.get(f"/tasks/{task_id}", headers=mallory).status_code == 404
    assert client.delete(f"/tasks/{task_id}", headers=mallory).status_code == 404
    assert client.get("/tasks", headers=mallory).json() == []


def test_invalid_status_value(client, auth_headers):
    task_id = client.post("/tasks", json={"title": "x"}, headers=auth_headers).json()["id"]
    res = client.patch(f"/tasks/{task_id}", json={"status": "archived"}, headers=auth_headers)
    assert res.status_code == 422


# --- RBAC -------------------------------------------------------------------


def test_admin_endpoints_require_admin_role(client, auth_headers):
    assert client.get("/admin/users", headers=auth_headers).status_code == 403


def test_admin_can_see_users_and_stats(client, auth_headers):
    client.post("/tasks", json={"title": "a"}, headers=auth_headers)
    admin = register_and_login(client, "admin@example.com")
    assert client.get("/auth/me", headers=admin).json()["role"] == "admin"
    assert len(client.get("/admin/users", headers=admin).json()) == 2
    assert client.get("/admin/stats", headers=admin).json()["tasks_by_status"] == {"todo": 1}


# --- configuration ----------------------------------------------------------


def test_default_secret_is_refused_in_production():
    import pytest
    from pydantic import ValidationError

    from app.config import Settings

    with pytest.raises(ValidationError):
        Settings(environment="production", jwt_secret=Settings.model_fields["jwt_secret"].default)
    with pytest.raises(ValidationError):
        Settings(jwt_secret="too-short")
