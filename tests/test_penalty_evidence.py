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
        self.assertTrue(all(row['reviewed'] and row['checked_on'] for row in audit))
        self.assertTrue(all(row['sources'] for row in audit))
        self.assertTrue(all(url.startswith('https://') for row in audit for url in row['sources']))
        for row in audit:
            self.assertEqual(row['statut'] == 'sources_incompletes', bool(row['issues']))
            self.assertFalse(row['absence_penalty_rate_certifiee'])
        self.assertEqual(self.evidence['status'], 'partial')

    def test_rebound_goal_is_not_a_scored_penalty(self):
        match = {r['Joueur']: r for r in self.rows if r['dateMatch'] == '2018-11-22'}
        self.assertEqual(match['W. Jibor']['Penalty_Rate'], '1')
        self.assertEqual(match['W. Jibor']['Penalty_Marque'], '0')
        self.assertEqual(float(match['B. Aouk']['Buts']), 1)
        self.assertEqual(match['B. Aouk']['Penalty_Marque'], '0')

    def test_report_omissions_do_not_erase_corroborated_penalties(self):
        expected = [('2016-03-12', 'R. El Hajhouj', 2, 0),
                    ('2014-04-27', 'M. Berrabah', 0, 1),
                    ('2019-02-02', 'M. Ounajem', 0, 1),
                    ('2016-03-06', 'R. El Hajhouj', 1, 0)]
        for day, player, scored, missed in expected:
            row = next(r for r in self.rows if r['dateMatch'] == day and r['Joueur'] == player)
            self.assertEqual((int(row['Penalty_Marque']), int(row['Penalty_Rate'])), (scored, missed))

    def test_zamalek_goals_are_restored_without_counting_penalty_twice(self):
        match = {r['Joueur']: r for r in self.rows if r['dateMatch'] == '2016-09-24'}
        self.assertEqual(sum(float(r['Buts'] or 0) for r in match.values()), 5)
        self.assertEqual(float(match['F. Ondama']['Buts']), 2)
        self.assertEqual(match['F. Ondama']['Penalty_Marque'], '1')
        self.assertEqual(float(match['W. Jibor']['Buts']), 2)
        self.assertEqual(float(match['I. Haddad']['Buts']), 1)

    def test_jabrane_husa_2020_has_both_a_miss_and_a_goal(self):
        row = next(row for row in self.rows if row['dateMatch'] == '2020-10-04' and row['Joueur'] == 'Y. Jabrane')
        self.assertEqual(row['Buts'], '1')
        self.assertEqual(row['Penalty_Marque'], '1')
        self.assertEqual(row['Penalty_Rate'], '1')
        self.assertEqual(row['TAB_Marque'], '0')
        self.assertEqual(row['TAB_Rate'], '0')

    def test_audit_is_private_and_absent_from_public_pages(self):
        with app.app.test_client() as client:
            self.assertEqual(client.get('/penalties').status_code, 404)
            response = client.get('/admin/penalties')
            self.assertEqual(response.status_code, 302)
            self.assertTrue(response.location.endswith('/login'))
            for url in ['/players', '/formation/2019-20_2020-10-04_28_HUSA']:
                response = client.get(url)
                self.assertEqual(response.status_code, 200)
                page = response.get_data(as_text=True)
                for internal_text in ['points à compléter', 'historique partiel', 'href="/penalties', 'href="/admin/penalties']:
                    self.assertNotIn(internal_text, page)
            with client.session_transaction() as session:
                session['logged_in'] = True
            response = client.get('/admin/penalties')
            self.assertEqual(response.status_code, 200)
            self.assertIn('Vérification historique partielle', response.get_data(as_text=True))


if __name__ == '__main__':
    unittest.main()
