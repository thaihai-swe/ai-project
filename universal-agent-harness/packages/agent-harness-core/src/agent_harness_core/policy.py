"""Minimal policy contract and restrictive default."""

from __future__ import annotations

from enum import StrEnum
from typing import Protocol


class PolicyDecision(StrEnum):
    ALLOW = "allow"
    DENY = "deny"
    REQUIRE_APPROVAL = "require_approval"


class PolicyEngine(Protocol):
    """Host supplied policy implementation contract."""

    async def authorize(self, intent: object, context: object) -> PolicyDecision:
        """Evaluate an intent; concrete decisions are supplied by a host."""


class DenyAllPolicy:
    """Core default that never authorizes an effect."""

    async def authorize(self, intent: object, context: object) -> PolicyDecision:
        return PolicyDecision.DENY
