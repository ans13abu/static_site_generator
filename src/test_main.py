import subprocess
import sys
from pathlib import Path
import unittest


class MainScriptTest(unittest.TestCase):
    def test_main_script_runs_from_project_root(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        script_path = repo_root / "src" / "main.py"

        completed = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(completed.returncode, 0, msg=completed.stderr or completed.stdout)


if __name__ == "__main__":
    unittest.main()
