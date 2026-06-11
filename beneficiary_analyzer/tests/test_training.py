import pytest
from httpx import AsyncClient
from app.main import app

# Fixture provided by conftest.py

@pytest.mark.asyncio
async def test_train_model(async_client: AsyncClient):
    # Obtain JWT token first
    token_resp = await async_client.post(
        "/auth/token",
        data={"grant_type": "password", "username": "admin", "password": "password"},
    )
    assert token_resp.status_code == 200
    token = token_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Request training for decision_tree
    train_resp = await async_client.post(
        "/train/",
        json={"model_type": "decision_tree"},
        headers=headers,
    )
    assert train_resp.status_code == 200
    data = train_resp.json()
    # Expect model_path and some metric fields (e.g., accuracy)
    assert "model_path" in data
    assert any(k for k in data.keys() if "accuracy" in k.lower())

    # Request training for random_forest
    rf_resp = await async_client.post(
        "/train/",
        json={"model_type": "random_forest"},
        headers=headers,
    )
    assert rf_resp.status_code == 200
    rf_data = rf_resp.json()
    assert "model_path" in rf_data
    assert any(k for k in rf_data.keys() if "accuracy" in k.lower())
