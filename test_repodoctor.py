import tempfile
import unittest
from pathlib import Path

import repodoctor


class RepoDoctorTests(unittest.TestCase):
    def test_empty_repo_scores_zero(self):
        with tempfile.TemporaryDirectory() as d:
            report = repodoctor.run_check(d)
            self.assertEqual(report["score"], 0)

    def test_readme_and_license_score(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "README.md").write_text("# x")
            (Path(d) / "LICENSE").write_text("MIT")
            self.assertEqual(repodoctor.run_check(d)["score"], 50)

    def test_init_creates_everything_and_scores_100(self):
        with tempfile.TemporaryDirectory() as d:
            created = repodoctor.run_init(d, "demo", "Jane")
            self.assertEqual(len(created), len(repodoctor.CHECKS))
            self.assertEqual(repodoctor.run_check(d)["score"], 100)
            self.assertIn("Jane", (Path(d) / "LICENSE").read_text())

    def test_init_never_overwrites(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "README.md").write_text("mine")
            repodoctor.run_init(d, "demo", "Jane")
            self.assertEqual((Path(d) / "README.md").read_text(), "mine")

    def test_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            repodoctor.run_init(d, "demo", "Jane", dry_run=True)
            self.assertEqual(list(Path(d).iterdir()), [])

    def test_min_score_exit_code(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(repodoctor.main(["check", d, "--min-score", "50"]), 1)
            self.assertEqual(repodoctor.main(["check", d]), 0)

    def test_short_readme_warns(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "README.md").write_text("# x")
            self.assertTrue(repodoctor.run_check(d)["warnings"])


if __name__ == "__main__":
    unittest.main()
