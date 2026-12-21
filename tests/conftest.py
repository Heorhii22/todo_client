import pytest
from typing import Any


@pytest.fixture
def todo_json() -> dict[str, Any]:
    return {"userId": 1, "id": 1, "title": "test todo text", "completed": False}