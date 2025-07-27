from dataclasses import dataclass

class DeleteResult:
    success: bool
    message: str
    deleted_count: int = 0