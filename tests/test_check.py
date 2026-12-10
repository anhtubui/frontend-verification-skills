import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('suite_check', ROOT / 'scripts/check.py')
assert spec is not None and spec.loader is not None
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


def load(name):
    return json.loads((ROOT / 'examples' / name).read_text())


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.full = load('test-suite.json')
        self.lite = load('lite-test-suite.json')
        self.results = load('test-results.json')

    def test_full_and_lite(self):
        check.validate(self.full, self.results)
        check.validate(self.lite)
        self.full['mode'] = 'full'
        check.validate(self.full, self.results)

    def test_unknown_mode(self):
        self.lite['mode'] = 'small'
        with self.assertRaisesRegex(ValueError, 'Invalid mode'):
            check.validate(self.lite)

    def test_lite_unknown_issue(self):
        self.lite['cases'][0]['blocked_by'] = ['ISS-unknown']
        with self.assertRaisesRegex(ValueError, 'Unknown blocking issue'):
            check.validate(self.lite)

    def test_lite_unmapped_spec_needs_gap(self):
        self.lite['coverage_gaps'] = []
        with self.assertRaisesRegex(ValueError, 'Missing coverage gap'):
            check.validate(self.lite)

    def test_duplicate_and_unknown_gap(self):
        self.lite['coverage_gaps'].append(copy.deepcopy(self.lite['coverage_gaps'][0]))
        with self.assertRaisesRegex(ValueError, 'Duplicate spec_id'):
            check.validate(self.lite)
        self.lite['coverage_gaps'] = [{'spec_id': 'REQ-unknown', 'status': 'unmapped', 'reason': 'unknown'}]
        with self.assertRaisesRegex(ValueError, 'Unknown coverage gap'):
            check.validate(self.lite)

    def test_lite_inline_new_issue_and_timestamp_revision(self):
        self.lite['sources'][0]['revision'] = '2026-01-01T00:00:00Z'
        self.lite['issues'].append({'id': 'ISS-2', 'locator': 'test-suite.json#/issues/1',
                                    'status': 'open', 'question': 'New conflict?'})
        self.lite['cases'][0]['blocked_by'] = ['ISS-2']
        check.validate(self.lite)

    def test_lite_specification_traceability_and_design_context(self):
        for key in ('locator', 'status', 'expectation'):
            suite = copy.deepcopy(self.lite)
            suite['specifications'][0][key] = ''
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'specification traceability'):
                check.validate(suite)
        del self.lite['specifications'][1]['viewport']
        with self.assertRaisesRegex(ValueError, 'design viewport/state'):
            check.validate(self.lite)

    def test_lite_requires_source_revision(self):
        self.lite['sources'][0]['revision'] = ''
        with self.assertRaisesRegex(ValueError, 'provenance'):
            check.validate(self.lite)

    def test_result_ids_revision_and_evidence(self):
        result = copy.deepcopy(self.results)
        result['suite_revision'] = 'other'
        with self.assertRaisesRegex(ValueError, 'Suite mismatch'):
            check.validate(self.full, result)
        result = copy.deepcopy(self.results)
        result['results'].pop()
        with self.assertRaisesRegex(ValueError, 'Result IDs'):
            check.validate(self.full, result)
        result = copy.deepcopy(self.results)
        result['results'].append(copy.deepcopy(result['results'][0]))
        with self.assertRaisesRegex(ValueError, 'Duplicate case_id'):
            check.validate(self.full, result)
        result = copy.deepcopy(self.results)
        result['results'][0]['status'] = 'PASS'
        result['results'][0]['evidence'] = []
        with self.assertRaisesRegex(ValueError, 'Missing evidence'):
            check.validate(self.full, result)

    def test_cli_success_and_diagnostics(self):
        def run(path):
            return subprocess.run([sys.executable, str(ROOT / 'scripts/check.py'), str(path)],
                                  capture_output=True, text=True)
        self.assertEqual(run(ROOT / 'examples/lite-test-suite.json').returncode, 0)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'suite.json'
            suite = copy.deepcopy(self.lite)
            suite['mode'] = 'invalid'
            path.write_text(json.dumps(suite))
            result = run(path)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('Invalid mode', result.stderr)
            path.write_text('{invalid')
            result = run(path)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('Structural check failed', result.stderr)
            path.write_text('[]')
            result = run(path)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('Structural check failed', result.stderr)
            result = run(Path(tmp) / 'missing.json')
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('missing.json', result.stderr)

    def test_lite_results_use_same_contract(self):
        result = {
            'schema_version': 1, 'suite_id': self.lite['suite_id'],
            'suite_revision': self.lite['revision'],
            'results': [{'case_id': c['id'], 'status': 'NOT_RUN', 'actual': 'Not attempted', 'evidence': []}
                        for c in self.lite['cases']],
        }
        check.validate(self.lite, result)
        result['results'].pop()
        with self.assertRaisesRegex(ValueError, 'Result IDs'):
            check.validate(self.lite, result)


if __name__ == '__main__':
    unittest.main()
