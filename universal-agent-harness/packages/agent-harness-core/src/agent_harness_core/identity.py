"""Host-owned principal and opaque run/session identity contracts."""

from __future__ import annotations

from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Mapping, Protocol
from uuid import uuid4

from .configuration import EffectiveConfig
from .errors import ConfigurationError


@dataclass(frozen=True)
class Principal:
    subject: str
    tenant_id: str
    scopes: frozenset[str] = frozenset()
    attributes: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.subject, str) or not self.subject.strip():
            raise ValueError("principal subject must be a non-empty string")
        if not isinstance(self.tenant_id, str) or not self.tenant_id.strip():
            raise ValueError("principal tenant_id must be a non-empty string")
        scopes = self.scopes
        if isinstance(scopes, str) or not isinstance(scopes, (tuple, list, set, frozenset)):
            raise TypeError("principal scopes must be a collection of scope strings")
        if any(not isinstance(scope, str) or not scope.strip() for scope in scopes):
            raise ValueError("principal scopes must contain non-empty strings")
        if not isinstance(self.attributes, Mapping):
            raise TypeError("principal attributes must be a string-to-string mapping")
        attributes: dict[str, str] = {}
        for key, value in self.attributes.items():
            if not isinstance(key, str) or not key or not isinstance(value, str):
                raise ValueError("principal attributes must have non-empty string keys and string values")
            attributes[key] = value
        object.__setattr__(self, "scopes", frozenset(scopes))
        object.__setattr__(self, "attributes", MappingProxyType(attributes))


class IdSource(Protocol):
    def new_id(self) -> str: ...


class RandomIdSource:
    def new_id(self) -> str:
        return str(uuid4())


@dataclass(frozen=True)
class RunIdentity:
    principal: Principal
    run_id: str
    session_id: str
    config_snapshot: EffectiveConfig


def bind_run_identity(
    principal: Principal,
    *,
    session_id: str | None,
    config_snapshot: EffectiveConfig,
    id_source: IdSource,
) -> RunIdentity:
    """Bind host identity and an already prepared config snapshot to opaque IDs."""
    if not isinstance(principal, Principal):
        raise ConfigurationError("principal must be supplied by the authenticated host")
    if session_id is not None and (not isinstance(session_id, str) or not session_id):
        raise ConfigurationError("session_id must be a non-empty opaque host identifier")
    if not isinstance(config_snapshot, EffectiveConfig):
        raise ConfigurationError("config_snapshot must be an EffectiveConfig")
    run_id = id_source.new_id()
    return RunIdentity(
        principal=principal,
        run_id=run_id,
        session_id=session_id if session_id is not None else id_source.new_id(),
        config_snapshot=config_snapshot.bind_to_run(run_id),
    )
