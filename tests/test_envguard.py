import unittest
from pathlib import Path
import tempfile
from envguard import validate_env


class TestEnvGuard(unittest.TestCase):
    def test_valid_env(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".env.example").write_text("API_KEY=abc\nDB_HOST=localhost\n", encoding="utf-8")
            (root / ".env").write_text("API_KEY=secret123\nDB_HOST=127.0.0.1\n", encoding="utf-8")
            self.assertEqual(validate_env(root / ".env", root / ".env.example"), [])

    def test_missing_and_empty_keys(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".env.example").write_text("API_KEY=abc\nDB_HOST=localhost\n", encoding="utf-8")
            (root / ".env").write_text("API_KEY=\n", encoding="utf-8")
            problems = validate_env(root / ".env", root / ".env.example")
            self.assertEqual(
                problems,
                ["Empty value for key: API_KEY", "Missing key: DB_HOST"],
            )


if __name__ == "__main__":
    unittest.main()
