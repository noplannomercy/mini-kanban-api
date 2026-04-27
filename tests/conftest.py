import pytest
from fastapi.testclient import TestClient

import storage


@pytest.fixture(autouse=True)
def reset_storage():
    storage.reset()
    yield


@pytest.fixture
def client():
    from main import app
    return TestClient(app)
