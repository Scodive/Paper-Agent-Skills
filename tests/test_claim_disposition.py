import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from paper_agent.cli import main
from paper_agent.storage import ValidationError, read_json, write_json
from paper_agent.workflow import apply_response, check_run, prepare


class ClaimDispositionTests(unittest.TestCase):
    assertion = 'An independent team reproduced our finding.'
    other = 'The protocol is available.'

    def review(self, lines, edits=(), start=1, end=1, resolution=None):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        paper = Path(temp.name) / 'input.md'
        paper.write_text('\n'.join(lines) + '\n')
        run = Path(temp.name) / 'review'
        receipt = prepare(paper, run)
        claim = {'start_line': start, 'end_line': end, 'claim': self.assertion,
                 'status': 'needs_evidence', 'reason': 'Replication evidence is missing.', 'evidence_ids': []}
        if resolution is not None:
            claim['resolved_by_edit'] = resolution
        response = {'schema_version': 1, 'bundle_id': receipt['bundle_id'], 'summary': 'Review complete.',
                    'reviewed_chunks': ['paper:0001'], 'suggestions': [], 'claim_reviews': [claim], 'edits': []}
        for i, (first, last, replacement) in enumerate(edits):
            response['edits'].append({'id': f'E{i}', 'kind': 'remove_unsupported', 'start_line': first,
                                      'end_line': last, 'original': '\n'.join(lines[first-1:last]),
                                      'replacement': replacement, 'rationale': 'Revise passage.', 'evidence_ids': []})
        path = run / 'response.json'
        write_json(path, response)
        result = apply_response(run, path)
        report = check_run(run)
        self.assertEqual(report, read_json(run / 'results/checks.json'))
        ledger = read_json(run / 'results/claim_evidence.json')['claims']
        self.assertEqual(ledger, report['agent_review']['claim_dispositions'])
        pending = report['agent_review']['pending_claims']
        self.assertEqual(len(pending), result['pending_claims'])
        self.assertEqual(len(pending), result['remaining_findings'])
        with contextlib.redirect_stdout(io.StringIO()):
            strict = main(['check', '--run', str(run), '--fail-on-findings'])
        self.assertEqual(strict, int(bool(pending)))
        if pending:
            self.assertIn(self.assertion, (run / 'results/checks.md').read_text())
            self.assertIn(pending[0]['reason'], (run / 'results/checks.md').read_text())
        return ledger[0]

    def test_unedited_unresolved_claim_without_suggestions_fails_strict(self):
        record = self.review([self.assertion])
        self.assertEqual(record['disposition'], 'pending')

    def test_actual_deletion_closes_legacy_claim_at_its_own_location(self):
        record = self.review([self.assertion, self.assertion], [(1, 1, '')])
        self.assertEqual((record['disposition'], record['edit_id']), ('removed', 'E0'))
        record = self.review([self.other + ' ' + self.assertion], [(1, 1, self.other)])
        self.assertEqual(record['disposition'], 'removed')

    def test_moved_quote_or_cosmetic_rewording_remains_pending(self):
        moved = [(1, 1, ''), (2, 2, self.other + ' ' + self.assertion)]
        self.assertEqual(self.review([self.assertion, self.other], moved)['disposition'], 'pending')
        edited = [(1, 1, self.assertion.upper().rstrip('.') + '!')]
        self.assertEqual(self.review([self.assertion], edited, resolution='E0')['disposition'], 'pending')

    def test_adjacent_edits_and_ambiguous_rewrites_cannot_silently_close(self):
        record = self.review([self.other, self.assertion], [(1, 1, '')], end=2)
        self.assertEqual(record['disposition'], 'pending')
        rewrite = [(1, 1, 'A separate team replicated the result.')]
        self.assertEqual(self.review([self.assertion], rewrite)['disposition'], 'pending')

    def test_linked_substantive_correction_tracks_editorial_judgment(self):
        record = self.review([self.assertion], [(1, 1, 'Independent replication remains unverified.')],
                             resolution='E0')
        self.assertEqual((record['disposition'], record['edit_id']), ('addressed_by_agent', 'E0'))

    def test_invalid_resolution_links_are_rejected(self):
        for resolution in ('E0', 'unknown'):
            with self.subTest(resolution=resolution), self.assertRaisesRegex(ValidationError, 'resolved_by_edit'):
                self.review([self.other, self.assertion], [(1, 1, '')], end=2, resolution=resolution)
