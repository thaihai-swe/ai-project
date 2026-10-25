"""Prove the core source imports without optional packages."""

import ast
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CORE_SOURCE = ROOT / "packages" / "agent-harness-core" / "src"
CORE_PACKAGE = CORE_SOURCE / "agent_harness_core"
FORBIDDEN_ROOTS = {"agent_harness_extensions", "agent_harness_evals"}


class CoreImportBoundaryTests(unittest.TestCase):
    def test_core_source_does_not_import_optional_packages(self) -> None:
        violations = []
        for source in CORE_PACKAGE.rglob("*.py"):
            tree = ast.parse(source.read_text(encoding="utf-8"), filename=str(source))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    roots = (alias.name.split(".", 1)[0] for alias in node.names)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    roots = (node.module.split(".", 1)[0],)
                else:
                    continue
                for root in roots:
                    if root in FORBIDDEN_ROOTS:
                        violations.append(f"{source.relative_to(ROOT)}:{node.lineno}: {root}")

        self.assertEqual([], violations, "core imports optional packages:\n" + "\n".join(violations))

    def test_core_imports_with_only_its_source_path_available(self) -> None:
        script = f"""
import importlib
import pathlib
import socket
import sys
from unittest.mock import patch

def forbid_network(*args, **kwargs):
    raise RuntimeError("network access is disabled in the core import smoke test")

patch("socket.create_connection", side_effect=forbid_network).start()
patch.object(socket.socket, "connect", forbid_network).start()
patch.object(socket.socket, "connect_ex", forbid_network).start()
try:
    socket.create_connection(("example.invalid", 443))
except RuntimeError:
    pass
else:
    raise AssertionError("network attempt was not blocked")

sys.path.insert(0, {str(CORE_SOURCE)!r})
module = importlib.import_module("agent_harness_core")
path = pathlib.Path(module.__file__).resolve()
expected = pathlib.Path({str(CORE_SOURCE)!r}).resolve()
assert path.is_relative_to(expected), (path, expected)
assert not {{"agent_harness_extensions", "agent_harness_evals"}} & sys.modules.keys()
print(path)
"""
        with tempfile.TemporaryDirectory() as working_directory:
            result = subprocess.run(
                [sys.executable, "-I", "-S", "-c", script],
                cwd=working_directory,
                check=False,
                capture_output=True,
                text=True,
            )

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn(str(CORE_PACKAGE), result.stdout)


if __name__ == "__main__":
    unittest.main()
