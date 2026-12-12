from typing import Any

import requests

from todo_client.models import Todo
from todo_client.errors import ApiError, NotFoundError


BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 5


def _request(method: str, path: str, **kwargs: Any) -> Any:
    url = f"{BASE_URL}/{path}"

    try:
        response = requests.request(method, url, timeout=TIMEOUT, **kwargs)

    except requests.RequestException as error:
        raise ApiError(f"Request to {url} failed: {error}") from error

    if response.status_code == 404:
        raise NotFoundError(f"Not found {url}")

    try:
        response.raise_for_status()
    except requests.HTTPError as error:
        raise ApiError(f"Server returned {response.status_code} for {url}") from error

    try:
        return response.json()
    except requests.JSONDecodeError as error:
        raise ApiError(f"Response from {url} is not JSON") from error


def get_todo(todo_id: int) -> Todo:
    data = _request("GET", f"todos/{todo_id}")
    return Todo.from_dict(data)


def list_todos(user_id: int | None = None, completed: bool | None = None) -> list[Todo]:
    params: dict[str, str] = {}
    if user_id is not None:
        params["userId"] = str(user_id)

    if isinstance(completed, bool):
        params["completed"] = str(completed).lower()

    data = _request("GET", "todos", params=params)
    if not isinstance(data, list):
        raise ApiError("Todos must be a JSON array")

    return [Todo.from_dict(item) for item in data]


def create_todo(user_id: int, title: str) -> Todo:
    payload: dict[str, Any] = {}
    payload["userId"] = user_id

    if not title.strip():
        raise ValueError("Title cannot be empty")

    payload["title"] = title
    payload["completed"] = False

    data = _request("POST", "todos", json=payload)

    return Todo.from_dict(data)

    
    
