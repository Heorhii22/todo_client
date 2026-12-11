import pytest
import responses
from responses import matchers
from typing import Any

from todo_client.client import BASE_URL, create_todo, get_todo, list_todos
from todo_client.errors import ApiError, NotFoundError
from todo_client.models import Todo


@pytest.fixture
def todo_json() -> dict[str, Any]:
    return {"userId": 1, "id": 1, "title": "test todo text", "completed": False}


@responses.activate
def test_get_todo_returns_todo(todo_json: dict[str, Any]) -> None:
    responses.add(method=responses.GET, 
                  url=f"{BASE_URL}/todos/1",
                  json=todo_json,
                  status=200)

    todo = get_todo(1)
    assert todo == Todo(id=1, user_id=1, title="test todo text", completed=False)


@responses.activate
def test_list_todos_returns_todos(todo_json: dict[str, Any]) -> None:
    responses.add(method=responses.GET,
                  url=f"{BASE_URL}/todos?userId=1&completed=false",
                  json=[todo_json],
                  status=200)

    todos = list_todos(user_id=1, completed=False)
    assert todos == [Todo(id=1, user_id=1, title="test todo text", completed=False)]


@responses.activate
def test_create_todo() -> None:
    responses.add(method=responses.POST,
                  url=f"{BASE_URL}/todos",
                  json={"userId": 1, "id": 101, "title": "new todo", "completed": False},
                  status=201,
                  match=[matchers.json_params_matcher({"userId": 1, "title": "new todo", "completed": False})])

    new_todo = create_todo(user_id=1, title="new todo")
    assert new_todo.id == 101
    assert responses.calls[0].request.headers["Content-Type"] == "application/json"


@responses.activate
def test_get_nonexistent_todo_raises_not_found() -> None:
    responses.add(method=responses.GET,
                  url=f"{BASE_URL}/todos/999999",
                  json={},
                  status=404)

    with pytest.raises(NotFoundError, match="Not found"):
        get_todo(999999)


@responses.activate
def test_get_todo_server_error_raises() -> None:
    responses.add(method=responses.GET,
                  url=f"{BASE_URL}/todos/1",
                  json={},
                  status=500)

    with pytest.raises(ApiError, match="Server returned 500"):
        get_todo(1)



