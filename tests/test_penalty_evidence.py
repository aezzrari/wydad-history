import csv
import json
import unittest
from pathlib import Path

import app

ROOT = Path(__file__).resolve().parents[1]
KEY_FIELDS = ['saison', 'dateMatch', 'Journee', 'adversaire', 'Joueur']


class PenaltyEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (ROOT / 'data/Wac_Formation.csv').open(encoding='utf-8', newline='') as source:
            cls.rows = list(csv.DictReader(source, delimiter=';'))
        cls.evidence = json.loads((ROOT / 'data/penalty_evidence.json').read_text(encoding='utf-8'))

    def test_evidence_matches_stats_without_changing_goal_semantics(self):
        seen = set()
        for event in self.evidence['events']:
            key = tuple(event[field] for field in KEY_FIELDS)
            self.assertNotIn(key, seen)
            seen.add(key)
            matches = [row for row in self.rows if tuple(row[field] for field in KEY_FIELDS) == key]
            self.assertEqual(len(matches), 1, key)
            row = matches[0]
            for field in ['Penalty_Marque', 'Penalty_Rate']:
                self.assertEqual(int(row[field]), event[field], key)
                self.assertGreaterEqual(event[field], 0)
            self.assertLessEqual(event['Penalty_Marque'], float(row['Buts'] or 0), key)
            self.assertTrue(event['source'].startswith('https://'))

    def test_every_formation_has_an_explicit_partial_audit_status(self):
        audit = json.loads((ROOT / 'data/penalty_audit.json').read_text(encoding='utf-8'))
        expected = {tuple(row[field] for field in KEY_FIELDS[:4]) for row in self.rows}
        actual = {tuple(row[field] for field in KEY_FIELDS[:4]) for row in audit}
        self.assertEqual(expected, actual)
        self.assertEqual(len(actual), len(audit))
        self.assertTrue(all(row['exhaustif'] is False for row in audit))
        self.assertEqual(self.evidence['status'], 'partial')

    def test_jabrane_husa_2020_has_both_a_miss_and_a_goal(self):
        row = next(row for row in self.rows if row['dateMatch'] == '2020-10-04' and row['Joueur'] == 'Y. Jabrane')
        self.assertEqual(row['Buts'], '1')
        self.assertEqual(row['Penalty_Marque'], '1')
        self.assertEqual(row['Penalty_Rate'], '1')
        self.assertEqual(row['TAB_Marque'], '0')
        self.assertEqual(row['TAB_Rate'], '0')

    def test_public_sources_and_stats_disclose_incomplete_coverage(self):
        with app.app.test_request_context('/penalties'):
            page = app.penalty_sources()
        self.assertIn('Vérification historique partielle', page)
        self.assertIn('A. Ajeddou', page)
        self.assertIn('H. Ziyech', page)
        self.assertIn('https://', page)
        with app.app.test_request_context('/players'):
            page = app.players()
        self.assertIn('penalty-coverage-note', page)
        self.assertIn('href="/penalties"', page)


if __name__ == '__main__':
    unittest.main()
