"""Keep nondominated journeys by arrival time and number of hops."""
from engine import demo
import json


def frontier(rows, source, destination, minimum=1):
    if source == destination:
        return []
    best = {source: []}
    results = []
    for row in rows:
        _, _, sender, receiver, units = row[:5]
        if units < minimum or sender not in best:
            continue
        previous = best.get(receiver)
        if previous is not None and len(previous) <= len(best[sender])+1:
            continue
        best[receiver] = best[sender]+[row]
        if receiver == destination:
            results.append(best[receiver])
    return results


def audit(rows):
    names = sorted({w for r in rows for w in r[2:4]})
    result = []
    for minimum in (1, 2000, 3500):
        routes = [frontier(rows,a,b,minimum) for a in names for b in names if a!=b]
        result.append(dict(minimum=minimum, pairs=len(routes),
                           reachable=sum(bool(path) for path in routes),
                           tradeoffs=sum(len(path)>1 for path in routes)))
    return result


if __name__ == "__main__":
    print(json.dumps(audit(demo()[3]),indent=2))
