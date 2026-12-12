import json

import pytest
import responses
import requests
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


@responses.activate
def test_no_connection_to_server_raises() -> None:
    responses.add(method=responses.GET,
                  url=f"{BASE_URL}/todos/1",
                  body=requests.ConnectionError("no network"))
    
    with pytest.raises(ApiError, match="no network"):
        get_todo(1)


@responses.activate
def test_server_response_timeout_raises() -> None:
    responses.add(method=responses.GET,
                  url=f"{BASE_URL}/todos/1",
                  body=requests.Timeout("server response timeout"))

    with pytest.raises(ApiError, match="timeout"):
        get_todo(1)


@responses.activate
def test_server_response_not_json_raises() -> None:
    responses.add(method=responses.GET,
                  url=f"{BASE_URL}/todos/1",
                  body="<html>not JSON response</html>",
                  status=200)

    with pytest.raises(ApiError, match="not JSON"):
        get_todo(1)


@responses.activate
def test_list_todos_object_instead_of_list_raises(todo_json: dict[str, Any]) -> None:
    responses.add(method=responses.GET,
                  url=f"{BASE_URL}/todos",
                  json=todo_json)

    with pytest.raises(ApiError, match="Todos must be a JSON array"):
        list_todos()


@responses.activate
def test_get_todo_list_instead_of_object_raises(todo_json: dict[str, Any]) -> None:
    responses.add(method=responses.GET,
                  url=f"{BASE_URL}/todos/1",
                  json=[todo_json])

    with pytest.raises(ApiError, match="Data must be a JSON object"):
        get_todo(1)


@responses.activate
def test_list_completed_todos_returns_todos(todo_json: dict[str, Any]) -> None:
    todo_json["completed"] = True
    responses.add(method=responses.GET,
                  url=f"{BASE_URL}/todos?completed=true",
                  json=[todo_json])

    todos = list_todos(completed=True)
    assert todos == [Todo(1, 1, "test todo text", True)]


@responses.activate
def test_list_todos_with_no_query_params(todo_json: dict[str, Any]) -> None:
    responses.add(method=responses.GET,
                  url=f"{BASE_URL}/todos",
                  json=[todo_json])

    todos = list_todos()
    assert todos == [Todo(1, 1, "test todo text", False)]
    assert responses.calls[0].request.url == f"{BASE_URL}/todos"


@responses.activate
def test_create_todo_with_no_title_raises() -> None:
    with pytest.raises(ValueError, match="Title cannot be empty"):
        create_todo(user_id=1, title="")