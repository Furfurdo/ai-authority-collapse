from __future__ import annotations


class SessionError(RuntimeError):
    """Base class for session-related failures."""


class SessionNotFoundError(SessionError):
    """Raised when session id is unknown or expired."""


class InvalidSessionTransitionError(SessionError):
    """Raised when an operation is invalid for current session state."""
