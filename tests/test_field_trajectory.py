"""Check the handoff boundary without calling a model."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
from trajectory import CASE, DEFAULT_PROTOTYPE, FEEDBACK, copy_prototype, freeze_continuation
from run_natural_matrix import digest


class FieldTrajectoryTest(unittest.TestCase):
    def test_handoff_copies_product_and_design_without_session_or_test_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source"
            source.mkdir()
            for path in ("index.html", "app.js", "DESIGN.md", "AGENTS.md", "session.txt",
                         "receipt-trial.json", "app.test.js"):
                (source / path).write_text(path)
            (source / ".tmp").mkdir()
            (source / ".tmp/acceptance.js").write_text("sealed")
            (source / "tests").mkdir()
            (source / "tests/acceptance.js").write_text("sealed")
            (source / "assets").mkdir()
            (source / "assets/logo.svg").write_text("accepted identity")
            target = Path(tmp) / "accepted"
            copy_prototype(source, target)
            self.assertEqual({p.name for p in target.iterdir()}, {"index.html", "app.js", "DESIGN.md", "assets"})
            self.assertEqual((target / "assets/logo.svg").read_text(), "accepted identity")

    def test_symlink_cannot_export_files_from_another_session(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.mkdir()
            (source / "index.html").write_text("")
            outside = root / "outside"
            outside.write_text("private")
            (source / "outside.js").symlink_to(outside)
            with self.assertRaisesRegex(ValueError, "Prototype contains a symlink"):
                copy_prototype(source, root / "accepted")

    def test_symlink_in_any_component_of_source_root_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            actual = root / "original"
            fixture = actual / "fixture"
            fixture.mkdir(parents=True)
            (fixture / "index.html").write_text("original")
            linked_parent = root / "alias"
            linked_parent.symlink_to(actual, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "without symlinks"):
                copy_prototype(linked_parent / "fixture", root / "accepted")
            self.assertFalse((root / "accepted").exists())

    def test_hardlink_cannot_export_an_outside_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.mkdir()
            outside = root / "outside.html"
            outside.write_text("private")
            (source / "index.html").hardlink_to(outside)
            with self.assertRaisesRegex(ValueError, "independent regular file"):
                copy_prototype(source, root / "accepted")
            self.assertFalse((root / "accepted").exists())

    def test_bundled_prototype_matches_its_recorded_provenance(self):
        provenance = (DEFAULT_PROTOTYPE / "PROVENANCE.md").read_text()
        with tempfile.TemporaryDirectory() as tmp:
            imported = Path(tmp) / "accepted"
            copy_prototype(DEFAULT_PROTOTYPE, imported)
            self.assertEqual({p.name for p in imported.iterdir()},
                             {"app.js", "index.html", "inventory.js", "style.css"})
            for asset in imported.iterdir():
                self.assertIn(f"| `{asset.name}` | `{digest(asset)}` |", provenance)

    def test_both_arms_use_one_prompt_and_clean_committed_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            prototype = work / "prototype"
            prototype.mkdir()
            (prototype / "index.html").write_text("accepted")
            checkout = work / "checkout"
            revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
            matrix = freeze_continuation(ROOT, revision, prototype, checkout)
            self.assertEqual(json.loads(matrix.read_text())["conditions"], ["control", "harness"])
            self.assertEqual(json.loads(matrix.read_text())["case_ids"], [CASE])
            cases = json.loads((matrix.parent / "cases.json").read_text())["cases"]
            self.assertEqual(cases[-1]["request"], FEEDBACK)
            target = matrix.parent / cases[-1]["fixture"]
            self.assertEqual(set(p.name for p in target.iterdir()), {"AGENTS.md", "index.html"})
            self.assertEqual((target / "index.html").read_text(), "accepted")
            status = subprocess.check_output(["git", "status", "--porcelain"], cwd=checkout, text=True)
            self.assertEqual(status, "")


if __name__ == "__main__":
    unittest.main()
