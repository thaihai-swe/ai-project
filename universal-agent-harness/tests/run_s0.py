"""Run the offline S0 suite and emit a machine-readable result."""

from __future__ import annotations

import argparse
import io
import json
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests.support.deterministic import network_disabled, provider_environment_isolated


class _InjectedFailure(unittest.TestCase):
    def test_injected_failure(self) -> None:
        self.fail("injected failure requested")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--inject-failure",
        action="store_true",
        help=argparse.SUPPRESS,
    )
    options = parser.parse_args()
    output = io.StringIO()
    with network_disabled(), provider_environment_isolated():
        suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
        if options.inject_failure:
            suite.addTest(_InjectedFailure("test_injected_failure"))
        result = unittest.TextTestRunner(stream=output, verbosity=0).run(suite)

    failure_count = len(result.failures) + len(result.errors) + len(result.unexpectedSuccesses)
    summary = {
        "suite": "s0",
        "status": "passed" if result.wasSuccessful() else "failed",
        "tests_run": result.testsRun,
        "failure_count": failure_count,
        "skipped_count": len(result.skipped),
        "network_disabled": True,
        "provider_environment_isolated": True,
    }
    print(json.dumps(summary, sort_keys=True))
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
