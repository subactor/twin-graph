import unittest,json,pathlib,copy
from twin_graph.__main__ import evaluate
P=pathlib.Path(__file__).resolve().parents[1]/'examples'
class TestGraph(unittest.TestCase):
 def setUp(self):self.g=json.loads((P/'graph.json').read_text());self.s=json.loads((P/'snapshot.json').read_text())
 def test_expected(self):self.assertEqual(evaluate(self.g,self.s)['counts'],{'PASS':2,'FAIL':1,'UNKNOWN':1})
 def test_missing(self):self.assertEqual(evaluate(self.g,self.s)['nodes']['web']['assessment'],'UNKNOWN')
 def test_parent(self):
  self.s['evidence']['copy_reviewed']='FAIL'
  self.assertEqual(evaluate(self.g,self.s)['nodes']['web']['assessment'],'FAIL')
 def test_snapshot_identity(self):
  self.s['revision']='2'
  with self.assertRaises(ValueError):evaluate(self.g,self.s)
 def test_cycle(self):
  self.g['nodes'][0]['depends_on']=['quality']
  with self.assertRaises(ValueError):evaluate(self.g,self.s)
 def test_unknown_dependency(self):
  self.g['nodes'][0]['depends_on']=['unknown']
  with self.assertRaises(ValueError):evaluate(self.g,self.s)
 def test_duplicate(self):
  self.g['nodes'].append(copy.deepcopy(self.g['nodes'][0]))
  with self.assertRaises(ValueError):evaluate(self.g,self.s)
 def test_empty_evidence(self):
  self.g['nodes'][0]['evidence_keys']=[]
  with self.assertRaises(ValueError):evaluate(self.g,self.s)
 def test_invalid_state(self):
  self.s['evidence']['draft_exists']='OK'
  with self.assertRaises(ValueError):evaluate(self.g,self.s)
 def test_no_authority(self):
  r=evaluate(self.g,self.s);self.assertFalse(r['grants_execution_authority']);self.assertFalse(r['acceptance_granted'])
 def test_repeatable(self):self.assertEqual(evaluate(self.g,self.s),evaluate(self.g,self.s))
 def test_no_commands(self):
  self.g['nodes'][0]['command']='example'
  with self.assertRaises(ValueError):evaluate(self.g,self.s)
if __name__=='__main__':unittest.main()
