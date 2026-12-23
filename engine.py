from dataclasses import dataclass
from collections import Counter, defaultdict, deque
import random, json, sys


@dataclass
class Block:
    name: str
    parent: str
    transfers: list


class Ledger:
    def __init__(self, genesis):
        self.balance = Counter(genesis)
        self.chain = [Block("origin", "", [])]
        self.ids = set()

    def append(self, block):
        if (
            block.parent != self.chain[-1].name
            or not block.name
            or any(b.name == block.name for b in self.chain)
        ):
            raise ValueError("invalid tip")
        changes = Counter()
        seen = set()
        for tx, a, b, n in block.transfers:
            if (
                type(n) != int
                or n <= 0
                or tx in self.ids
                or tx in seen
                or self.balance[a] + changes[a] < n
            ):
                raise ValueError("bad transfer")
            changes[a] -= n
            changes[b] += n
            seen.add(tx)
        self.balance.update(changes)
        self.ids.update(seen)
        self.chain.append(block)

    def replace(self, ancestor, branch):
        old = self.balance.copy(), self.chain.copy(), self.ids.copy()
        try:
            while self.chain[-1].name != ancestor:
                if len(self.chain) == 1:
                    raise ValueError("missing ancestor")
                for tx, a, b, n in reversed(self.chain.pop().transfers):
                    self.balance[a] += n
                    self.balance[b] -= n
                    self.ids.remove(tx)
            for block in branch:
                self.append(block)
        except Exception:
            self.balance, self.chain, self.ids = old
            raise

    def path(self, start, end):
        edges = defaultdict(set)
        for block in self.chain:
            for _, a, b, _ in block.transfers:
                edges[a].add(b)
        queue = deque([[start]])
        visited = {start}
        while queue:
            path = queue.popleft()
            if path[-1] == end:
                return path
            for node in sorted(edges[path[-1]] - visited):
                visited.add(node)
                queue.append(path + [node])
        return []

    def report(self, threshold):
        volume = []
        rows = []
        for block in self.chain[1:]:
            volume.append(sum(t[3] for t in block.transfers))
            for tx, a, b, n in block.transfers:
                rows.append(
                    [
                        block.name,
                        tx,
                        a,
                        b,
                        n,
                        "whale" if n >= threshold else "regular",
                        self.balance[b],
                    ]
                )
        top, n = self.balance.most_common(1)[0]
        return (
            {
                "Blocks": len(volume),
                "Transfers": len(rows),
                "Largest holder": top,
                "Share": f"{n/sum(self.balance.values()):.1%}",
                "Large transfers": sum(r[4] >= threshold for r in rows),
            },
            {"Block volume": volume},
            ["Block", "ID", "From", "To", "Units", "Flag", "To (final)"],
            rows,
        )


def demo():
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            data = json.load(f)
        l = Ledger(data["genesis"])
        for b in data["blocks"]:
            l.append(Block(**b))
        return l.report(data["threshold"])
    rng = random.Random(9)
    names = ["W%02d" % i for i in range(20)]
    l = Ledger(dict.fromkeys(names, 100000))
    for i in range(80):
        tx = []
        for j in range(5):
            a, b = rng.sample(names, 2)
            tx.append([i * 5 + j, a, b, rng.randint(1, 4000)])
        l.append(Block(str(i), l.chain[-1].name, tx))
    l.replace("78", [Block("79b", "78", [[500, "W01", "W03", 8000]])])
    return l.report(3800)
