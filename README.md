# Thirty completions of a finite spectrum in dimension three

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25695731.svg)](https://doi.org/10.5281/zenodo.25695731)

**bigjokker · Version 1.0.0 · 26 December 2026**

[Read the paper](paper.pdf) · [Try the examples](VERIFY.md) · [TeX source](paper.tex) · [Sources](SOURCES.md) · [Licenses](LICENSE.md)

How many different flat three-tori can have the same first few eigenvalues? Some lists admit continuous families. Among the answers that are isolated, the maximum is **thirty**. Giving the volume in advance leaves that maximum unchanged.

Divide positive Laplace eigenvalues by 4π². In the table one entry represents a pair of observations, with repetitions retained. A last observation ending halfway through a pair counts as hearing the pair.

| Volume | List in pairs | Least number of individual observations attaining thirty |
| --- | --- | ---: |
| Unspecified | 10, 11, 12, 13, 14, 15 | 11 |
| One | 19/17, 20/17, 21/17, 22/17, 23/17 | 9 |

Each of these lists has exactly thirty completions in total. In the second example the eleventh positive eigenvalue takes thirty distinct values. Without prescribed volume, at most seven values can occur for the next pair when thirty answers remain. All seven occur for 20, 21, 25, 26, 29, 31.

## Read by question

- [Why at most thirty?](paper.pdf#page=3) Seven lattice directions reduce the problem to fifteen orders and one missing inner product.
- [What is the shortest possible list?](paper.pdf#page=7) The proof includes partial ties.
- [Can I see all thirty answers?](paper.pdf#page=10) The two tables give ordinary continuations and exact quadratic roots for the unit-volume case.
- [What would one extra measurement tell me?](paper.pdf#page=27) The thirty answers split in seventeen possible ways when volume is unspecified. Starting from 9, 29, 30, 31, 32, 33, the next square is 34 for six answers and 36 for the other twenty-four. See [all seventeen examples](paper.pdf#page=28).
- [Which lists work?](paper.pdf#page=12) Pages 12–16 characterize every list attaining thirty without a volume constraint and give the seven-value bound. [Pages 17–20](paper.pdf#page=17) treat prescribed volume.
- [Can I decide without solving the equations?](paper.pdf#page=21) Three comparisons give the determinant range. [Page 25](paper.pdf#page=25) shows how to remove multiples, also when the observations end in a tie.
- [Does the count change for longer lists?](paper.pdf#page=26) At every greater number of observations a suitable list attains thirty.
- [What is the largest count below thirty?](paper.pdf#page=32) Twenty-seven without a volume constraint, for example for 10, 11, 12, 13, 14, 16. With a prescribed determinant twenty-nine occurs. This page is a proof by hand; no program counts these answers.
- [How does the split change with length?](paper.pdf#page=29) All seventeen patterns occur at each eligible pair count. When volume is fixed, [the next pair](paper.pdf#page=30) can take any number of distinct values from one to thirty. [A worked example](paper.pdf#page=31) has one group of twenty-four and six singletons.

## Check one value by hand

In the unit-volume table take b = 19, d = 21 and c < e. The labels are (a, b, c, d, e) = (20, 19, 22, 21, 23) and f(z) = 19z² − 1274z + 19795. Then f(24) = 10944 − 30576 + 19795 = 163 and f(27) = 13851 − 34398 + 19795 = −752, so exactly one root lies between 24 and 27. Divided by 17 it is one of the thirty possible values of the eleventh eigenvalue, in units of 4π² ([page 10](paper.pdf#page=10)).

## Try it

From an extracted copy with Python 3.11 or newer, run

```text
python -I -B verify.py
python -I -B frequencies.py
python -I -B lengths.py
python -I -B recognize.py --next 20 21 25 26 29 31
python -I -B recognize.py --window 26 100 101 102 103 104
python -I -B recognize.py --volume 1 --show 19/17 20/17 21/17 22/17 23/17
```

The first two commands after `verify.py` check the patterns and the constructions for longer lists. The `--next` example counts the answers giving each possible next value. The `--window` example prints `186524 <= D < 76859117/412`, with D the determinant of the frequency Gram matrix. At the included endpoint exactly one of the thirty answers gives another 104 next. The last command prints all thirty unit-volume answers in the table above.

The [recognition program](recognize.py) handles rational inputs exactly. It tests specifically for thirty isolated answers. A negative decision leaves the actual number of solutions undetermined. The [verification guide](VERIFY.md) gives outputs, checks at ties and the meanings of the six coordinates. All proofs can be read without software.

## Scope

The theorems are proved in the paper by geometric and algebraic arguments that can be read without software. The programs check the printed tables, the worked examples and the finite constructions in exact arithmetic, and apply the recognition test to rational lists. Please cite the title, author and version in [CITATION.cff](CITATION.cff).

The PDF has no structure tags, which may affect screen readers. The complete TeX source [paper.tex](paper.tex) and these Markdown guides are plain text.

The author used AI assistance in research, proof development, programming, writing and testing. Review was internal and AI-assisted. There is no independent human referee report. The programs are under the MIT License and the paper, TeX source, documentation and metadata under CC BY 4.0 ([LICENSE.md](LICENSE.md)).
