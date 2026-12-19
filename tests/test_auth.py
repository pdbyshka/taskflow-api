def test_register_and_login(client):
    r = client.post(
        "/api/v1/auth/register",
        json={"email": "a@example.com", "password": "secret123"},
    )
    assert r.status_code == 201

    r = client.post(
        "/api/v1/auth/login",
        data={"username": "a@example.com", "password": "secret123"},
    )
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_duplicate_email(client):
    payload = {"email": "dup@example.com", "password": "secret123"}
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    assert client.post("/api/v1/auth/register", json=payload).status_code == 409