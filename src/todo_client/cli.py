import sys
import argparse

from todo_client.client import create_todo, get_todo, list_todos
from todo_client.errors import ApiError
from todo_client.models import Todo


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="todo")
    subparser = parser.add_subparsers(dest="command", required=True)

    get_note_parser = subparser.add_parser("get", help="Get one note")
    get_note_parser.add_argument("todo_id", type=int)


    get_list_notes_parser = subparser.add_parser("list", help="Get list of notes by query")
    get_list_notes_parser.add_argument("--user", type=int)
    

    create_todo_parser = subparser.add_parser("create", help="Create todo")
    create_todo_parser.add_argument("user_id", type=int)
    create_todo_parser.add_argument("title")
    
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "get":
        try:
            todo = get_todo(args.todo_id)
            print(format_todo(todo))
    
        except ApiError as error:
            print(f"Error: {error}", file=sys.stderr)
            return 1

    if args.command == "list":
        try:
            todos = list_todos(args.user)
            for todo in todos:
                print(format_todo(todo))

        except ApiError as error:
            print(f"Error: {error}", file=sys.stderr)
            return 1

    if args.command == "create":
        try:
            new_todo = create_todo(args.user_id, args.title)
            print(f"Created {new_todo.id}: {new_todo.title}")

        except (ApiError, ValueError) as error:
            print(f"Error: {error}", file=sys.stderr)
            return 1

    return 0



def format_todo(todo: Todo) -> str:
    return (f"{'[x]' if todo.completed else '[ ]'} {todo.id}: {todo.title}")