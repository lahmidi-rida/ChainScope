# Can a route exist on a graph but be impossible in time?

## Implemented

Scan the synthetic ledger in block and transfer order, carrying forward the shortest valid path to each account. A minimum amount can exclude small transfers. The audit reports changes to routes, balances and transaction IDs after a branch switch.

## Run from this directory

Use Python 3.11+ with the standard library.

```sh
python study.py
```

Call `trace(ledger, "A", "C", minimum=10)` for ordered evidence. The `audit` function applies a replacement to the supplied in-memory ledger. Use a copy to retain both states.

## Recorded findings

The existing graph found A to B to C even though B paid C before A funded B. The ordered search rejected that route. A later transfer made the route possible and the replacement branch removed it. Reachability does not establish ownership or trace particular funds.

## Tested and unverified

All three earlier tests passed. The new checks cover transfer order, minimum amounts, conservation of balances and rollback after an invalid branch.

Inspect [the implementation](study.py) and [the recorded output](study.json). This study is a separate command-line entry point. The original dashboard does not run it.

## Proposed only

Add randomized differential tests against exhaustive enumeration on small ledgers and measure memory use on long histories.
