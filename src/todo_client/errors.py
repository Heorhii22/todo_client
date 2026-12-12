class ApiError(Exception):
    """Ошибка при обращении к API."""


class NotFoundError(ApiError):
    """Ресурс не найден (404)."""