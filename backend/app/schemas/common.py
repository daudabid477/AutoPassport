from typing import Any


def ok(data: Any = None) -> dict:
    return {"success": True, "data": data, "error": None}


def fail(code: int, message: str) -> dict:
    return {"success": False, "data": None, "error": {"code": code, "message": message}}