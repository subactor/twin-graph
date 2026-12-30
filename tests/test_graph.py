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


class TestDockuriManifest(unittest.TestCase):
 def setUp(self):
  self.root=pathlib.Path(__file__).resolve().parents[1]
  self.manifest=json.loads((self.root/'operations'/'dockuri.json').read_text(encoding='utf-8'))
  self.g=json.loads((P/'graph.json').read_text(encoding='utf-8'))
  self.s=json.loads((P/'snapshot.json').read_text(encoding='utf-8'))
 def test_manifest_header_and_authority(self):
  self.assertEqual(self.manifest['schema'],'wellmanifest.dockuri/manifest/v1')
  self.assertEqual(self.manifest['app'],'subactor-twin-graph')
  self.assertEqual(self.manifest['authority'],'catalog_only_no_execution_grant')
  self.assertIs(self.manifest['grants_execution_authority'],False)
 def test_operation_strict_closed_schema(self):
  ops=self.manifest['operations']
  self.assertEqual(len(ops),1)
  op=ops[0]
  self.assertEqual(op['uri'],'proc://subactor-twin-graph/evaluate-graph/v1')
  self.assertEqual(op['effects'],['pure'])
  self.assertEqual(op['runtimeRef'],'twin_graph/__main__.py:evaluate')
  out=op['outputSchema']
  self.assertIs(out['additionalProperties'],False)
  self.assertIs(out['properties']['counts']['additionalProperties'],False)
  node_schema=out['properties']['nodes']['additionalProperties']
  self.assertIs(node_schema['additionalProperties'],False)
  self.assertEqual(node_schema['required'],['label','assessment','dependencies','evidence'])
  self.assertEqual(out['properties']['authority']['const'],'observation_only_no_execution_grant')
  self.assertIs(out['properties']['grants_execution_authority']['const'],False)
  self.assertIs(out['properties']['acceptance_granted']['const'],False)
 def test_live_evaluate_matches_output_schema(self):
  op=self.manifest['operations'][0]
  out=op['outputSchema']
  result=evaluate(self.g,self.s)
  self.assertEqual(set(result.keys()),set(out['required']))
  self.assertEqual(result['schema'],out['properties']['schema']['const'])
  self.assertEqual(result['authority'],out['properties']['authority']['const'])
  self.assertIs(result['grants_execution_authority'],False)
  self.assertIs(result['acceptance_granted'],False)
  self.assertEqual(sorted(result['counts'].keys()),['FAIL','PASS','UNKNOWN'])
  for v in result['counts'].values():
   self.assertIs(type(v),int)
   self.assertGreaterEqual(v,0)
  allowed={'PASS','FAIL','UNKNOWN'}
  node_req=set(out['properties']['nodes']['additionalProperties']['required'])
  for node in result['nodes'].values():
   self.assertEqual(set(node.keys()),node_req)
   self.assertIn(node['assessment'],allowed)
   for dep_v in node['dependencies'].values():
    self.assertIn(dep_v,allowed)
   for ev_v in node['evidence'].values():
    self.assertIn(ev_v,allowed)


if __name__=='__main__':unittest.main()
