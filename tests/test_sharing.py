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


def test_sharing_flow(client):
    token_a = _register_and_login(client, "owner@example.com")
    token_b = _register_and_login(client, "guest@example.com")
    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # A создаёт задачу
    r = client.post(
        "/api/v1/tasks",
        json={"title": "Shared task"},
        headers=headers_a,
    )
    assert r.status_code == 201
    task_id = r.json()["id"]

    # B не видит задачу до шаринга
    assert client.get("/api/v1/tasks", headers=headers_b).json() == []

    # A шарит с B
    r = client.post(
        f"/api/v1/tasks/{task_id}/share",
        json={"user_email": "guest@example.com"},
        headers=headers_a,
    )
    assert r.status_code == 201

    # B видит задачу
    r = client.get("/api/v1/tasks", headers=headers_b)
    assert len(r.json()) == 1

    # B может читать и обновлять
    assert client.get(f"/api/v1/tasks/{task_id}", headers=headers_b).status_code == 200
    assert (
        client.patch(
            f"/api/v1/tasks/{task_id}",
            json={"status": "in_progress"},
            headers=headers_b,
        ).status_code
        == 200
    )

    # B не может удалить
    assert (
        client.delete(f"/api/v1/tasks/{task_id}", headers=headers_b).status_code == 403
    )

    # A отзывает доступ
    r = client.get(f"/api/v1/tasks/{task_id}/shares", headers=headers_a)
    user_b_id = r.json()[0]["user_id"]
    assert (
        client.delete(
            f"/api/v1/tasks/{task_id}/share/{user_b_id}", headers=headers_a
        ).status_code
        == 204
    )

    # B больше не видит задачу
    assert client.get("/api/v1/tasks", headers=headers_b).json() == []