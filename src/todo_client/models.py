from dataclasses import dataclass
from typing import Any

from todo_client.errors import ApiError


@dataclass
class Todo:
    id: int
    user_id: int
    title: str
    completed: bool

    @classmethod
    def from_dict(cls, data: Any) -> "Todo":
        if not isinstance(data, dict):
            raise ApiError("Data must be a JSON object")

        try:
            if not isinstance(data["completed"], bool):
                raise ApiError("Incorrect type for 'completed' field")
        
            return cls(id=data["id"],
                    user_id=data["userId"],
                    title=data["title"],
                    completed=data["completed"])

        except KeyError as error:
            raise ApiError(f"Missing field in todo: {error}") from error