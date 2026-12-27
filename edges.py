"""Recreate the two tables by the edge calculations in the paper.

No external libraries or inputs.  In each output key the first two labels
are b,d, and the final sign says whether c<e (+) or c>e (-).
"""
from fractions import Fraction
from itertools import permutations
from math import isqrt


def ensure(value, message):
    if not value:
        raise ArithmeticError(message)


def trials(start):
    # z labels the end edge, b the opposite one.  a is the least
    # remaining label.  Walk through the columns of each table in order.
    labels = list(range(start, start+5))
    for b in labels:
        remaining = [x for x in labels if x != b]
        a = remaining[0]
        for d, c, e in permutations(remaining[1:]):
            yield (b, d, '+' if c < e else '-'), (a, b, c, d, e)


def tails():
    result = {}
    for name, (a, b, c, d, e) in trials(11):
        z = 10
        # Four coordinates of magnitude 1, two of each sign.
        tail = [75-2*s for s in (a+c, b+z, d+e)]
        # One doubled coordinate, then two of the opposite sign.
        for tri in ((a,b,d), (d,c,z), (a,e,z), (b,c,e)):
            tail.extend(2*sum(tri)-3*w for w in tri)
        values = tuple(sorted(tail)[:5])
        ensure(15 < values[0] and values[-1] <= 33, 'support bound')
        result[name] = values
    counts = [len({v[:k] for v in result.values()}) for k in range(6)]
    ensure(counts == [1, 5, 13, 24, 29, 30], 'number of continuations')
    return result


def roots():
    result = {}
    ratios = set()
    low, high = [], []
    for name, (a, b, c, d, e) in trials(19):
        # Twice the three mixed inner products are p, z+j, r.
        p, j, r = d-a-b, b-d-e, e-b-c
        L = p*r-2*b*j
        H = 4*(17**3-a*b*c) + a*r*r+b*j*j+c*p*p-p*j*r
        disc = L*L-4*b*H
        ensure(disc > 0 and isqrt(disc)**2 < disc, 'irrational roots')
        lower = b*24**2-L*24+H
        upper = b*27**2-L*27+H
        ensure(lower > 0 > upper, 'root bracket')
        low.append(lower)
        high.append(upper)
        ratios.add(Fraction(L, b))
        result[name] = (L, H, disc, isqrt(disc))
    ensure(len(ratios) == 30, 'distinct monic coefficients')
    ensure((min(low), max(high)) == (144, -65), 'table extremes')
    return result


if __name__ == '__main__':
    print('Unit volume. Columns b d order L H discriminant floor_square_root')
    for key, value in roots().items():
        print(*key, *value)
    print('Volume unspecified. Columns b d order then pair values 7 to 11')
    for key, value in tails().items():
        print(*key, *value)
    print('Both edge tables passed.')
