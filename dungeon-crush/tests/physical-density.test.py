"""Actual source-density regression: replacing a neutral must not resize gait pixels."""
from pathlib import Path
import copy, importlib.util, io, contextlib, unittest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('density',ROOT/'tools/normalize-anatomy-density.py')
density=importlib.util.module_from_spec(spec);spec.loader.exec_module(density)
ORIGINAL_READ=density.read;ORIGINAL_STATE=density.state
class PhysicalDensity(unittest.TestCase):
 def setUp(self):
  self.s=ORIGINAL_STATE();self.v=ORIGINAL_READ(ROOT/'art-source/anatomy2206-review.json');self.m=ORIGINAL_READ(ROOT/'generated-art-sources.json');self.baseline=ORIGINAL_READ(density.SNAPSHOT)
  def read(path):
   if path.name=='anatomy2206-review.json':return self.v
   if path.name=='generated-art-sources.json':return self.m
   if path==density.SNAPSHOT:return self.baseline
   return ORIGINAL_READ(path)
  density.read=read;density.state=lambda:self.s
 def tearDown(self):density.read=ORIGINAL_READ;density.state=ORIGINAL_STATE
 def run_plan(self,check=False):
  with contextlib.redirect_stdout(io.StringIO()):density.normalize(False,check)
 def refs(self):
  d=self.s[4];p=self.s[-1];return {(id,name):[r[-1]for r in bank['frames']]for id,look in self.v['looks'].items()for name,bank in density.banks(d,p,id,look).items()if name!='id'}
 def new_raw(self,bank):
  look=self.v['looks']['kael'];points=look['banks'][bank];old=points[0]['rawSha256'];new='new-native-source-for-density-regression';self.v['models'][new]=copy.deepcopy(self.v['models'][old]);entry=next(q for q in self.m['assets']if q.get('id')=='kael-'+density.kind(bank));entry['rawGeneratorSources'].append(dict(sha256=new,uniformResolutionScale=1))
  for q in points:q['rawSha256']=new
  return points,new
 def test_existing_native_sources_have_zero_reference_changes(self):self.run_plan(check=True)
 def test_new_neutral_does_not_resize_other_actual_motion_sources(self):
  before=self.refs();points,new=self.new_raw('reaction')
  for q in points:
   q['sole']*=1.37
   if q.get('eye'):q['eye']=[v*1.37 for v in q['eye']]
  self.run_plan();after=self.refs();self.assertNotEqual(before[('kael','reaction')],after[('kael','reaction')])
  for key in before:
   if key!=('kael','reaction'):self.assertEqual(before[key],after[key],key)
  for cls,role in enumerate(self.s[4]['heroes']):
   for name in ['walk','run']:self.assertEqual(role[name]['stride'],self.baseline['strides'][cls][name])
 def test_new_crouched_gait_requires_reviewed_standing_reference(self):
  self.new_raw('run')
  with self.assertRaisesRegex(ValueError,'reviewed native-density evidence'):self.run_plan()
 def test_check_rejects_actual_changed_world_scale(self):
  self.s[4]['heroes'][0]['walk']['frames'][0][-1]*=1.11
  with self.assertRaisesRegex(ValueError,'Physical-density mismatch'):self.run_plan(check=True)
if __name__=='__main__':unittest.main()
