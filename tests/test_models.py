from typing import Any

import pytest

from todo_client.errors import ApiError
from todo_client.models import Todo


def test_from_dict_returns_todo() -> None:
    data = {"id": 1, "userId": 1, "title": "Test text", "completed": False}

    expected = Todo(id=1,
                    user_id=1,
                    title="Test text",
                    completed=False)

    assert Todo.from_dict(data) == expected


@pytest.mark.parametrize(("data", "message"), 
             [
                ([("id", 1), ("userId", 1), ("title", "test"), ("completed", False)], "Data must be a JSON object"),
                ({"id": 1, "userId": 1, "completed": False}, "Missing field"),
                ({"id": 1, "userId": 1, "title": "Test text", "completed": "Yes"}, "Incorrect type for 'completed' field"),
                ({"id": 1, "userId": 1, "title": "Test text", "completed": None}, "Incorrect type for 'completed' field"),
                ({"id": 1, "userId": 1, "title": "Test text", "completed": 0}, "Incorrect type for 'completed' field"),
                ({"id": 1, "userId": 1, "title": "Test text", "completed": 1}, "Incorrect type for 'completed' field")
             ])
def test_from_dict_with_invalid_data_raises(data: Any, message: str) -> None:
    with pytest.raises(ApiError, match=message):
        Todo.from_dict(data)