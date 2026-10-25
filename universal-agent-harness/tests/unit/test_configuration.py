import unittest

from agent_harness_core.api import make_runtime
from agent_harness_core.configuration import (
    EffectiveConfig,
    HarnessConfig,
    SecretRef,
    build_effective_config,
)
from agent_harness_core.errors import ConfigurationError


class EffectiveConfigurationTests(unittest.TestCase):
    def test_configuration_is_immutable_and_digest_is_order_independent(self) -> None:
        source = {"nested": {"items": [1, 2]}, "enabled": True}
        effective = build_effective_config(HarnessConfig(values=source))
        equivalent = build_effective_config(
            HarnessConfig(values={"enabled": True, "nested": {"items": (1, 2)}})
        )

        source["nested"]["items"].append(3)
        self.assertEqual((1, 2), effective.values["nested"]["items"])
        self.assertEqual(effective.digest, equivalent.digest)
        with self.assertRaises(TypeError):
            effective.values["new"] = "value"

    def test_invalid_values_are_rejected(self) -> None:
        for values in (
            {"bad": float("nan")},
            {"bad": object()},
            {1: "bad"},
            {"api_key": "plaintext-secret"},
            {"openai_api_key": "plaintext-secret"},
            {"client_secret": "plaintext-secret"},
            {"token": "plaintext-secret"},
            {"credentials": {"value": "plaintext-secret"}},
            {"api_key": {"value": "plaintext-secret"}},
            {"clientSecret": ["plaintext-secret"]},
        ):
            with self.subTest(values=values), self.assertRaises(ConfigurationError):
                build_effective_config(HarnessConfig(values=values))

    def test_direct_effective_config_construction_validates_and_freezes(self) -> None:
        source = {"nested": ["value"]}
        effective = EffectiveConfig(source)
        source["nested"].append("changed")

        self.assertEqual(("value",), effective.values["nested"])
        self.assertEqual(
            build_effective_config(HarnessConfig(values={"nested": ["value"]})).digest,
            effective.digest,
        )

    def test_secret_reference_serialization_is_redacted(self) -> None:
        effective = build_effective_config(
            HarnessConfig(values={"provider": {"credential": SecretRef("vault://team/key")}})
        )

        self.assertEqual(
            "<redacted>", effective.to_dict()["values"]["provider"]["credential"]["$secret_ref"]
        )
        self.assertNotIn("vault://team/key", str(effective.to_dict()))

    def test_effective_config_has_no_profile_id_and_can_bind_to_run(self) -> None:
        runtime = make_runtime(HarnessConfig(values={"model": {"provider": "mock"}}))
        effective = runtime.effective_config.bind_to_run("opaque-run")

        self.assertIsInstance(effective, EffectiveConfig)
        self.assertEqual("opaque-run", effective.run_id)
        self.assertNotIn("profile", effective.to_dict())
        with self.assertRaises(ConfigurationError):
            effective.bind_to_run("another-run")
