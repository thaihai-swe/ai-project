"""Side-effect-free capability and provider requirement descriptors."""

from __future__ import annotations

from dataclasses import dataclass
import re

from .errors import ConfigurationError


def _required_text(value: str, name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ConfigurationError(f"{name} must be a non-empty string")


def _version_tuple(value: str, name: str) -> tuple[int, int, int]:
    if re.fullmatch(r"\d+\.\d+\.\d+", value) is None:
        raise ConfigurationError(f"{name} must use major.minor.patch form")
    return tuple(int(part) for part in value.split("."))


def _version_requirement(value: str, name: str) -> None:
    """Accept exact semantic versions or a major wildcard such as ``1.x``."""
    if re.fullmatch(r"\d+\.\d+\.\d+|\d+\.x", value) is None:
        raise ConfigurationError(f"{name} must be X.Y.Z or MAJOR.x")


def _string_collection(value: object, name: str, *, ordered: bool) -> tuple[str, ...]:
    accepted = (tuple, list) if ordered else (tuple, list, set, frozenset)
    if isinstance(value, str) or not isinstance(value, accepted):
        raise ConfigurationError(f"{name} must be a collection of strings")
    result = tuple(value)
    if any(not isinstance(entry, str) or not entry.strip() for entry in result):
        raise ConfigurationError(f"{name} must contain non-empty strings")
    if len(set(result)) != len(result):
        raise ConfigurationError(f"{name} entries must be unique")
    return result


@dataclass(frozen=True)
class Compatibility:
    minimum_core_version: str = "0.1.0"
    maximum_core_version_exclusive: str | None = None

    def __post_init__(self) -> None:
        _required_text(self.minimum_core_version, "minimum_core_version")
        minimum = _version_tuple(self.minimum_core_version, "minimum_core_version")
        if self.maximum_core_version_exclusive is not None:
            _required_text(self.maximum_core_version_exclusive, "maximum_core_version_exclusive")
            maximum = _version_tuple(
                self.maximum_core_version_exclusive, "maximum_core_version_exclusive"
            )
            if maximum <= minimum:
                raise ConfigurationError("maximum core version must be greater than minimum")


@dataclass(frozen=True)
class CapabilityDescriptor:
    capability_id: str
    implementation_id: str
    version: str
    capabilities: frozenset[str] = frozenset()
    dependencies: tuple[str, ...] = ()
    conflicts: tuple[str, ...] = ()
    compatibility: Compatibility = Compatibility()

    def __post_init__(self) -> None:
        _required_text(self.capability_id, "capability_id")
        _required_text(self.implementation_id, "implementation_id")
        _required_text(self.version, "version")
        _version_tuple(self.version, "version")
        capabilities = _string_collection(self.capabilities, "capabilities", ordered=False)
        dependencies = _string_collection(self.dependencies, "dependencies", ordered=True)
        conflicts = _string_collection(self.conflicts, "conflicts", ordered=True)
        if not isinstance(self.compatibility, Compatibility):
            raise ConfigurationError("compatibility must be a Compatibility value")
        if self.capability_id in dependencies:
            raise ConfigurationError("capability cannot depend on itself")
        object.__setattr__(self, "capabilities", frozenset(capabilities))
        object.__setattr__(self, "dependencies", dependencies)
        object.__setattr__(self, "conflicts", conflicts)


@dataclass(frozen=True)
class ProviderRequirement:
    provider_id: str
    version: str
    required_capabilities: frozenset[str] = frozenset()

    def __post_init__(self) -> None:
        _required_text(self.provider_id, "provider_id")
        _required_text(self.version, "version")
        _version_requirement(self.version, "version")
        capabilities = _string_collection(
            self.required_capabilities, "required_capabilities", ordered=False
        )
        object.__setattr__(self, "required_capabilities", frozenset(capabilities))
