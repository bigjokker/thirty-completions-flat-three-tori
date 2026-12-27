"""Recheck the three comparisons and the next values by other methods.

Use all placements and reconstruct determinant parabolas by interpolation.
No external dependencies. The grid includes last values between multiples
to test the comparisons separately from recognition of an observed list.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, permutations
from pathlib import Path
import runpy


def check(value, *info):
    if not value:
        raise ArithmeticError(info)


def interpolation(q, doubled, det):
    """Find reflected vertex, maximum and curvature in every order."""
    rows = []
    for a, b, c, d, e in permutations(q):
        if a > min(d, c, e) or c > e:
            continue
        # Evaluate det(2G), so the answer is 8 times the determinant.
        z0, z1, z2 = [det(doubled(a, b, c, d, e, x)) for x in range(3)]
        A = F(z2 - 2*z1 + z0, 16)
        B = F(z1 - z0, 8) - A
        C = F(z0, 8)
        check(A == -F(b, 4), q, b)
        v = -B/(2*A)
        P = a + c + d + e - b
        rows.append((min(v, P-v), C + B*v/2, A))
    check(len(rows) == 15, q)
    return rows


def intersection(rows, M, last):
    if min(x for x, _, _ in rows) <= last:
        return None
    lo = max(peak + A*(last-x)**2 for x, peak, A in rows)
    hi = min(peak for _, peak, _ in rows)
    return (lo, last > M, hi) if lo < hi else None


def compare(test, lat):
    total = nonempty = trials = 0
    for bank in (range(1, 15), range(24, 34)):
        for q in combinations(bank, 5):
            M = F(q[-1])
            margin = sum(q[:-1]) - 3*M
            if margin <= 0:
                continue
            rows = interpolation(q, lat['doubled'], lat['det'])
            for last in (M, M + F(1, 7), M + 1, M + margin/2):
                ref = intersection(rows, M, last)
                got = test['bounds'](q, last)
                check(got == ref, q, last, got, ref)
                total += 1
                if got is not None:
                    nonempty += 1
                    lo, _, hi = got
                    for D in (lo - F(1, 1000), lo, (lo+hi)/2, hi, hi+1):
                        n = len(test['volume_case'](q, last, D))
                        check(n == (30 if test['permits'](got, D) else 0), q, last, D)
                        trials += 1
    check((total, nonempty, trials) == (1064, 442, 2210), 'grid')
    return total, nonempty, trials


def next_entries(test, lat):
    """Compare matching counts with actual lists of vectors, retaining ties."""
    panel = [([20,21,25,26,29,31], 50),
             ([10,11,12,13,14,15], 25),
             ([10,34,35,36,37,38], 40),
             ([10,34,35,36,37,38,40], 80),
             ([9,32,33,34,35,36,36], 72)]
    for pairs, limit in panel:
        direct = Counter()
        answers = test['recognize'](pairs)
        check(len(answers) == 30, pairs)
        for labels in answers:
            G = lat['doubled'](*map(int, labels))
            v = lat['values'](G, limit)
            check(v[:len(pairs)] == pairs and len(v) > len(pairs), pairs, v)
            direct[v[len(pairs)]] += 1
        predicted = test['next_values'](test['extract'](pairs, 6))
        check(direct == predicted, pairs, direct, predicted)
        if pairs == panel[0][0]:
            check(direct == {32:6, 38:6, 40:6, 42:4, 44:4, 48:2, 50:2}, 'seven')
    return len(panel)*30


def endpoints(test, lat):
    """Test both conventions at the lower end of the determinant interval."""
    for pairs, expected in [
            ([19,20,21,22,23], (F(19129,4), False, F(114243,23))),
            ([26,100,101,102,103,104], (F(186524), True, F(76859117,412)))]:
        data = test['extract'](pairs, 5)
        interval = test['window'](data)
        check(interval == expected, pairs, interval)
        labels, last, _ = data
        rows = interpolation(tuple(map(int, labels)), lat['doubled'], lat['det'])
        check(intersection(rows, labels[-1], last) == expected, 'independent interval')
        lo, inclusive, hi = interval
        for D, count in [(lo-F(1,10000), 0), (lo, 30 if inclusive else 0),
                         ((lo+hi)/2, 30), (hi, 0)]:
            check(len(test['recognize'](pairs, D)) == count, pairs, D)
        if inclusive:
            check(sum(h+A*(last-t)**2 == lo for t,h,A in rows) == 1,
                  'one root on the boundary')
            check(not test['recognize'](pairs+[last], lo), 'extra copy')
            # At this endpoint a=100, b=26, c=102, d=101, e=103.
            z = 100+102+101+103-26-104
            G = lat['doubled'](100, 26, 102, 101, 103, z)
            check(lat['det'](G) == 8*lo and lat['values'](G, 104) == pairs+[104],
                  'literal boundary lattice')


def vertex_needed(test):
    """The determinant can lie strictly between the two bounds and still fail."""
    q = tuple(map(F, (79, 81, 154, 155, 156)))
    i, j, k, l, M = q
    T, _ = test['vertex'](M, i, k, j, l)
    _, U = test['vertex'](M, i, l, j, k)
    x, u = test['vertex'](i, j, k, l, M)
    lower = u - i*(x - M)**2/4
    check((T, lower, U) == (F(7213,52), 750209, F(117039055,156)), 'first comparison')
    check(lower < 750210 < U and T < M and test['bounds'](q, M) is None, 'empty')
    check(not test['recognize'](q, 750210), 'determinant alone')


def main():
    root = Path(__file__).resolve().parent
    test = runpy.run_path(str(root/'recognize.py'))
    lat = runpy.run_path(str(root/'lattice.py'))
    total, nonempty, trials = compare(test, lat)
    n = next_entries(test, lat)
    endpoints(test, lat)
    vertex_needed(test)
    print('Intervals:', total, 'nonempty:', nonempty, 'determinant tests:', trials)
    print('Next entries checked by enumeration:', n)
    print('Both determinant endpoints and the double 104 passed.')


if __name__ == '__main__':
    main()
