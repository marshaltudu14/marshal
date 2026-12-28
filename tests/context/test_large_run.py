"""The large made-up run stays within the reading limits after a context reset."""
import subprocess
import sys
import unittest
from pathlib import Path


class LargeRun(unittest.TestCase):
    def test_stays_within_the_limits(self):
        script = Path(__file__).with_name("large_run.py")
        run = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, timeout=120)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)


if __name__ == "__main__":
    unittest.main()
