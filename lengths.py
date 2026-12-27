"""Check the all-length examples, the two small tables and the seven groups.

Uses the Python standard library. No root is distinguished by rounding it.
The paper proves the statements about all real lists and all lengths.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import re
import runpy
import sys

ROOT = Path(__file__).resolve().parent


def check(ok, info):
    if not ok:
        raise ArithmeticError(info)


def rows(source, key):
    start, stop = '% BEGIN '+key, '% END '+key
    check(source.count(start) == source.count(stop) == 1, key)
    return source.split(start)[1].split(stop)[0].strip().splitlines()


def templates(source):
    """Return the six pairs and the initial matching counts before 9, 12, 15."""
    table = {}
    for line in rows(source, 'TEMPLATES'):
        cols = line.strip()
        check(cols.endswith(r'\\'), line)
        fields = cols[:-2].split('&')
        check(len(fields) == 6, line)
        for k in (0, 3):
            b, d = map(int, fields[k:k+2])
            v = re.fullmatch(r'\$([0-9]+(?:,[0-9]+)*)\$', fields[k+2])
            check(v and (b,d) not in table, line)
            table[b,d] = tuple(map(int, v[1].split(','))) + (9,12,15)
    check(set(table) == {(1,1),(1,2),(1,3),(2,1),(2,2),(3,2)}, 'templates')
    return table


def ordinary(source, rec, freq, h):
    """Compare full matching enumeration with the templates and preceding table."""
    outcome = set()
    cap = 17*(h+1)**2
    jobs = 0
    for (b,d), path in templates(source).items():
        r = 2+b+d
        for j in range(-r, r+1):
            x = cap-17+j
            q = (17,x,x+1,x+1+b,x+2+b,x+r)
            prefix = tuple(17*i*i for i in range(1,h+1)) + q[1:]
            data = rec['extract'](prefix, 6)
            check(data == (q,q[-1],h) and rec['ordinary'](data), q)
            counts = Counter(max(map(sum, p)) for p in rec['matchings'](q))
            cumulative = []
            actual = Counter()
            for largest in sorted(counts):
                cumulative.append(sum(counts[w] for w in counts if w <= largest))
                actual[min(cap, sum(q)-2*largest)] += 2*counts[largest]
            check(tuple(cumulative) == path, (q, path))
            check(actual == rec['next_values'](data), (q, actual))
            outcome.add(tuple(actual[v] for v in sorted(actual)))
            jobs += 1
    check(jobs == 72 and outcome == {row[2] for row in freq['table'](source)}, h)
    return jobs


def four_det(q, z):
    """Use the three vectors from vertex 4 instead of consecutive differences."""
    a,b,c,d,e = q
    x,y,w = z+e-a, z+c-d, e+c-b
    return 4*z*e*c + x*y*w - z*w*w - e*y*y - c*x*x


def coefficients(q):
    c = four_det(q,0)
    a = (four_det(q,1)+four_det(q,-1)-2*c)//2
    check(a == -q[1], q)
    return a, four_det(q,1)-a-c, c


def separate(left, right, det4):
    """Nonzero resultant of the two quadratics at four times a determinant."""
    a,b,c = left
    d,e,f = right
    c -= det4
    f -= det4
    return (a*f-c*d)**2 != (a*e-b*d)*(b*f-c*e)


def volume(source, rec):
    """Use the five integers of the last example. Compare all thresholds exactly."""
    q = (54,209,210,211,212)
    cap = 216
    det4 = 4*1660000
    M = q[-1]
    orders = list(rec['orders'](q))
    check(len(set(orders)) == 30 and cap == 4*q[0] < 4*q[1], 'orders and multiple')
    check(M < cap < M+sum(q[:4])-3*M, 'other primitive lines')
    mids = [F(sum(v)-2*v[1],2) for v in orders]
    check(min(mids) > cap, 'orientation')
    lo = max(four_det(v,M) for v in orders)
    hi = min(four_det(v,z) for v,z in zip(orders,mids))
    check((lo,hi) == (6593620,6692956), 'endpoint values')
    crit = sorted(four_det(v,cap) for v in orders)
    check(len(set(crit)) == 30 and lo < crit[0] < crit[-1] < hi, 'thresholds')
    ranges = [(len(s),min(s),max(s)) for s in
              ([v for v in crit if v < det4], [v for v in crit if v > det4])]
    shown = []
    for line in rows(source, 'THRESHOLDS'):
        m = re.fullmatch(r'(\d+) & \$(\d+)\$ to \$(\d+)\$\\\\', line.strip())
        check(m, line)
        shown.append(tuple(map(int, m.groups())))
    check(shown == ranges and ranges[0][0] == 24 and ranges[1][0] == 6, ranges)
    check('Take $54,209,210,211,212$ and $D=1\\,660\\,000$.' in source, 'example')
    check('$6593620$ and $6692956$' in source, 'endpoints')
    polynomials = list(map(coefficients, orders))

    def test(value):
        check(len(rec['recognize'](q, F(value,4))) == 30, value)
        for v,w in combinations(polynomials,2):
            check(separate(v,w,value), (v,w,value))
        k = sum(t < value for t in crit)
        return 30-k+int(k > 0)

    check(test(det4) == 7, 'example')
    limits = [lo]+crit+[hi]
    counts = {test(F(l+r,2)) for l,r in zip(limits,limits[1:])}
    check(counts == set(range(1,31)), 'all group counts')


def main():
    source = (ROOT/'paper.tex').read_text(encoding='utf-8')
    rec = runpy.run_path(str(ROOT/'recognize.py'))
    freq = runpy.run_path(str(ROOT/'frequencies.py'))
    cases = sum(ordinary(source,rec,freq,h) for h in (1,2,7,300))
    print('Seventeen patterns at each of four lengths:', cases, 'examples.')
    volume(source,rec)
    print('Seven groups at determinant 1660000. All counts 1 through 30 verified.')


if __name__ == '__main__':
    if len(sys.argv) != 1:
        raise SystemExit('Run lengths.py with no arguments.')
    main()
