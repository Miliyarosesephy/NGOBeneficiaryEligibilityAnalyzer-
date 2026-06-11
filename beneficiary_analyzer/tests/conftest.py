import pytest
import sys, os
import asyncio
import httpx
# Ensure the project root is on the import path for the tests
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Register pytest-asyncio plugin
pytest_plugins = ["pytest_asyncio"]


# Provide an event loop fixture for pytest-asyncio
@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

from app.db import init_db
init_db()

from app.main import app

@pytest.fixture(scope="session")
async def async_client():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield client
