import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'evals/proposal_history.py'
spec = importlib.util.spec_from_file_location('proposal_history', SCRIPT)
history = importlib.util.module_from_spec(spec)
spec.loader.exec_module(history)


def trial(run_id='one', digest='a'):
    return {
        'schema_version': 1, 'recorded_at': '2026-12-01T00:00:00Z', 'run_id': run_id, 'case_id': 'proposal-initial',
        'trial': 1, 'arm': 'candidate', 'revision': 'a' * 40,
        'comparability': {name: 'b' * 64 for name in history.HASHES},
        'binding': {'runtime_tree_sha256': 'c' * 64},
        'status': 'pass', 'record_sha256': digest * 64,
        'observations': {'external_lookup': True, 'named_helpful_resource': False, 'source_grounded_decision': True},
        'measurements': {'wall': {'value': 4.2, 'unit': 'seconds'}},
    }


class ProposalHistoryTests(unittest.TestCase):
    def test_checked_in_ledger_is_valid(self):
        self.assertTrue(history.read_ledger(history.DEFAULT))


    def test_grouping_and_scored_denominators(self):
        first = trial()
        second = trial('two', 'c')
        second['status'] = 'error'
        second['observations'] = {'proposed_integration': True}
        third = trial('three', 'd')
        third['status'] = 'partial'
        group = history.summarize([first, second, third])[0]
        self.assertEqual(group['attempts'], 3)
        self.assertEqual(group['scored'], 2)
        self.assertEqual(group['pass_rate_scored'], .5)
        self.assertEqual(group['observations']['external_lookup']['observed'], 2)
        self.assertEqual(group['observations']['proposed_integration']['observed'], 1)
        self.assertEqual(group['observations']['source_grounded_decision']['yes'], 2)
        self.assertEqual(group['observations']['source_grounded_decision']['observed'], 2)
        self.assertEqual(group['measurements'][0]['unit'], 'seconds')

    def test_different_cues_and_unknown_bindings_do_not_pool(self):
        one, two, three = trial(), trial('two', 'c'), trial('three', 'd')
        two['comparability']['cues_sha256'] = 'f' * 64
        three['comparability']['cues_sha256'] = None
        self.assertEqual(len(history.summarize([one, two, three])), 3)

    def test_duplicate_source_and_malformed_inputs_fail(self):
        with tempfile.TemporaryDirectory() as directory:
            ledger = Path(directory) / 'trials.jsonl'
            row = trial()
            ledger.write_text(json.dumps(row) + '\n' + json.dumps({**row, 'run_id': 'two'}) + '\n')
            with self.assertRaisesRegex(ValueError, 'duplicate'):
                history.read_ledger(ledger)
            row['comparability']['setup_sha256'] = 'bad'
            ledger.write_text(json.dumps(row) + '\n')
            with self.assertRaisesRegex(ValueError, 'hash'):
                history.read_ledger(ledger)

    def test_runtime_identity_is_not_pooled(self):
        one, two, three = trial(), trial('two', 'c'), trial('three', 'd')
        two['binding']['runtime_tree_sha256'] = 'e' * 64
        three['binding']['runtime_tree_sha256'] = None
        self.assertEqual(len(history.summarize([one, two, three])), 3)

    def test_control_absence_must_be_explicit(self):
        one, two = trial(), trial('two', 'c')
        one['arm'] = two['arm'] = 'control'
        one['binding']['runtime_tree_sha256'] = None
        two['binding'] = {}
        groups = history.summarize([one, two])
        self.assertEqual(len(groups), 2)
        self.assertEqual(sum('unbound_run_id' in group['comparability'] for group in groups), 1)

    def test_private_and_unrecognized_fields_are_rejected(self):
        row = trial()
        for change in ({'raw_prompt': 'secret'}, {'binding': {'host': '/private/path'}},
                       {'artifacts': {'response': 'raw text'}}):
            with self.subTest(change=change):
                candidate = {**row, **change}
                with self.assertRaises(ValueError):
                    history.parse_ledger(json.dumps(candidate), 'test')

    def test_missing_revision_is_rejected(self):
        row = trial()
        del row['revision']
        with self.assertRaisesRegex(ValueError, 'missing required'):
            history.parse_ledger(json.dumps(row), 'test')

    def test_hash_bindings_is_deterministic_and_sensitive(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / 'prompt'
            source.write_text('first')
            manifest = root / 'bindings.json'
            manifest.write_text(json.dumps({name: {'source': str(source)} for name in history.HASHES}))
            command = [sys.executable, str(SCRIPT), 'hash-bindings', '--binding', str(manifest)]
            first = subprocess.check_output(command)
            self.assertEqual(first, subprocess.check_output(command))
            source.write_text('second')
            self.assertNotEqual(first, subprocess.check_output(command))

    def test_append_validates_before_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            ledger = Path(directory) / 'trials.jsonl'
            record = Path(directory) / 'one.json'
            record.write_text(json.dumps(trial()))
            command = [sys.executable, str(SCRIPT), 'append', str(ledger), '--record', str(record)]
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 0)
            before = ledger.read_bytes()
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertEqual(ledger.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
