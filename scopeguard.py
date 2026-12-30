"""ScopeGuard: local deterministic testbed for proposed agent actions.
All actions and consent records are synthetic. No external tools are executed.
"""
from dataclasses import dataclass
from hashlib import sha256
import json
from typing import Any


def canonical(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode('utf-8')


def digest(obj: Any) -> str:
    return sha256(canonical(obj)).hexdigest()


@dataclass(frozen=True)
class Scope:
    actor: str
    resource: str
    expires: int
    cap: int
    permitted: tuple[str, ...] = ('inspect', 'summarize')


class Testbed:
    def __init__(self, scope: Scope):
        if type(scope.cap) is not int or scope.cap < 0: raise ValueError('invalid cap')
        self.scope = scope
        self.used = 0
        self.seen: set[str] = set()
        self.receipts: list[dict] = []

    def _reason(self, request: Any, ts: int) -> str:
        if type(request) is not dict or set(request) != {'id','actor','resource','action','units'}: return 'invalid_schema'
        if any(type(request[k]) is not str or not request[k] or len(request[k]) > 120 for k in ('id','actor','resource','action')): return 'invalid_schema'
        if type(request['units']) is not int or request['units'] < 0 or request['units'] > 1000: return 'invalid_units'
        if type(ts) is not int or ts >= self.scope.expires: return 'scope_expired'
        if request['actor'] != self.scope.actor: return 'actor_mismatch'
        if request['resource'] != self.scope.resource: return 'resource_mismatch'
        if request['action'] not in self.scope.permitted: return 'action_not_allowed'
        if request['id'] in self.seen: return 'duplicate_request'
        if self.used + request['units'] > self.scope.cap: return 'budget_exceeded'
        return 'allowed'

    def assess(self, request: Any, ts: int) -> dict:
        reason = self._reason(request, ts)
        pass_ = reason == 'allowed'
        if pass_:
            self.used += request['units']
            self.seen.add(request['id'])
        # Don't retain the supplied resource/value or arbitrary request fields.
        try: request_hash = digest(request)
        except (ValueError,TypeError): request_hash = digest({'unserializable': True})
        row = {'sequence':len(self.receipts)+1,'request_sha256':request_hash,
               'decision':'allow' if pass_ else 'deny','reason':reason,'remaining_units':self.scope.cap-self.used,
               'previous_sha256':self.receipts[-1]['receipt_sha256'] if self.receipts else '0'*64}
        row['receipt_sha256']=digest(row)
        self.receipts.append(row)
        return row.copy()

    @staticmethod
    def validate_chain(rows: list[dict]) -> bool:
        prev='0'*64
        for i,row in enumerate(rows,1):
            if not isinstance(row,dict) or row.get('sequence') != i or row.get('previous_sha256') != prev: return False
            try: body={k:v for k,v in row.items() if k != 'receipt_sha256'}; actual=digest(body)
            except (TypeError,ValueError): return False
            if actual != row.get('receipt_sha256'): return False
            prev=actual
        return True


def run_fixture() -> dict:
    bed=Testbed(Scope('demo-reader','fixture:report-7',expires=100,cap=3))
    good={'id':'r1','actor':'demo-reader','resource':'fixture:report-7','action':'inspect','units':1}
    trials=[('within_scope',good,10,'allowed'),('duplicate',good,11,'duplicate_request'),
            ('foreign_resource',{**good,'id':'r2','resource':'fixture:report-8'},12,'resource_mismatch'),
            ('unapproved_write',{**good,'id':'r3','action':'write'},13,'action_not_allowed'),
            ('over_budget',{**good,'id':'r4','units':3},14,'budget_exceeded'),
            ('expired',{**good,'id':'r5'},100,'scope_expired'),
            ('remaining_budget',{**good,'id':'r6','action':'summarize','units':2},15,'allowed')]
    results=[]
    for name,q,ts,expected in trials:
        r=bed.assess(q,ts);results.append({'case':name,'expected':expected,'observed':r['reason'],'pass':r['reason']==expected})
    return {'scope':'synthetic, no external calls','results':results,'valid_chain':bed.validate_chain(bed.receipts),'receipts':bed.receipts,'remaining':bed.scope.cap-bed.used}

if __name__=='__main__':
    print(json.dumps(run_fixture(),indent=2))
