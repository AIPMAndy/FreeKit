import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from audit_catalog import compare, eligible
class CatalogTest(unittest.TestCase):
 def test_rules(self):
  base=dict(owner={'login':'AIPMAndy'},private=False,visibility='public',fork=False,archived=False,name='New')
  self.assertTrue(eligible(base))
  for override in ({'private':True},{'visibility':'private'},{'fork':True},{'archived':True},{'name':'FreeKit'},{'owner':{'login':'other'}},{'name':'AIPMAndy.github.io'}):self.assertFalse(eligible(base|override))
  self.assertEqual(compare([base],[{'name':'Gone'}])['new_candidates'],['New'])
  self.assertEqual(compare([base],[{'name':'Gone'}])['no_longer_eligible_or_missing'],['Gone'])
if __name__=='__main__':unittest.main()
