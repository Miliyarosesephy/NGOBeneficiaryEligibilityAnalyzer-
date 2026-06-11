import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_token_obtain(async_client: AsyncClient):
    response = await async_client.post(
        "/auth/token",
        data={"grant_type": "password", "username": "admin", "password": "password"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
