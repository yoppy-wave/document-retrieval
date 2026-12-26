"""Tests for the shared CI configuration contract."""

import json
import tempfile
import unittest
from pathlib import Path

import cicd_config


class CicdConfigTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.config_path = Path(temp.name) / "application.json"

    def write(self, config: dict[str, object]) -> None:
        self.config_path.write_text(json.dumps(config), encoding="utf-8")

    def test_repository_config_exposes_shared_ci_values(self) -> None:
        self.assertEqual(
            cicd_config.values(cicd_config.load()),
            {"application_name": "app", "ci_enabled": "true"},
        )

    def test_application_name_uses_a_portable_identifier(self) -> None:
        self.write({"version": 1, "application": {"name": "Invalid_Name"}, "ci": {"enabled": True}})
        with self.assertRaisesRegex(ValueError, "lowercase"):
            cicd_config.load(self.config_path)

    def test_ci_enabled_must_be_boolean(self) -> None:
        self.write({"version": 1, "application": {"name": "app"}, "ci": {"enabled": "true"}})
        with self.assertRaisesRegex(ValueError, r"ci\.enabled must be a boolean"):
            cicd_config.load(self.config_path)