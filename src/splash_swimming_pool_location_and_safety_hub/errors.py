"""Application-level exceptions mapped to stable HTTP responses."""


class SplashError(Exception):
    """Base exception for expected application errors."""


class NotFoundError(SplashError):
    """Raised when a requested resource does not exist."""


class ConflictError(SplashError):
    """Raised when a business invariant prevents a requested change."""


class ValidationError(SplashError):
    """Raised when a validly shaped request violates a domain rule."""
