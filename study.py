"""Compare possible routes before and after a branch change."""
import json
from engine import Block, Ledger


def trace(ledger, source, destination, minimum=1):
    if minimum<1:
        raise ValueError('Positive threshold required')
    paths = {source: []}
    for height, block in enumerate(ledger.chain):
        for position,(tx,a,b,amount) in enumerate(block.transfers):
            if amount < minimum or a not in paths:
                continue
            route = paths[a]+[dict(block=block.name,height=height,index=position,
                                  tx=tx,sender=a,recipient=b,amount=amount)]
            if b not in paths or len(route)<len(paths[b]):
                paths[b] = route
    return paths.get(destination)


def audit(ledger, ancestor, branch, source, destination):
    before = trace(ledger, source, destination)
    old = ledger.balance.copy()
    old_ids = ledger.ids.copy()
    ledger.replace(ancestor, branch)
    return dict(before=before, after=trace(ledger, source,destination),
                removed=sorted(old_ids-ledger.ids), added=sorted(ledger.ids-old_ids),
                delta={k:ledger.balance[k]-old[k] for k in sorted(old.keys()|ledger.balance.keys())
                       if ledger.balance[k]!=old[k]})


if __name__=='__main__':
    db = Ledger({'A':100,'B':10})
    db.append(Block('base','origin',[('early','B','C',5),('fund','A','B',30)]))
    assert db.path('A','C') and trace(db,'A','C') is None
    db.append(Block('old','base',[('late','B','C',15)]))
    assert trace(db,'A','C',16) is None
    result = audit(db,'base',[Block('new','base',[('alt','B','D',8)])],'A','C')
    assert result['after'] is None and sum(result['delta'].values())==0
    assert result['removed']==['late'] and len(result['before'])==2
    try:
        audit(db,'base',[Block('bad','base',[('bad','B','C',500)])],'A','C')
    except ValueError:
        assert db.chain[-1].name=='new' and db.ids=={'early','fund','alt'}
    else:
        raise AssertionError('Invalid branch accepted')
    print(json.dumps(result,indent=2))
