# SPDX-License-Identifier: Apache-2.0
from datetime import date
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'kit' / 'evaluate'))
import assess_checklist
from review_dates import check_dates

LICENSE = 'OC-5230-34'
SECURITY = 'OC-18974-35'
AS_OF = date(2026, 12, 2)


def completed(standard, when):
    return {'standard': standard, 'status': 'completed', 'reviewedAt': when}


class ReviewDates(unittest.TestCase):
    def test_both_accept_one_completed_review_with_inclusive_cutoff(self):
        for item, standard in [(LICENSE, '5230'), (SECURITY, '18974')]:
            for when, expected in [('2026-12-02', 'PASS'), ('2025-06-02', 'PASS'), ('2025-06-01', 'FAIL')]:
                with self.subTest(item=item, when=when):
                    result = check_dates(item, [completed(standard, when)], AS_OF)
                    self.assertEqual(result['status'], expected)
                    self.assertEqual(list(result['checks']), ['latestWithin18Months'])

    def test_latest_review_decides_and_gaps_are_not_checked(self):
        history = [completed('5230', '2020-01-01'), completed('5230', '2026-10-01')]
        self.assertEqual(check_dates(LICENSE, history, AS_OF)['status'], 'PASS')
        self.assertEqual(check_dates(LICENSE, history, AS_OF)['completedDates'], ['2020-01-01', '2026-10-01'])

    def test_cutoff_clamps_end_of_month(self):
        review = [completed('5230', '2025-08-31')]
        self.assertEqual(check_dates(LICENSE, review, date(2027, 2, 28))['status'], 'PASS')
        self.assertEqual(check_dates(LICENSE, review, date(2027, 3, 1))['status'], 'FAIL')

    def test_no_completed_date_from_missing_future_planned_or_other_standard(self):
        for item, standard, other in [(LICENSE, '5230', '18974'), (SECURITY, '18974', '5230')]:
            fixtures = [
                completed(standard, None), completed(standard, '2026-12-03'),
                completed(standard, '20261201'), completed(standard, '2026-02-30'),
                {'standard': standard, 'nextReviewAt': '2027-12-02'},
                {'standard': standard, 'status': 'scheduled', 'reviewedAt': '2026-12-01'},
                completed(other, '2026-12-01'),
            ]
            for record in fixtures:
                with self.subTest(item=item, record=record):
                    result = check_dates(item, [record], AS_OF)
                    self.assertEqual(result['status'], 'UNKNOWN')
                    self.assertEqual(result['completedDates'], [])
                    self.assertIn(standard, result['evidenceNeeded'])

    def test_missing_or_malformed_history_has_diagnostic(self):
        for history in (None, {}, [None]):
            with self.subTest(history=history):
                result = check_dates(LICENSE, history, AS_OF)
                self.assertEqual(result['status'], 'UNKNOWN')
                self.assertTrue(any('malformed' in issue for issue in result['issues']))

    def test_machine_result_does_not_approve_pending_assessment(self):
        read = assess_checklist.read
        rows = assess_checklist.load_rows()
        reviews = read('compliance/records/assessments.json')
        technical = [{'id': name, 'exit': 0} for name in ('reuse', 'build', 'sbom', 'license', 'audit', 'binary')]
        evidence = {'reviews': [completed('18974', '2026-12-01')], 'affirmations': []}

        def read_fixture(path):
            return evidence if path == 'compliance/records/conformance.json' else read(path)

        review = next(entry for entry in reviews if entry['id'] == SECURITY)
        # Start from a pending answer whatever the recorded one is.
        review.update(answer='pending', reviewer=None, reviewedAt=None, rationale=None, evidence=[])
        with patch.object(assess_checklist, 'read', side_effect=read_fixture):
            results = assess_checklist.evaluate(rows, reviews, technical, AS_OF)
            item = next(entry for entry in results if entry['id'] == SECURITY)
            self.assertEqual(item['completedReviewDates']['status'], 'PASS')
            self.assertEqual(item['answer'], 'pending')
            self.assertEqual(item['result'], 'Needs Review')
            self.assertEqual(sum('completedReviewDates' in x for x in results), 2)

            evidence['reviews'][0]['reviewedAt'] = '2025-06-01'
            review.update(
                answer='yes', reviewer='TakashiNinjouji', reviewedAt=AS_OF.isoformat(),
                rationale='Synthetic fixture',
                evidence=[{
                    'path': 'compliance/records/conformance.json',
                    'sha256': assess_checklist.digest(Path('compliance/records/conformance.json')),
                }],
            )
            results = assess_checklist.evaluate(rows, reviews, technical, AS_OF)
            item = next(entry for entry in results if entry['id'] == SECURITY)
            self.assertEqual(item['completedReviewDates']['status'], 'FAIL')
            self.assertEqual(item['result'], 'Needs Review')
            self.assertIn('Completed conformance review date check: FAIL', item['issues'])
