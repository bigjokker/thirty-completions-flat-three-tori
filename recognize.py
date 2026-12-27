"""Test a finite spectrum of a flat three-torus for thirty isolated completions.

Arguments give squared lengths per antipodal pair, in nondecreasing order.
Use positive integers, fractions or exact decimals. The default leaves the
volume free. A negative result concerns the number thirty alone.
"""
from argparse import ArgumentParser, ArgumentTypeError
from collections import Counter
from fractions import Fraction as F
from itertools import permutations


def extract(pairs, r):
    """Recover r distinct primitive labels, filling earlier multiples first."""
    pairs = tuple(map(F, pairs))
    if not pairs or min(pairs) <= 0 or any(a > b for a, b in zip(pairs, pairs[1:])):
        raise ValueError('Supply positive squared lengths in nondecreasing order.')
    h = len(pairs) - r + 1
    if h < 1:
        return None
    first = pairs[0]
    labels = [first]
    j = 2
    for value in pairs[1:]:
        if j <= h and value == j*j*first:
            j += 1
        elif value == labels[-1] or len(labels) == r:
            return None
        else:
            labels.append(value)
    if j != h+1 or len(labels) != r or (h+1)**2*first <= labels[-1]:
        return None
    return tuple(labels), pairs[-1], h


def orders(labels):
    """All thirty placements for a distinguished sixth edge."""
    for b in labels:
        rest = [v for v in labels if v != b]
        for d, c, e in permutations(rest[1:]):
            yield rest[0], b, c, d, e


def ordinary(data):
    if data is None:
        return False
    q, last, _ = data
    K = sum(q[:4])-q[4]-q[5]
    return K > q[5] and last <= K


def matchings(items):
    if not items:
        yield ()
        return
    for j in range(1, len(items)):
        for rest in matchings(items[1:j] + items[j+1:]):
            yield ((items[0], items[j]),) + rest


def next_values(data):
    """Exact next pair under the ordinary test. Two labelings per matching."""
    if not ordinary(data):
        return {}
    q, _, h = data
    total = sum(q)
    counts = Counter()
    cap = min((h+1)**2*q[0], 4*q[1])
    for pairing in matchings(q):
        other = total - 2 * max(sum(pair) for pair in pairing)
        counts[min(cap, other)] += 2
    return dict(sorted(counts.items()))


def H(x, y, z):
    """Sixteen times triangle area squared, in terms of squares of sides."""
    return 2*(x*y + x*z + y*z) - x*x - y*y - z*z


def vertex(b, a, d, c, e):
    """Return T (reflected vertex coordinate) and U (maximum determinant)."""
    center = (a + d + c + e - b - (d-a)*(e-c)/b)/2
    top = H(b, a, d)*H(b, c, e)/(16*b)
    return center, top


def bounds(labels, last):
    """Return (lower, lower_endpoint_included, upper) or None.

    Use only after confirming the labels and multiples with extract.
    The three orders are 5;13|24, 5;14|23 and 1;23|45.
    """
    i, j, k, l, M = map(F, labels)
    if not 0 < i < j < k < l < M <= last:
        return None
    center, _ = vertex(M, i, k, j, l)
    if last >= center:
        return None
    _, high = vertex(M, i, l, j, k)
    t, u = vertex(i, j, k, l, M)
    lower = u - i*(t-last)**2/4
    if lower >= high:
        return None
    return lower, last > M, high


def window(data):
    return None if data is None else bounds(data[0], data[1])


def permits(interval, D):
    if interval is None:
        return False
    low, inclusive, high = interval
    return (low < D or (inclusive and low == D)) and D < high


def volume_case(q, last, D):
    """Construct all root pairs, independently checking the fifteen quadratics."""
    q = tuple(map(F, q))
    M = q[4]
    if sum(q[:4]) <= 3*M:
        return []
    answers = []
    for a, b, c, d, e in orders(q):
        if c > e:
            continue
        P = a+c+d+e-b
        p, r, j = d-a-b, e-b-c, b-d-e
        # 4(D - det G) = b z^2 - L z + H.
        L = p*r-2*b*j
        H = 4*(D-a*b*c) + a*r*r+b*j*j+c*p*p-p*j*r
        vertex = L/(2*b)
        radicand = vertex**2-H/b
        if radicand <= 0:
            return []
        # Both roots strictly inside (M,P-M) and inside [last,P-last].
        # Compare their squared distances from the vertex without floats.
        gap = min(vertex, P-vertex)
        if not (gap > last and (gap-M)**2 > radicand
                and (gap-last)**2 >= radicand):
            return []
        for sign in ('-', '+'):
            answers.append((a,b,c,d,e,f'{vertex} {sign} sqrt({radicand})'))
    return answers


def recognize(values, D=None):
    """Return thirty label rows in path coordinates, or an empty list."""
    if D is None:
        data = extract(values, 6)
        if not ordinary(data):
            return []
        q = data[0]
        return [row + (q[5],) for row in orders(q[:5])]
    D = F(D)
    if D <= 0:
        raise ValueError('The determinant must be positive.')
    data = extract(values, 5)
    if data is None:
        return []
    q, last, _ = data
    allowed = permits(window(data), D)
    answers = volume_case(q, last, D)
    if allowed != bool(answers):
        raise ArithmeticError('The interval and the fifteen quadratics disagree.')
    return answers


def positive(text):
    try:
        q = F(text)
    except (ValueError, ZeroDivisionError):
        raise ArgumentTypeError('Expected an integer, fraction or decimal.') from None
    if q <= 0:
        raise ArgumentTypeError('Expected a strictly positive number.')
    return q


def main():
    args = ArgumentParser(description=__doc__, allow_abbrev=False)
    g = args.add_mutually_exclusive_group()
    g.add_argument('--volume', type=positive, help='prescribed torus volume')
    g.add_argument('--det', type=positive, help='prescribed frequency Gram determinant')
    g.add_argument('--window', action='store_true',
                   help='give all prescribed determinants allowing thirty answers')
    g.add_argument('--next', action='store_true',
                   help='count the next pair values with volume left free')
    args.add_argument('--show', action='store_true', help='list the six labels of each form')
    args.add_argument('pairs', type=positive, nargs='+', help='one squared length per pair')
    opt = args.parse_args()
    if opt.show and opt.window:
        args.error('Use --det with --show to select a determinant.')
    D = opt.det if opt.volume is None else 1/opt.volume**2
    try:
        if opt.window:
            interval = window(extract(opt.pairs, 5))
            if interval is None:
                print('No determinant gives thirty isolated answers.')
            else:
                low, closed, high = interval
                print(low, '<=' if closed else '<', 'D <', high)
            return
        solutions = recognize(opt.pairs, D)
    except ValueError as e:
        args.error(str(e))
    if not solutions:
        print('NO - the criterion for thirty isolated answers fails.')
        return
    if len(solutions) != 30:
        raise ArithmeticError('Unexpected number of answers')
    print('YES - exactly thirty completions.')
    if opt.next:
        print('Next square   Number of classes')
        for value, count in next_values(extract(opt.pairs, 6)).items():
            print(value, count, sep='   ')
    if opt.show:
        print('a  b  c  d  e  z   (path coordinates in the paper)')
        for row in solutions:
            print(*row)


if __name__ == '__main__':
    main()
