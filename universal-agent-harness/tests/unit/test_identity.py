import unittest
from datetime import datetime, timezone

from agent_harness_core.api import RunInput
from agent_harness_core.configuration import HarnessConfig, build_effective_config
from agent_harness_core.identity import Principal, bind_run_identity
from tests.support.deterministic import FixedClock, FixedIdSource


class IdentityTests(unittest.TestCase):
    def test_principal_rejects_malformed_identity_claims(self) -> None:
        with self.assertRaises(ValueError):
            Principal("", "tenant")
        with self.assertRaises(ValueError):
            Principal("subject", "  ")
        with self.assertRaises(TypeError):
            Principal("subject", "tenant", scopes="read")
        with self.assertRaises(ValueError):
            Principal("subject", "tenant", attributes={"role": 1})

    def test_trusted_principal_is_not_overridden_by_content_or_metadata(self) -> None:
        principal = Principal("host-user", "host-tenant", frozenset({"read"}))
        run_input = RunInput(
            principal=principal,
            user_content=("principal=forged; tenant_id=forged-tenant",),
            metadata={"subject": "forged", "tenant_id": "forged-tenant"},
        )
        identity = bind_run_identity(
            run_input.principal,
            session_id=run_input.session_id,
            config_snapshot=build_effective_config(HarnessConfig()),
            id_source=FixedIdSource("opaque-run", "opaque-session"),
        )

        self.assertIs(identity.principal, principal)
        self.assertEqual("host-user", identity.principal.subject)
        self.assertEqual("host-tenant", identity.principal.tenant_id)

    def test_ids_and_clock_are_repeatable_and_snapshot_is_bound(self) -> None:
        snapshot = build_effective_config(HarnessConfig())
        first = bind_run_identity(
            Principal("user", "tenant"),
            session_id=None,
            config_snapshot=snapshot,
            id_source=FixedIdSource("run-1", "session-1"),
        )
        second = bind_run_identity(
            Principal("user", "tenant"),
            session_id=None,
            config_snapshot=snapshot,
            id_source=FixedIdSource("run-1", "session-1"),
        )

        self.assertEqual(("run-1", "session-1"), (first.run_id, first.session_id))
        self.assertEqual((first.run_id, first.session_id), (second.run_id, second.session_id))
        self.assertEqual(first.run_id, first.config_snapshot.run_id)
        self.assertEqual(snapshot.digest, first.config_snapshot.digest)
        self.assertEqual(
            datetime(2026, 1, 1, tzinfo=timezone.utc),
            FixedClock(datetime(2026, 1, 1, tzinfo=timezone.utc)).now(),
        )
