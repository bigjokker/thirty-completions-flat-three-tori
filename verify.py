"""Verify this edition's files from any directory, then replay examples."""
from collections import Counter
from fractions import Fraction as F
from math import isqrt
import re
import hashlib
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parent


def verify_files():
    seen = set()
    for line in (ROOT / 'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        value, name = line.split('  ', 1)
        file = ROOT / name
        if (name in seen or name.startswith('/') or '\\' in name or
                '..' in file.parts or file.is_symlink() or
                ROOT not in file.resolve().parents):
            raise ValueError('Invalid manifest entry: ' + name)
        if hashlib.sha256(file.read_bytes()).hexdigest() != value:
            raise ValueError('File differs: ' + name)
        seen.add(name)
    required = {'paper.pdf', 'paper.tex', 'README.md', 'CITATION.cff',
                'LICENSE.md', 'SOURCES.md', 'VERIFY.md', 'LICENSES/MIT.txt',
                'LICENSES/CC-BY-4.0.txt', '.gitattributes', 'verify.py',
                'edges.py', 'lattice.py', 'recognize.py', 'crosscheck.py', 'frequencies.py',
                'lengths.py'}
    if seen != required:
        raise ValueError('Incomplete or different manifest')
    print('File digests match:', len(seen))


def check(value, label):
    if not value:
        raise ArithmeticError(label)


def printed_tables():
    """Read both pairs of numeric columns directly from the article source."""
    rows1, rows2 = {}, {}
    for line in (ROOT / 'paper.tex').read_text(encoding='utf-8').splitlines():
        if not re.fullmatch(r'\d+(?:\s*&\s*[\d ]+)+\s*\\\\', line):
            continue
        fields = [field.strip() for field in line[:-2].split('&')]
        b, d = map(int, fields[:2])
        if len(fields) == 8:
            left, right, disc = fields[2:4], fields[4:6], fields[6:]
            for s, data in (('+', left), ('-', right)):
                check((b,d,s) not in rows1, 'repeated table row')
                rows1[b,d,s] = tuple(map(int, data+disc))
        elif len(fields) == 4:
            for s, data in (('+', fields[2]), ('-', fields[3])):
                check((b,d,s) not in rows2, 'repeated table row')
                rows2[b,d,s] = tuple(map(int, data.split()))
    check(len(rows1) == len(rows2) == 30, 'two printed tables')
    return rows1, rows2


def controls(decide, values):
    cases = [
        ([10,11,12,13,14,15], None, True),
        ([18,46,47,48,49,50], None, True),   # 50/18 is no integer square
        ([10,11,12,13,14,15,17], None, False),
        ([9,32,33,34,35,36,36], None, True),
        ([9,32,33,34,35,36], None, False),
        ([9,32,33,34,35,36,36,37], None, False),
        ([1,1,1,1,1,1], None, False),
        ([1,1,1,1,1], F(35,64), False),
        ([F(x,17) for x in range(19,24)], 1, True),
        (range(19,24), 17**3, True),
        (range(19,24), 1, False),
        (range(100,105), 546875, True),
        ([1,4,9,16,25,81,82,83,84,85], None, False),  # omitted multiples
        ([26,100,101,102,103,104], 186524, True),
        ([26,100,101,102,103,104,104], 186524, False),
        ([10,11,12,13,14,16], None, False),   # K is exactly the sixth label
        ([10,11,12,13,14,14], None, False),
        ([10,36,37,38,39,40,40], None, True),
        ([10,36,37,38,39,40], None, False)
    ]
    for pairs, D, result in cases:
        check(len(decide(pairs,D)) == (30 if result else 0), 'recognition control')
    # At K, a genuine extra direction occurs in six classes. Multiples
    # common to every class may also occur at K (second example below).
    for labels in ([9,32,33,34,35,36], [10,34,35,36,37,38]):
        K = sum(labels[:4])-sum(labels[4:])
        full = sorted(t*j*j for t in labels for j in range(1,isqrt(K//t)+1))
        answers = decide(full)
        check(len(answers) == 30, 'criterion at K')
        counts = Counter(tuple(values(*row,K)) for row in answers)
        check(counts == Counter({tuple(full):24, tuple(full+[K]):6}), 'K tie')
    return len(cases)


def main():
    if len(sys.argv) != 1:
        raise SystemExit('Run verify.py with no arguments.')
    verify_files()
    first = runpy.run_path(str(ROOT / 'edges.py'))
    second = runpy.run_path(str(ROOT / 'lattice.py'))
    test = runpy.run_path(str(ROOT / 'recognize.py'))
    roots, tails = printed_tables()
    check(roots == first['roots']() == second['roots'](), 'unit volume')
    check(tails == first['tails']() == second['tails'](), 'unrestricted volume')
    print('Both calculations agree with every entry of the first two tables.')

    def listed(a,b,c,d,e,z,K):
        return second['values'](second['doubled'](*map(int, (a,b,c,d,e,z))), K)

    n = controls(test['recognize'], listed)
    print('Recognition controls:', n)
    print('First extra direction on 6 of 30 forms in each boundary control.')
    extra = runpy.run_path(str(ROOT / 'crosscheck.py'))
    extra['main']()
    freq = runpy.run_path(str(ROOT / 'frequencies.py'))
    freq['main']()
    for q, shown, counts in freq['table']((ROOT / 'paper.tex').read_text(encoding='utf-8')):
        data = test['extract'](q, 6)
        check(test['next_values'](data) == dict(zip(shown, counts)), 'frequency table')
    runpy.run_path(str(ROOT / 'lengths.py'))['main']()
    print('PASS')


if __name__ == '__main__':
    main()
