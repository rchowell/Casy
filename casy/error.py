from __future__ import annotations


class Error(Exception):
    def __init__(self, message: str):
        super().__init__(message)


class Conflict(Exception):
    pass


class Absent(Exception):
    pass