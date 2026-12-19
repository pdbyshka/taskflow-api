def _register_and_login(client, email: str) -> str:
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "secret123"},
    )
    r = client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": "secret123"},
    )
    return r.json()["access_token"]


def test_task_crud_and_filters(client):
    token = _register_and_login(client, "a@example.com")
    headers = {"Authorization": f"Bearer {token}"}

    r = client.post(
        "/api/v1/tasks",
        json={"title": "Task 1", "is_important": True},
        headers=headers,
    )
    assert r.status_code == 201
    task_id = r.json()["id"]

    r = client.get("/api/v1/tasks?important=true", headers=headers)
    assert r.status_code == 200
    assert len(r.json()) == 1

    r