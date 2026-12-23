import random
import unittest
from routes import frontier


def exhaustive(rows, a, b, minimum):
    # Independent oracle for short traces: enumerate all directed subsequences.
    paths = [(a, [])]
    found = []
    for row in rows:
        if row[4] < minimum:
            continue
        for node, path in paths.copy():
            if row[2] == node:
                extended = path+[row]
                paths.append((row[3],extended))
                if row[3] == b:
                    found.append((row[1],len(extended)))
    return sorted({p for p in found if not any(q!=p and q[0]<=p[0] and q[1]<=p[1] for q in found)})


class RouteTests(unittest.TestCase):
    def test_order_in_one_block(self):
        rows = [('x',0,'B','C',8), ('x',1,'A','B',9),('x',2,'B','C',6),('x',3,'A','C',4)]
        self.assertFalse(frontier(rows[:2],'A','C'))
        self.assertEqual([len(p) for p in frontier(rows,'A','C')],[2,1])
        self.assertEqual(len(frontier(rows,'A','C',5)),1)
        self.assertFalse(frontier(rows,'A','C',7))

    def test_generated_traces(self):
        rng = random.Random(238)
        for seed in range(100):
            rows = [(i//3,i,*rng.sample('ABCD',2),rng.randint(1,10)) for i in range(12)]
            for minimum in (1,5):
                for a in 'ABCD':
                    for b in 'ABCD':
                        if a == b:
                            continue
                        paths = frontier(rows,a,b,minimum)
                        self.assertEqual([(p[-1][1],len(p)) for p in paths],
                                         exhaustive(rows,a,b,minimum))
