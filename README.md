# ChainScope

## Inspect historical balances

Open Offline-Studio.html and move the block slider from block 78 to 79b. The last transfer moves 8,000 units from W01 to W03. The wallet cards, table and CSV use balances at the cutoff. Search and minimum amount control which transfers appear, while every transfer still counts toward balances. The synthetic ledger starts with 20 wallets holding 100,000 units each.

## Is the earliest route also the shortest?

Open **Offline-Studio.html** locally. With W01 and W03 selected, switch the arrival selector from the one-hop route in block 21 to the three-hop route in block 20. Use **Route only** to export just the selected transfers. Move the cutoff back to block 20 to see why the shorter route is unavailable then.

| Minimum units per transfer | Reachable directed pairs out of 380 | Pairs where waiting saves hops |
|---|---:|---:|
| 1 | 380 | 242 |
| 2,000 | 380 | 198 |
| 3,500 | 115 | 12 |

[Reproduce the results](routes.py) with `python routes.py` without arguments. [Saved counts](routes.json) cover the 396 transfers remaining in the synthetic ledger after branch replacement.

The scan processes block order, then transaction order within each block. At each event it stores one shortest prefix per wallet. An older prefix of equal or lower length can take every future transfer available to a later prefix, so the latter can be discarded. Each strict improvement at the destination yields a new arrival option. Equal arrival and hop counts retain a single witness. A chronological path represents possible connectivity only. It cannot establish ownership or track specific funds.

[Tests](test_routes.py) compare the arrival and hop counts against exhaustive subsequence enumeration on 100 seeded short traces, 12 ordered pairs and two thresholds (2,400 comparisons). The sample is synthetic and no live ledger is contacted.

**New offline studio** · [Open Offline-Studio.html](Offline-Studio.html) in a browser. Trace time-ordered transfers across 80 blocks. This self-contained snapshot uses saved report data. Browser changes are temporary. The original report and command-line tools remain available.

**New experiment** · [Can a route exist on a graph but be impossible in time?](STUDY.md) · [Recorded results](study.json)

**Python**

Inspect transfers, block volume and large movements on a synthetic ledger after a chain reorganization.

## Architecture

```mermaid
flowchart TD
    A["Block data"] --> B["Validation and balance deltas"] --> C["Canonical chain"] --> D["Volume and wallet analysis"]
```

## Run and test

Use Python 3.11 or 3.12 from this folder. Open report.html for the included example. To regenerate it, run the following commands in a virtual environment.

```sh
python dashboard.py
python -m unittest -v
```

The chart follows the original series. The search box filters table rows and CSV exports only. Running the demo overwrites report.html.

Try `python dashboard.py sample.json`. Each transfer contains unique ID, sender, recipient and positive integer amount. Parent must be the current tip. The first parent is origin.

Ledger.replace undoes transfers in reverse and restores the previous state if a replacement fails. Ledger.path uses breadth-first search for shortest directed reachability. Paths aggregate all blocks and do not prove a particular flow of funds. The large transfer flag is a simple threshold. Input blocks must be trusted and kept immutable. No RPC provider, consensus verification or token pricing.
