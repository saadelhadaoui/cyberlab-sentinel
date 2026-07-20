from fastapi.testclient import TestClient


class TestAuthRoutes:
    def test_auth_status(self, client: TestClient):
        response = client.get("/api/v1/auth/")
        assert response.status_code == 200
        assert response.json()["message"] == "Auth module ready"

    def test_register_user(self, client: TestClient):
        response = client.post(
            "/api/v1/auth/register",
            json={
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "password123",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "newuser"
        assert data["email"] == "newuser@example.com"
        assert data["role"] == "analyst"
        assert data["is_active"] is True
        assert "id" in data

    def test_register_duplicate_username(self, client: TestClient, test_user):
        response = client.post(
            "/api/v1/auth/register",
            json={
                "username": test_user.username,
                "email": "different@example.com",
                "password": "password123",
            },
        )
        assert response.status_code == 409
        assert "already exists" in response.json()["detail"]

    def test_register_duplicate_email(self, client: TestClient, test_user):
        response = client.post(
            "/api/v1/auth/register",
            json={
                "username": "differentuser",
                "email": test_user.email,
                "password": "password123",
            },
        )
        assert response.status_code == 409
        assert "already exists" in response.json()["detail"]

    def test_login_success(self, client: TestClient, test_user):
        response = client.post(
            "/api/v1/auth/login",
            json={"username": test_user.username, "password": "testpass"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

        profile_response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {data['access_token']}"},
        )
        assert profile_response.status_code == 200
        assert profile_response.json()["username"] == test_user.username

    def test_login_wrong_password(self, client: TestClient, test_user):
        response = client.post(
            "/api/v1/auth/login",
            json={"username": test_user.username, "password": "wrongpassword"},
        )
        assert response.status_code == 401
        assert "Invalid username or password" in response.json()["detail"]

    def test_login_nonexistent_user(self, client: TestClient):
        response = client.post(
            "/api/v1/auth/login",
            json={"username": "nonexistent", "password": "password"},
        )
        assert response.status_code == 401

    def test_login_inactive_user(self, client: TestClient, db_session, test_user):
        test_user.is_active = False
        db_session.commit()

        response = client.post(
            "/api/v1/auth/login",
            json={"username": test_user.username, "password": "testpass"},
        )
        assert response.status_code == 401


class TestProtectedRoutes:
    def test_machines_list_requires_auth(self, client: TestClient):
        response = client.get("/api/v1/machines/")
        assert response.status_code == 401

    def test_machines_list_with_auth(self, client: TestClient, auth_headers):
        response = client.get("/api/v1/machines/", headers=auth_headers)
        assert response.status_code == 200
        assert "items" in response.json()

    def test_logs_requires_auth(self, client: TestClient):
        response = client.get("/api/v1/logs/")
        assert response.status_code == 401

    def test_alerts_requires_auth(self, client: TestClient):
        response = client.get("/api/v1/alerts/")
        assert response.status_code == 401

    def test_dashboard_requires_auth(self, client: TestClient):
        response = client.get("/api/v1/dashboard/")
        assert response.status_code == 401
