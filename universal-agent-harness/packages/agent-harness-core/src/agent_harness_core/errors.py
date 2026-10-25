"""Typed errors exposed by the core contracts."""


class ConfigurationError(ValueError):
    """Raised when direct runtime configuration is invalid."""


class UnsupportedOperationError(NotImplementedError):
    """Raised for runtime operations outside the S0 construction contract."""


class ResumeUnsupported(UnsupportedOperationError):
    """Raised when an ephemeral run is asked to resume."""
