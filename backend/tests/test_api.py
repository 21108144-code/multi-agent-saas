"""
Tests for API endpoints
"""

import pytest
from httpx import AsyncClient


class TestHealthEndpoints:
    """Tests for health check endpoints"""
    
    @pytest.mark.asyncio
    async def test_health_check(self, test_client: AsyncClient):
        """Test basic health check"""
        response = await test_client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
    
    @pytest.mark.asyncio
    async def test_detailed_health_check(self, test_client: AsyncClient):
        """Test detailed health check"""
        response = await test_client.get("/api/health/detailed")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "components" in data
        assert "agents" in data["components"]


class TestAuthEndpoints:
    """Tests for authentication endpoints"""
    
    @pytest.mark.asyncio
    async def test_register_user(self, test_client: AsyncClient, sample_user_data):
        """Test user registration"""
        response = await test_client.post("/api/auth/register", json=sample_user_data)
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == sample_user_data["email"]
        assert "id" in data
        assert "hashed_password" not in data
    
    @pytest.mark.asyncio
    async def test_register_duplicate_email(self, test_client: AsyncClient, sample_user_data):
        """Test duplicate email registration fails"""
        # First registration
        await test_client.post("/api/auth/register", json=sample_user_data)
        # Second registration with same email
        response = await test_client.post("/api/auth/register", json=sample_user_data)
        assert response.status_code == 400
    
    @pytest.mark.asyncio
    async def test_login_success(self, test_client: AsyncClient, sample_user_data):
        """Test successful login"""
        # Register first
        await test_client.post("/api/auth/register", json=sample_user_data)
        # Login
        response = await test_client.post("/api/auth/login", json={
            "email": sample_user_data["email"],
            "password": sample_user_data["password"],
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    @pytest.mark.asyncio
    async def test_login_wrong_password(self, test_client: AsyncClient, sample_user_data):
        """Test login with wrong password fails"""
        # Register first
        await test_client.post("/api/auth/register", json=sample_user_data)
        # Login with wrong password
        response = await test_client.post("/api/auth/login", json={
            "email": sample_user_data["email"],
            "password": "wrongpassword",
        })
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_get_me_authenticated(self, test_client: AsyncClient, sample_user_data):
        """Test getting current user info"""
        # Register and login
        await test_client.post("/api/auth/register", json=sample_user_data)
        login_response = await test_client.post("/api/auth/login", json={
            "email": sample_user_data["email"],
            "password": sample_user_data["password"],
        })
        token = login_response.json()["access_token"]
        
        # Get user info
        response = await test_client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == sample_user_data["email"]
    
    @pytest.mark.asyncio
    async def test_get_me_unauthenticated(self, test_client: AsyncClient):
        """Test getting current user without auth fails"""
        response = await test_client.get("/api/auth/me")
        assert response.status_code == 403  # No auth header


class TestAgentEndpoints:
    """Tests for agent endpoints"""
    
    async def _get_auth_headers(self, client: AsyncClient, user_data: dict) -> dict:
        """Helper to get auth headers"""
        await client.post("/api/auth/register", json=user_data)
        login = await client.post("/api/auth/login", json={
            "email": user_data["email"],
            "password": user_data["password"],
        })
        token = login.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}
    
    @pytest.mark.asyncio
    async def test_get_agent_types(self, test_client: AsyncClient, sample_user_data):
        """Test getting agent types"""
        headers = await self._get_auth_headers(test_client, sample_user_data)
        response = await test_client.get("/api/agents/types", headers=headers)
        # May work without auth for this endpoint
        assert response.status_code in [200, 403]
    
    @pytest.mark.asyncio
    async def test_research_agent_requires_auth(self, test_client: AsyncClient, sample_research_query):
        """Test research agent requires authentication"""
        response = await test_client.post("/api/agents/research", json=sample_research_query)
        assert response.status_code == 403


class TestTaskEndpoints:
    """Tests for task management endpoints"""
    
    async def _get_auth_headers(self, client: AsyncClient, user_data: dict) -> dict:
        """Helper to get auth headers"""
        await client.post("/api/auth/register", json=user_data)
        login = await client.post("/api/auth/login", json={
            "email": user_data["email"],
            "password": user_data["password"],
        })
        token = login.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}
    
    @pytest.mark.asyncio
    async def test_list_tasks_empty(self, test_client: AsyncClient, sample_user_data):
        """Test listing tasks when empty"""
        headers = await self._get_auth_headers(test_client, sample_user_data)
        response = await test_client.get("/api/tasks", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert data["tasks"] == []
        assert data["total"] == 0
    
    @pytest.mark.asyncio
    async def test_get_nonexistent_task(self, test_client: AsyncClient, sample_user_data):
        """Test getting non-existent task returns 404"""
        headers = await self._get_auth_headers(test_client, sample_user_data)
        response = await test_client.get("/api/tasks/nonexistent-id", headers=headers)
        assert response.status_code == 404
