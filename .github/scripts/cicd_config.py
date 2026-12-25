#!/usr/bin/env python3
"""Validate and expose the repository CI/CD configuration."""

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / ".github" / "cicd" / "application.json"
NAME_PATTERN = re.compile(r"^[a-z][a-z0-9-]{0,62}$")


def fail(message: str) -> None:
    raise ValueError(message)


def required_object(value: object, name: str) -> dict[str, object]:
    if not isinstance(value, dict):
        fail(f"{name} must be an object")
    return value


def required_string(section: dict[str, object], key: str, name: str) -> str:
    value = section.get(key)
    if not isinstance(value, str) or not value:
        fail(f"{name}.{key} must be a non-empty string")
    return value


def required_bool(section: dict[str, object], key: str, name: str) -> bool:
    value = section.get(key)
    if not isinstance(value, bool):
        fail(f"{name}.{key} must be a boolean")
    return value


def load(path: Path = CONFIG_PATH) -> dict[str, object]:
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(f"CI/CD configuration is missing: {path.relative_to(ROOT)}")
    except json.JSONDecodeError as error:
        fail(f"CI/CD configuration is not valid JSON: {error.msg}")
    return validate(required_object(config, "configuration"))


def validate(config: dict[str, object]) -> dict[str, object]:
    if config.get("version") != 1:
        fail("version must be 1")

    application = required_object(config.get("application"), "application")
    name = required_string(application, "name", "application")
    if not NAME_PATTERN.fullmatch(name):
        fail("application.name must contain lowercase letters, digits, and hyphens, and start with a letter")

    ci = required_object(config.get("ci"), "ci")
    required_bool(ci, "enabled", "ci")

    return config


def values(config: dict[str, object]) -> dict[str, str]:
    application = required_object(config["application"], "application")
    ci = required_object(config["ci"], "ci")
    return {
        "application_name": str(application["name"]),
        "ci_enabled": str(ci["enabled"]).lower(),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("validate", "github-output", "json"))
    args = parser.parse_args()
    config = load()
    output = values(config)
    if args.command == "validate":
        print("CI/CD configuration is valid.")
    elif args.command == "github-output":
        for key, value in output.items():
            print(f"{key}={value}")
    else:
        print(json.dumps(output, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        raise SystemExit(str(error)) from None
