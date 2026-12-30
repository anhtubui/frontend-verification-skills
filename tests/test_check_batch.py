from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/collect-source-context/scripts/check_batch.py'

FILES = {
    'INDEX.md': '# Index\n\n| SRC | Type | Time |\n| --- | --- | --- |\n| SRC-01 | ClickUp | 12:55 |\n',
    'REPORT-BY-TASK.md': '# Report\n\n## `t1` Title\n\n- Code today: `Form/helpers.ts:2`\n',
    'source-discrepancies.md': '| ISS | Question |\n| --- | --- |\n'
                               '| ISS-01 | Which one? Rule: `README.md:1` |\n'
                               '| ISS-02 | How far? Rule: none found (searched README.md, tests) |\n',
    'user-story/excerpts.md': 'Verbatim story\n',
    'raw/access-log.tsv': 'SRC-01\t2026-01-02 12:55:06 +0700\tClickUp tasks\n',
}


class BatchCheckTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.batch, self.repo = Path(tmp.name, 'batch'), Path(tmp.name, 'repo')
        for name, text in FILES.items():
            self.write(self.batch / name, text)
        self.write(self.repo / 'README.md', 'A rule\n')
        self.write(self.repo / 'src/Form/helpers.ts', 'one\ntwo\n')
        subprocess.run(['git', 'init', '-q', str(self.repo)], check=True)
        subprocess.run(['git', '-C', str(self.repo), 'add', '.'], check=True)

    def write(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def run_check(self):
        return subprocess.run([sys.executable, str(SCRIPT), str(self.batch), '--repo', str(self.repo)],
                              capture_output=True, text=True)

    def assert_fails(self, name, text, message):
        self.write(self.batch / name, text)
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(message, result.stdout)

    def test_complete_batch_passes(self):
        result = self.run_check()
        self.assertEqual((result.returncode, result.stdout), (0, '0 failed, 0 warnings\n'), result.stderr)

    def test_missing_required_file(self):
        (self.batch / 'user-story/excerpts.md').unlink()
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn('user-story/excerpts.md is missing', result.stdout)

    def test_empty_file(self):
        self.assert_fails('figma/node.err', '', 'figma/node.err is empty')

    def test_time_differs_from_log(self):
        self.assert_fails('INDEX.md', FILES['INDEX.md'].replace('12:55', '12:57'), 'SRC-01 does not show its logged time')

    def test_source_without_log_line(self):
        self.assert_fails('INDEX.md', FILES['INDEX.md'] + '| SRC-02 | Figma | 13:05 |\n', 'SRC-02 has no line')

    def test_issue_without_rule(self):
        self.assert_fails('source-discrepancies.md', '| ISS-01 | Which one? |\n| ISS-02 | Rule: `README.md:1` |\n',
                          "ISS-01 has no 'Rule:' entry")

    def test_rule_without_location_or_search(self):
        self.assert_fails('source-discrepancies.md', '## ISS-01\n\nRule: none\n', "ISS-01 'Rule:' needs path:line")

    def test_report_preamble(self):
        self.assert_fails('REPORT-BY-TASK.md', '# Report\n\nStatus: to do\n\n## `t1`\n', 'text before the first task')

    def test_line_past_end_of_file(self):
        self.assert_fails('REPORT-BY-TASK.md', '## `t1`\n\n`Form/helpers.ts:1-9`\n', 'helpers.ts:9 is past the end')


if __name__ == '__main__':
    unittest.main()
