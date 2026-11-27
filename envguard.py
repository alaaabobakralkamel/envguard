from __future__ import annotations

import argparse
from pathlib import Path
import sys


def parse_env_keys(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].strip()
        if "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key:
            values[key] = val
    return values


def validate_env(env_path: Path, example_path: Path, allow_empty: bool = False) -> list[str]:
    if not example_path.exists():
        raise FileNotFoundError(f"Template not found: {example_path}")
    if not env_path.exists():
        raise FileNotFoundError(f"Environment file not found: {env_path}")

    expected = parse_env_keys(example_path)
    actual = parse_env_keys(env_path)

    problems: list[str] = []
    for key in expected:
        if key not in actual:
            problems.append(f"Missing key: {key}")
        elif not allow_empty and actual[key] == "":
            problems.append(f"Empty value for key: {key}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate .env against a template file.")
    parser.add_argument("--env", default=".env", help="Path to .env file (default: .env)")
    parser.add_argument(
        "--example", default=".env.example", help="Path to template file (default: .env.example)"
    )
    parser.add_argument(
        "--allow-empty", action="store_true", help="Allow keys with empty values"
    )
    args = parser.parse_args()

    try:
        problems = validate_env(Path(args.env), Path(args.example), allow_empty=args.allow_empty)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if problems:
        print("Environment validation failed:")
        for item in problems:
            print(f"  - {item}")
        return 1

    print("Environment validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
