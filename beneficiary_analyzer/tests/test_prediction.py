import pytest
from httpx import AsyncClient
from app.main import app

# Fixture provided by conftest; no local definition needed

@pytest.mark.asyncio
async def test_prediction_flow(async_client: AsyncClient):
    # Obtain JWT token
    token_resp = await async_client.post(
        "/auth/token",
        data={"grant_type": "password", "username": "admin", "password": "password"},
    )
    assert token_resp.status_code == 200
    token = token_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Ensure at least one beneficiary exists (create one)
    new_ben = {
        "name": "Test User",
        "age": 40,
        "family_income": 60000,
        "family_members": 3,
        "employment_status": "Employed",
        "education_level": "Graduate",
        "disability_status": "No",
    }
    create_resp = await async_client.post("/beneficiaries/", json=new_ben, headers=headers)
    assert create_resp.status_code == 200

    # Train a model (decision_tree) – required before prediction
    train_resp = await async_client.post(
        "/train/",
        json={"model_type": "decision_tree"},
        headers=headers,
    )
    assert train_resp.status_code == 200

    # Make a prediction request
    predict_payload = {
        "age": 40,
        "family_income": 60000,
        "family_members": 3,
        "employment_status": "Employed",
        "education_level": "Graduate",
        "disability_status": "No",
    }
    pred_resp = await async_client.post("/predict/", json=predict_payload, headers=headers)
    assert pred_resp.status_code == 200
    data = pred_resp.json()
    assert "prediction" in data
    assert "confidence" in data
    # confidence should be a float between 0 and 1
    assert isinstance(data["confidence"], float)
    assert 0.0 <= data["confidence"] <= 1.0
