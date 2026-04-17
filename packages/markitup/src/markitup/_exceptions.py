"""
markitup exceptions
"""


class MarkItUpException(Exception):
    """Base exception for markitup."""
    pass


class UnsupportedFormatException(MarkItUpException):
    """Raised when an output format is not supported."""
    pass


class MissingDependencyException(MarkItUpException):
    """Raised when a required dependency is not installed."""
    pass


MISSING_DEPENDENCY_MESSAGE = (
    "The '{converter}' converter requires the '{extension}' feature. "
    "Install it with: pip install 'markitup[{feature}]'"
)
