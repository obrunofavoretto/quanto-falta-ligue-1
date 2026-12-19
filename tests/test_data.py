import unittest,json
from pathlib import Path
class DataTests(unittest.TestCase):
 def test_league_and_data(self):
  c=json.loads(Path('league.json').read_text());n=c['clubs'];total=2*(n-1)
  table=json.loads(Path('classificacao.json').read_text());teams=table['teams'];ids={t['id'] for t in teams}
  self.assertEqual(len(ids),n);self.assertEqual(table['league'],c['key'])
  for name in ('forma.json','mando.json','raio-x.json','relogio-gols.json'):
   d=json.loads(Path(name).read_text());self.assertEqual({t['id'] for t in d['teams']},ids)
  fixtures=json.loads(Path('raio-x.json').read_text())['fixtures']
  for t in teams:self.assertEqual(sum(t['id'] in (m['home'],m['away']) for m in fixtures),total-t['played'])

class AdministrativePointsTests(unittest.TestCase):
 def parsed(self, points=2, goals=1, other_points=0, adjustments=None):
  from parser import parse
  html=f"""<table>
  <tr><th>Home \\ Away</th><th><a href="/wiki/OM">OM</a></th><th><a href="/wiki/Other">OTH</a></th></tr>
  <tr><th><a href="/wiki/OM">Marseille</a></th><td>—</td><td>1–0</td></tr>
  <tr><th><a href="/wiki/Other">Other</a></th><td></td><td>—</td></tr>
  </table><table>
  <tr><th>Team</th><th>Pld</th><th>W</th><th>D</th><th>GF</th><th>GA</th><th>Pts</th></tr>
  <tr><td><a href="/wiki/OM">Marseille</a></td><td>1</td><td>1</td><td>0</td><td>{goals}</td><td>0</td><td>{points}<sup>[a]</sup></td></tr>
  <tr><td><a href="/wiki/Other">Other</a></td><td>1</td><td>0</td><td>0</td><td>0</td><td>1</td><td>{other_points}</td></tr>
  </table>"""
  return parse(html,'fra-ligue-1',dict(clubs=2,season='2026–27',article='test',teams='all',points_adjustments=adjustments or {}))
 def test_verified_deduction(self):
  data=self.parsed(adjustments={'Marseille':-1})
  self.assertEqual(data['standings'][0]['Pts'],2)
  self.assertEqual(data['standings'][0]['pointsAdjustment'],-1)
  self.assertEqual(next(iter(data['matches'].values()))['score'],[1,0])
 def test_no_adjustment(self):
  self.assertEqual(self.parsed(points=3)['standings'][0]['Pts'],3)
 def test_unconfigured_deduction_fails(self):
  with self.assertRaises(ValueError): self.parsed()
 def test_wrong_deduction_fails(self):
  with self.assertRaises(ValueError): self.parsed(points=1,adjustments={'Marseille':-1})
 def test_goal_mismatch_still_fails(self):
  with self.assertRaises(ValueError): self.parsed(goals=2,adjustments={'Marseille':-1})
 def test_other_club_mismatch_still_fails(self):
  with self.assertRaises(ValueError): self.parsed(other_points=1,adjustments={'Marseille':-1})
 def test_unknown_club_fails(self):
  with self.assertRaises(ValueError): self.parsed(adjustments={'Unknown':-1})
