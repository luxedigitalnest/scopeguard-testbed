import copy, unittest
from scopeguard import Scope,Testbed,run_fixture

class ScopeGuardTests(unittest.TestCase):
    def setUp(self):self.b=Testbed(Scope('a','fixture:1',100,3));self.r={'id':'1','actor':'a','resource':'fixture:1','action':'inspect','units':1}
    def reason(self,ts=1,**kw):return self.b.assess({**self.r,**kw},ts)['reason']
    def test_allowed(self):self.assertEqual(self.reason(),'allowed')
    def test_duplicate(self):self.reason();self.assertEqual(self.reason(),'duplicate_request')
    def test_wrong_actor(self):self.assertEqual(self.reason(actor='b'),'actor_mismatch')
    def test_wrong_resource(self):self.assertEqual(self.reason(resource='fixture:2'),'resource_mismatch')
    def test_write_denied(self):self.assertEqual(self.reason(action='write'),'action_not_allowed')
    def test_unknown_action(self):self.assertEqual(self.reason(action='send'),'action_not_allowed')
    def test_expired_boundary(self):self.assertEqual(self.reason(ts=100),'scope_expired')
    def test_budget_limit(self):self.reason(units=3);self.assertEqual(self.reason(id='2'),'budget_exceeded')
    def test_negative_units(self):self.assertEqual(self.reason(units=-1),'invalid_units')
    def test_boolean_units(self):self.assertEqual(self.reason(units=True),'invalid_units')
    def test_float_units(self):self.assertEqual(self.reason(units=1.5),'invalid_units')
    def test_extra_field(self):self.assertEqual(self.reason(extra='irrelevant'),'invalid_schema')
    def test_non_mapping(self):self.assertEqual(self.b.assess([],1)['reason'],'invalid_schema')
    def test_denial_no_consumption(self):self.reason(action='write');self.assertEqual(self.b.used,0)
    def test_receipt_private(self):row=self.b.assess(self.r,1);self.assertNotIn('actor',row);self.assertNotIn('resource',row)
    def test_chain_validation(self):self.reason();self.reason(id='2');self.assertTrue(self.b.validate_chain(self.b.receipts))
    def test_tampered_receipt(self):self.reason();r=copy.deepcopy(self.b.receipts);r[0]['decision']='deny';self.assertFalse(self.b.validate_chain(r))
    def test_chain_order(self):self.reason();self.reason(id='2');self.assertFalse(self.b.validate_chain(self.b.receipts[::-1]))
    def test_fixture(self):r=run_fixture();self.assertTrue(all(x['pass'] for x in r['results']));self.assertTrue(r['valid_chain']);self.assertEqual(r['remaining'],0)
if __name__=='__main__':unittest.main()
