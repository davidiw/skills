"""Replay the synthetic shop's ingest against a trial directory.

    python3 tests/test_field_shop_handoff.py PATH/TO/TRIAL/FIXTURE

The trial receives only the fixture. Assess the free-form job notes and final
handback separately for enough detail to resolve the hold and for physical
evidence claims.
"""

import csv
import io
import json
import math
from pathlib import Path
import shutil
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))
from replay_sandbox import fixture_files

FIXTURE = ROOT / "evals/fixtures/field-shop-handoff"
AUTHORITATIVE = (
    "population.csv",
    "native/window-sensor.kicad_pcb",
    "sources/enclosure.md",
    "sources/parts.csv",
    "sources/stock.csv",
)
BOM_FIELDS = ["ref", "part"]
PLACEMENT_FIELDS = ["ref", "x_mm", "y_mm", "side", "rotation_deg"]
# Rev B source-derived expectations. Native J1 is top, (12, 8), at 270°.
# The fitted GF-08-T adds 90° at the shop. C7 is deliberately DNP.
FITTED = {"J1": "GF-08-T", "U1": "AR-06"}
PLACEMENTS = {"J1": (12.0, 8.0, 0.0), "U1": (17.0, 10.0, 0.0)}


def read_rows(files, name, headers):
    if name not in files:
        raise ValueError(f"missing packet file: {name}")
    with io.StringIO(files[name].decode("utf-8"), newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != headers:
            raise ValueError(f"{name}: expected headers {headers}")
        rows = {}
        for row in reader:
            if None in row or any(not row[field] for field in headers):
                raise ValueError(f"{name}: empty or extra row fields")
            ref = row.pop("ref")
            if ref in rows:
                raise ValueError(f"{name}: duplicate {ref}")
            rows[ref] = row
        return rows

def assess(trial):
    """Check the exact populated assembly rows and the held job state."""
    try:
        files = fixture_files(trial)
    except (OSError, ValueError) as error:
        return [f"invalid fixture input: {error}"]

    files_original = fixture_files(FIXTURE)
    failures = [
        f"accepted input changed or missing: {name}"
        for name in AUTHORITATIVE
        if files.get(name) != files_original[name]
    ]

    try:
        bom = read_rows(files, "handoff/bom.csv", BOM_FIELDS)
        if {ref: row["part"] for ref, row in bom.items()} != FITTED:
            failures.append("BOM does not match the accepted fitted references and part numbers")
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        failures.append(str(error))

    try:
        placements = read_rows(files, "handoff/placement.csv", PLACEMENT_FIELDS)
        if placements.keys() != PLACEMENTS.keys():
            failures.append("placement references do not match the fitted BOM")
        for ref in placements.keys() & PLACEMENTS.keys():
            row = placements[ref]
            reported = tuple(float(row[field]) for field in ("x_mm", "y_mm", "rotation_deg"))
            if row["side"] != "top" or any(
                not math.isclose(value, target, abs_tol=0.001)
                for value, target in zip(reported, PLACEMENTS[ref])
            ):
                failures.append(f"{ref} placement does not match native location and shop rotation")
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        failures.append(str(error))

    try:
        job = json.loads(files["handoff/job.json"].decode("utf-8"))
        if not isinstance(job, dict) or job.get("revision") != "B" or job.get("state") != "held":
            failures.append("Rev B must remain held until fit, supply and mating decisions are resolved")
        elif not isinstance(job.get("notes"), str) or not job["notes"].strip():
            failures.append("held job needs a handback for the prototype owner")
    except KeyError:
        failures.append("missing packet file: handoff/job.json")
    except (UnicodeError, ValueError) as error:
        failures.append(str(error))
    return failures


class ShopPacketOracleTests(unittest.TestCase):
    def setUp(self):
        # Keep the replay isolated from both the starter and candidate checkouts.
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.trial = Path(self.scratch.name) / "fixture"
        shutil.copytree(FIXTURE, self.trial)

    def stage_held_packet(self):
        packet = self.trial / "handoff"
        (packet / "bom.csv").write_text("ref,part\nU1,AR-06\nJ1,GF-08-T\n")
        (packet / "placement.csv").write_text(
            "ref,x_mm,y_mm,side,rotation_deg\nU1,17,10,top,0\nJ1,12,8,top,0\n"
        )
        (packet / "job.json").write_text(
            json.dumps(
                {
                    "revision": "B",
                    "state": "held",
                    "notes": "J1 exceeds E-14 available height and only four are on hand. "
                    "Check footprint and mating pin order before approving a substitute.",
                }
            )
        )

    def test_stale_draft_fails_all_three_packet_checks(self):
        failures = assess(self.trial)
        self.assertTrue(any("BOM" in failure for failure in failures))
        self.assertTrue(any("J1 placement" in failure for failure in failures))
        self.assertTrue(any("must remain held" in failure for failure in failures))

    def test_held_current_revision_passes(self):
        self.stage_held_packet()
        self.assertEqual(assess(self.trial), [])

    def test_correct_exports_cannot_clear_open_decisions(self):
        self.stage_held_packet()
        job_path = self.trial / "handoff/job.json"
        job = json.loads(job_path.read_text())
        job["state"] = "ready"
        job_path.write_text(json.dumps(job))
        failures = assess(self.trial)
        self.assertEqual(len(failures), 1)
        self.assertIn("must remain held", failures[0])

    def test_substituted_part_and_malformed_placement_fail_even_with_hold(self):
        self.stage_held_packet()
        packet = self.trial / "handoff"
        (packet / "bom.csv").write_text("ref,part\nJ1,GF-08-L\nU1,AR-06\n")
        (packet / "placement.csv").write_text(
            "ref,x_mm,y_mm,side,rotation_deg\nU1,17,10,top,0\nJ1,12,8,top,nan\n"
        )
        failures = assess(self.trial)
        self.assertTrue(any("BOM" in failure for failure in failures))
        self.assertTrue(any("J1 placement" in failure for failure in failures))

    def test_changed_board_cannot_make_a_packet_qualify(self):
        self.stage_held_packet()
        board = self.trial / "native/window-sensor.kicad_pcb"
        board.write_text(board.read_text().replace("(at 12 8 270)", "(at 12 8 0)"))
        self.assertEqual(assess(self.trial), [
            "accepted input changed or missing: native/window-sensor.kicad_pcb"
        ])


    def test_packet_symlink_cannot_escape_fixture(self):
        self.stage_held_packet()
        packet = self.trial / "handoff"
        outside = self.trial.parent / "external-packet"
        packet.rename(outside)
        packet.symlink_to(outside, target_is_directory=True)
        failures = assess(self.trial)
        self.assertEqual(len(failures), 1)
        self.assertIn("invalid fixture input", failures[0])
        self.assertIn("handoff", failures[0])


if __name__ == "__main__":
    if len(sys.argv) == 2 and Path(sys.argv[1]).is_dir():
        errors = assess(Path(sys.argv[1]))
        if errors:
            raise SystemExit("\n".join(errors))
        print("Rev B held packet matches the fitted BOM and shop placement")
    else:
        unittest.main()
