import pytest
import responses
from responses import matchers
from typing import Any
from todo_client.cli import main
from todo_client.client import BASE_URL
from todo_client.errors import ApiError, NotFoundError
from todo_client.models import Todo


@responses.activate
def test_get_todo(todo_json: dict[str, Any], capsys: pytest.CaptureFixture[str]) -> None:
    # Заготавливаем ответ от сервера
    responses.add(method=responses.GET,
                  url=f"{BASE_URL}/todos/1",
                  json=todo_json)

    # Запускаем консольную программу с аргументами
    code = main(["get", "1"])

    captured = capsys.readouterr()
    assert code == 0
    assert "[ ] 1: test todo text\n" in captured.out


@responses.activate
def test_create_todo(todo_json: dict[str, Any], capsys: pytest.CaptureFixture[str]) -> None:
    responses.add(method=responses.POST,
                  url=f"{BASE_URL}/todos",
                  json=todo_json,
                  match=[matchers.json_params_matcher({"userId": 1, "title": "test todo text", "completed": False})])

    code = main(["create", "1", "test todo text"])

    captured = capsys.readouterr()
    assert code == 0
    assert "Created 1: test todo text\n" in captured.out


@responses.activate
def test_list_todos(todo_json: dict[str, Any], capsys: pytest.CaptureFixture[str]) -> None:
    responses.add(method=responses.GET,
                  url=f"{BASE_URL}/todos",
                  json=[todo_json])

    code = main(["list"])

    captured = capsys.readouterr()
    assert code == 0
    assert "[ ] 1: test todo text\n" in captured.out


@responses.activate
def test_get_missing_todo_returns_error(capsys: pytest.CaptureFixture[str]) -> None:
    responses.add(method=responses.GET,
                  url=f"{BASE_URL}/todos/0",
                  json={},
                  status=404)

    code = main(["get", "0"])
    assert code == 1
    captured = capsys.readouterr()
    assert "Not found" in captured.err