"""Second calculation.  Enumerate the complete vector lists in the required
range and recover the volume polynomials from determinants.

This program uses neither the first program nor the tables in the TeX file.
"""
from itertools import permutations, product
from math import isqrt


def check(value):
    if not value:
        raise ArithmeticError('Inconsistent example')


def det(matrix):
    if len(matrix) == 1:
        return matrix[0][0]
    return sum((-1)**i * x * det([r[:i]+r[i+1:] for r in matrix[1:]])
               for i, x in enumerate(matrix[0]))


def doubled(a, b, c, d, e, z):
    # Recover inner products from squares of sums by polarization.
    ab, bc = d-a-b, e-b-c
    ac = z-a-b-c-ab-bc
    return [[2*a, ab, ac], [ab, 2*b, bc], [ac, bc, 2*c]]


def values(form, limit):
    # Cauchy-Schwarz gives x_i^2 <= limit times inverse Gram entry ii.
    D = det(form)
    check(form[0][0] > 0 and det([x[:2] for x in form[:2]]) > 0 and D > 0)
    ranges = []
    for i in range(3):
        minor = [r[:i]+r[i+1:] for r in form[:i]+form[i+1:]]
        k = isqrt((2*limit*det(minor)) // D)
        ranges.append(range(-k, k+1))
    found = []
    for v in product(*ranges):
        if v > (0, 0, 0):
            h = sum(x*y*e for x, row in zip(v, form) for y, e in zip(v, row))
            check(h > 0 and h % 2 == 0)
            if h <= 2*limit:
                found.append(h//2)
    return sorted(found)


def canonical_orders(lo):
    for t in permutations(range(lo, lo+5)):
        a, b, c, d, e = t
        if a < min(c, d, e):
            yield (b, d, '-+'[int(c<e)]), t


def tails():
    expected = list(range(10, 16))
    ans = {}
    for label, x in canonical_orders(11):
        entries = values(doubled(*x, 10), 33)
        check(entries[:6] == expected and len(entries) >= 11)
        ans[label] = tuple(entries[6:11])
    check(len(set(ans.values())) == len(ans) == 30)
    # Retain all permutations for a further check of the ordering convention.
    all_tails = set()
    for v in permutations(expected):
        seq = values(doubled(*v), 33)
        check(seq[:6] == expected and len(seq) >= 11)
        all_tails.add(tuple(seq[6:11]))
    check(set(ans.values()) == all_tails)
    return ans


def roots():
    ans = {}
    for label, x in canonical_orders(19):
        def f(k):
            value = det(doubled(*x, k))
            check(value % 2 == 0)
            return 4*17**3-value//2

        a0, a1, a2 = [f(k) for k in (24, 25, 26)]
        b = label[0]
        check(a2-2*a1+a0 == 2*b)
        L = 49*b+a0-a1
        H = a0-24**2*b+24*L
        check(a0 > 0 > f(27) == b*27**2-L*27+H)
        disc = L**2-4*b*H
        check(disc > 0 and isqrt(disc)**2 != disc)
        check(all(other[0]*b != L*key[0] for key, other in ans.items()))
        # All six roots, and no other pairs, are present through 27 at
        # both endpoints. The form depends affinely on the unknown label.
        for k in (24, 27):
            check(values(doubled(*x, k), 27) == [19, 20, 21, 22, 23, k])
        ans[label] = (L, H, disc, isqrt(disc))
    check(len(ans) == 30)
    return ans


if __name__ == '__main__':
    print('Orders for the thirty unit-volume roots', len(roots()))
    print('Distinct lists from 720 permutations', len(tails()))
    print('Vector and determinant checks passed.')
