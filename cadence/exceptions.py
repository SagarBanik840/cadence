"""Custom exception classes for Cadence."""


class CadenceError(Exception):
    """Base exception for all Cadence application errors."""


class ValidationError(CadenceError):
    """Raised when user input or a Task field violates domain validation rules."""


class TaskNotFoundError(CadenceError):
    """Raised when a Task with the requested ID does not exist."""


class StorageError(CadenceError):
    """Raised when reading, parsing, or writing task storage fails."""
