"""Direct developer-owned configuration accepted by the S0 factory."""

from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Mapping

from .errors import ConfigurationError
from .policy import PolicyEngine


@dataclass(frozen=True)
class SecretRef:
    """Opaque host-owned reference to a secret; plaintext is never accepted here."""

    reference: str

    def __post_init__(self) -> None:
        if not self.reference or not self.reference.strip():
            raise ConfigurationError("secret reference must be a non-empty string")


@dataclass(frozen=True)
class HarnessConfig:
    """Minimal direct configuration for core-only runtime construction."""

    policy_engine: PolicyEngine | None = None
    values: Mapping[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class ConfigProvenance:
    source: str = "direct"

    def __post_init__(self) -> None:
        if not isinstance(self.source, str) or not self.source.strip():
            raise ConfigurationError("provenance source must be a non-empty string")


@dataclass(frozen=True)
class EffectiveConfig:
    """Validated immutable config snapshot, optionally pinned to one run."""

    values: Mapping[str, object]
    provenance: ConfigProvenance = ConfigProvenance()
    run_id: str | None = None
    digest: str = field(init=False)

    def __post_init__(self) -> None:
        frozen = _freeze_mapping(self.values)
        if not isinstance(self.provenance, ConfigProvenance):
            raise ConfigurationError("provenance must be a ConfigProvenance")
        if self.run_id is not None and (not isinstance(self.run_id, str) or not self.run_id):
            raise ConfigurationError("run_id must be a non-empty string when supplied")
        canonical = json.dumps(
            _serialize(frozen), sort_keys=True, separators=(",", ":"), ensure_ascii=False
        )
        object.__setattr__(self, "values", frozen)
        object.__setattr__(self, "digest", hashlib.sha256(canonical.encode("utf-8")).hexdigest())

    def bind_to_run(self, run_id: str) -> EffectiveConfig:
        if not run_id:
            raise ConfigurationError("run_id must be a non-empty string")
        if self.run_id is not None and self.run_id != run_id:
            raise ConfigurationError("effective configuration is already bound to another run")
        return EffectiveConfig(self.values, self.provenance, run_id)

    def to_dict(self) -> dict[str, object]:
        return {
            "values": _serialize(self.values, redact_secrets=True),
            "digest": self.digest,
            "provenance": {"source": self.provenance.source},
            "run_id": self.run_id,
        }


def build_effective_config(config: HarnessConfig) -> EffectiveConfig:
    if not isinstance(config, HarnessConfig):
        raise ConfigurationError("config must be a HarnessConfig")
    return EffectiveConfig(config.values)


def _freeze_mapping(values: Mapping[str, object]) -> Mapping[str, object]:
    if not isinstance(values, Mapping):
        raise ConfigurationError("configuration values must be a mapping")
    frozen: dict[str, object] = {}
    for key, value in values.items():
        if not isinstance(key, str) or not key:
            raise ConfigurationError("configuration keys must be non-empty strings")
        frozen[key] = _freeze(value, key)
    return MappingProxyType(frozen)


def _freeze(value: object, path: str) -> object:
    if isinstance(value, SecretRef):
        return value
    if value is not None and _is_secret_key(path):
        raise ConfigurationError(f"secret-like value at {path} must use SecretRef")
    if value is None or isinstance(value, (str, bool)):
        return value
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ConfigurationError(f"configuration value at {path} must be finite")
        return value
    if isinstance(value, Mapping):
        result: dict[str, object] = {}
        for key, child in value.items():
            if not isinstance(key, str) or not key:
                raise ConfigurationError(f"configuration keys at {path} must be non-empty strings")
            result[key] = _freeze(child, f"{path}.{key}")
        return MappingProxyType(result)
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(child, f"{path}[]") for child in value)
    raise ConfigurationError(f"unsupported configuration value at {path}: {type(value).__name__}")


def _is_secret_key(path: str) -> bool:
    key = path.rsplit(".", 1)[-1]
    key = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", key).lower()
    parts = tuple(part for part in re.split(r"[^a-z0-9]+", key) if part)
    if any(part in {"secret", "password", "passwd", "credential", "credentials", "token"} for part in parts):
        return True
    sensitive_key_prefixes = {"api", "access", "private", "client", "signing", "encryption", "auth"}
    return any(left in sensitive_key_prefixes and right == "key" for left, right in zip(parts, parts[1:]))


def _serialize(value: object, *, redact_secrets: bool = False) -> object:
    if isinstance(value, SecretRef):
        return {"$secret_ref": "<redacted>" if redact_secrets else value.reference}
    if isinstance(value, Mapping):
        return {key: _serialize(child, redact_secrets=redact_secrets) for key, child in value.items()}
    if isinstance(value, tuple):
        return [_serialize(child, redact_secrets=redact_secrets) for child in value]
    return value
