import unittest

from agent_harness_core.capabilities import (
    CapabilityDescriptor,
    Compatibility,
    ProviderRequirement,
)
from agent_harness_core.errors import ConfigurationError


class CapabilityContractTests(unittest.TestCase):
    def test_descriptor_is_data_only_and_does_not_grant_authority(self) -> None:
        descriptor = CapabilityDescriptor(
            capability_id="search",
            implementation_id="example.search",
            version="1.2.0",
            capabilities=frozenset({"query"}),
            dependencies=("http-client",),
            compatibility=Compatibility("0.1.0", "2.0.0"),
        )

        self.assertEqual("search", descriptor.capability_id)
        self.assertEqual(frozenset({"query"}), descriptor.capabilities)
        self.assertFalse(hasattr(descriptor, "activate"))
        self.assertFalse(hasattr(descriptor, "authorize"))

    def test_provider_requirement_declares_needs_without_resolving_them(self) -> None:
        requirement = ProviderRequirement("mock-provider", "1.x", frozenset({"text"}))

        self.assertEqual(frozenset({"text"}), requirement.required_capabilities)
        self.assertFalse(hasattr(requirement, "resolve"))

    def test_invalid_descriptor_identity_or_dependency_is_rejected(self) -> None:
        with self.assertRaises(ConfigurationError):
            CapabilityDescriptor("", "implementation", "1.0")
        with self.assertRaises(ConfigurationError):
            CapabilityDescriptor("search", "implementation", "1.0.0", dependencies=("search",))
        with self.assertRaises(ConfigurationError):
            CapabilityDescriptor("search", "implementation", "1.0.0", capabilities="query")
        with self.assertRaises(ConfigurationError):
            ProviderRequirement("provider", "latest")
