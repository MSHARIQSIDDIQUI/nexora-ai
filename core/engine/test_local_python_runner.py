import tempfile
import unittest
from pathlib import Path
from local_python_runner import run

class LocalRunnerTests(unittest.TestCase):
    def test_trusted_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "main.py").write_text("assert 12 * 2 == 24", encoding="utf-8")
            self.assertEqual(run(root, "main.py").returncode, 0)

    def test_nonzero_exit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "main.py").write_text("raise SystemExit(7)", encoding="utf-8")
            self.assertEqual(run(root, "main.py").returncode, 7)

    def test_outside_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "project").mkdir()
            (root / "outside.py").write_text("pass", encoding="utf-8")
            with self.assertRaises(ValueError):
                run(root / "project", "../outside.py")

if __name__ == "__main__":
    unittest.main()
