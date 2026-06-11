import pytest
from httpx import AsyncClient
from app.main import app

@pytest.fixture(scope="module")
async def client_with_token(async_client: AsyncClient):
    # Obtain JWT token using demo admin credentials
    token_resp = await async_client.post(
        "/auth/token",
        data={"grant_type": "password", "username": "admin", "password": "password"},
    )
    assert token_resp.status_code == 200
    token = token_resp.json()["access_token"]
    async_client.headers.update({"Authorization": f"Bearer {token}"})
    yield async_client

@pytest.mark.asyncio
async def test_create_and_get_beneficiary(client_with_token: AsyncClient):
    # Create a new beneficiary
    new_data = {
        "name": "John Doe",
        "age": 30,
        "family_income": 50000,
        "family_members": 4,
        "employment_status": "Employed",
        "education_level": "Undergraduate",
        "disability_status": "No"
    }
    create_resp = await client_with_token.post("/beneficiaries/", json=new_data)
    assert create_resp.status_code == 200
    created = create_resp.json()
    assert "id" in created
    ben_id = created["id"]

    # Retrieve the same beneficiary
    get_resp = await client_with_token.get(f"/beneficiaries/{ben_id}")
    assert get_resp.status_code == 200
    fetched = get_resp.json()
    for key, val in new_data.items():
        assert fetched[key] == val

@pytest.mark.asyncio
async def test_update_and_delete_beneficiary(client_with_token: AsyncClient):
    # Create a beneficiary to update/delete
    new_data = {
        "name": "Jane Smith",
        "age": 25,
        "family_income": 30000,
        "family_members": 3,
        "employment_status": "Student",
        "education_level": "High School",
        "disability_status": "Yes"
    }
    create_resp = await client_with_token.post("/beneficiaries/", json=new_data)
    ben = create_resp.json()
    ben_id = ben["id"]

    # Update
    update_payload = new_data.copy()
    update_payload["age"] = 26
    upd_resp = await client_with_token.put(f"/beneficiaries/{ben_id}", json=update_payload)
    assert upd_resp.status_code == 200
    updated = upd_resp.json()
    assert updated["age"] == 26

    # Delete
    del_resp = await client_with_token.delete(f"/beneficiaries/{ben_id}")
    assert del_resp.status_code == 200
    # Verify deletion
    get_resp = await client_with_token.get(f"/beneficiaries/{ben_id}")
    assert get_resp.status_code == 404

@pytest.mark.asyncio
async def test_upload_csv(client_with_token: AsyncClient):
    csv_content = (
        "name,age,family_income,family_members,employment_status,education_level,disability_status,eligibility_status\n"
        "Alice Smith,28,45000,3,Employed,Graduate,No,Eligible\n"
        "Bob Jones,34,15000,5,Unemployed,High School,Yes,Eligible\n"
    )
    files = {"file": ("test.csv", csv_content, "text/csv")}
    resp = await client_with_token.post("/beneficiaries/upload/", files=files)
    assert resp.status_code == 200
    res_data = resp.json()
    assert "Successfully imported" in res_data["detail"]
