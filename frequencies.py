"""Check the seventeen ways to split thirty classes, using integer arithmetic.

Read the printed table. Derive the possible lists of counts from the paths
in the proof. For each row compute the counts both by that formula and by
enumeration of actual vectors on all thirty tetrahedra. The classification
of general real solutions is proved in the paper.
"""
from collections import Counter
from itertools import combinations, permutations, product
from math import isqrt
from pathlib import Path
import re
import sys


def require(test, what):
    if not test:
        raise ValueError(what)


def table(source):
    """Read all three columns, including repeated counts."""
    a, b = '% BEGIN FREQUENCIES', '% END FREQUENCIES'
    require(source.count(a) == source.count(b) == 1, 'missing or duplicate table')
    rows = source.split(a)[1].split(b)[0].strip().splitlines()
    require(len(rows) == 18 and rows[11].strip() == r'\midrule', 'table layout')
    rows.pop(11)
    cells = re.compile(r'\$\s*([0-9]+(?:\s*,\s*[0-9]+)*)\s*\$')
    data = []
    for row in rows:
        row = row.strip()
        require(row.endswith(r'\\'), row)
        found = [cells.fullmatch(col.strip()) for col in row[:-2].split('&')]
        require(len(found) == 3 and all(found), row)
        data.append(tuple(tuple(map(int, part[1].split(','))) for part in found))
    return data


def paths(i, j):
    """Products in order of increasing threshold for the opposite sums."""
    if (i, j) == (3, 3):
        yield (9, 12, 15)
        return
    for di, dj in ((0, 1), (1, 0), (1, 1)):
        if i + di <= 3 and j + dj <= 3:
            for tail in paths(i + di, j + dj):
                yield (i*j,) + tail


def patterns():
    def counts(seq):
        values = [2*(v-u) for u, v in zip((0,) + seq, seq)]
        return tuple(reversed(values))
    raw = {p for i, j in ((1, 1), (2, 1), (1, 2), (1, 3)) for p in paths(i, j)}
    return {counts(p) for p in raw}, {counts(p[k:]) for p in raw for k in range(len(p))}


def threshold(q):
    """Count completions by the first square away from the six root lines."""
    counts = Counter()
    previous = 0
    for t in sorted({x+y for x, y in combinations(q, 2)}):
        if q[2] + q[3] > t:
            continue
        j6 = sum(x + q[5] <= t for x in q[:5])
        j5 = sum(x + q[4] <= t for x in q[:4])
        total = 2*j6*max(0, j5-1)
        if total != previous:
            require(total > previous, 'nonmonotone cumulative count')
            counts[sum(q)-2*t] = total-previous
        previous = total
    require(previous == 30, 'missing classes')
    return counts


def labelings():
    """One labeling per orbit of the four vertex permutations."""
    edges = list(combinations(range(4), 2))
    sym = [tuple(edges.index(tuple(sorted((p[i], p[j])))) for i, j in edges)
           for p in permutations(range(4))]
    seen = set()
    for u in permutations(range(6)):
        if u not in seen:
            orbit = {tuple(u[i] for i in g) for g in sym}
            require(len(orbit) == 24 and seen.isdisjoint(orbit), 'label orbits')
            seen.update(orbit)
            yield u
    require(len(seen) == 720, 'labeling count')


def direct(labels, limit):
    """Compute through the first multiple by a complete dual-coordinate box."""
    # Twice the Gram in the basis ei-e4. The edge order is 12,13,14,23,24,34.
    a, b, c, d, e, f = labels
    h = ((2*c, c+e-a, c+f-b), (c+e-a, 2*e, e+f-d), (c+f-b, e+f-d, 2*f))
    u, v, w = h[0]
    _, r, s = h[1]
    k = h[2][2]
    det = u*(r*k-s*s) + v*(w*s-v*k) + w*(v*s-w*r)
    require(u > 0 and u*r > v*v and det > 0, 'Gram matrix')
    # If Q[x] <= limit then x_i^2 <= 2*limit (h inverse)_ii.
    bounds = [isqrt(2*limit*(h[i][i]*h[j][j]-h[i][j]**2)//det)
              for i, j in ((1, 2), (0, 2), (0, 1))]
    squares = []
    for x, y, z in product(*(range(-t, t+1) for t in bounds)):
        if (x, y, z) <= (0, 0, 0):
            continue
        last = -x-y-z
        value = -a*x*y-b*x*z-c*x*last-d*y*z-e*y*last-f*z*last
        if value <= limit:
            squares.append(value)
    return sorted(squares)


def check(source):
    rows = table(source)
    plain, all_lists = patterns()
    require((len(plain), len(all_lists)) == (11, 17), 'path count')
    require(plain == {r[2] for r in rows[:11]}, 'uncapped rows')
    require(all_lists == {r[2] for r in rows}, 'full list of counts')
    placements = list(labelings())
    require(len(placements) == 30, 'number of placements')
    for index, (q, shown, counts) in enumerate(rows):
        require(len(q) == 6 and tuple(sorted(set(q))) == q and q[0] > 0, q)
        limit = 4*q[0]
        require(q[-1] < limit and sum(q[:4])-sum(q[4:]) > q[5], ('hypotheses', q))
        first = threshold(q)
        require((max(first) < limit) == (index < 11), ('first multiple', q))
        predicted, actual = Counter(), Counter()
        for value, number in first.items():
            predicted[min(limit, value)] += number
        for p in placements:
            squares = direct([q[i] for i in p], limit)
            require(len(squares) >= 7 and tuple(squares[:6]) == q, (q, p, squares))
            actual[squares[6]] += 1
        require(predicted == actual, ('formula', q))
        require(tuple(sorted(actual)) == shown, ('next squares', q))
        require(tuple(actual[v] for v in shown) == counts, ('class counts', q))
    return len(placements)*len(rows)


def main():
    source = Path(__file__).with_name('paper.tex').read_text(encoding='utf-8')
    total = check(source)
    print('Seventeen frequency lists verified on', total, 'ternary forms.')


if __name__ == '__main__':
    if len(sys.argv) != 1:
        raise SystemExit('Run frequencies.py with no arguments.')
    main()
