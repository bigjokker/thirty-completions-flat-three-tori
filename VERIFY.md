# Checking the paper

The proofs in [the PDF](paper.pdf) use real positive definite forms. The programs are optional. They need only the Python standard library and work offline. Use Python 3.11 or newer and run the commands from the extracted folder. `python3` or `py -3` can replace `python` if appropriate.

## 1. Reproduce the tables

```text
python -I -B verify.py
```

Expected output

```text
File digests match: 17
Both calculations agree with every entry of the first two tables.
Recognition controls: 19
First extra direction on 6 of 30 forms in each boundary control.
Intervals: 1064 nonempty: 442 determinant tests: 2210
Next entries checked by enumeration: 150
Both determinant endpoints and the double 104 passed.
Seventeen frequency lists verified on 510 ternary forms.
Seventeen patterns at each of four lengths: 288 examples.
Seven groups at determinant 1660000. All counts 1 through 30 verified.
PASS
```

The verifier checks the filenames recorded in [SHA256SUMS](SHA256SUMS) and recalculates each digest from the bytes. It ignores unrelated extra files. It checks the two initial tables, the seventeen examples and the two tables in Section 16 against the rows in [paper.tex](paper.tex). Numbers in the running text, such as the two lists on page 1 and the determinant windows, are checked by the commands below with their stated outputs, not read from the source. A checksum detects changes relative to the supplied manifest. It cannot establish authorship or certify the proof.

To see the two methods separately, run

```text
python -I -B edges.py
python -I -B lattice.py
```

- [edges.py](edges.py) uses the combinatorial list of patterns on page 11 and the determinant polynomial on pages 9–10. Output order `+` means c < e and `-` means c > e. Each of the 15 printed rows has these two choices.
- [lattice.py](lattice.py) builds twice the Gram matrix. It enumerates all integer vectors through the required square T using the bound xᵢ² ≤ T (G⁻¹)ᵢᵢ from Cauchy–Schwarz. The determinant polynomial is recovered by evaluating integer determinants at consecutive points. In the volume-one example it checks every vector through 27 at both unscaled endpoints 24 and 27. The form is affine in the changing entry, so all other pairs remain strictly above 27 in between.

The first calculation counts the distinct ordinary continuations at lengths 6, 7, 8, 9, 10 and 11 in pairs. The counts are 1, 5, 13, 24, 29 and 30. The second calculation keeps all 720 label permutations as a cross-check. For volume one the calculations check that all 30 roots are irrational and different.

## 2. Test a list

```text
python -I -B recognize.py 10 11 12 13 14 15
python -I -B recognize.py --volume 1 19/17 20/17 21/17 22/17 23/17
python -I -B recognize.py --det 4913 19 20 21 22 23
```

Each prints `YES - exactly thirty completions.` The third command uses the unscaled data from the second, with Gram determinant 17³. The determinant is taken on the frequency lattice. Torus volume V corresponds to determinant 1/V².

Supply one positive rational squared length per antipodal pair in nondecreasing order. Include all multiples and repetitions. For a positive Laplace spectrum first divide by 4π² and take positions 1, 3, 5 and so on. Each length may be entered as an integer, an exact finite decimal or a fraction such as `19/17`. Rounded measurements may give a different decision from exact data.

Add `--show` to print the thirty labels. The order is a, b, c, d, e, z of [page 9](paper.pdf#page=9). Use these as printed, without further scaling. Their doubled frequency Gram matrix is

```text
[ 2a       d-a-b    z+b-d-e ]
[ d-a-b    2b       e-b-c   ]
[ z+b-d-e  e-b-c    2c      ]
```

With a prescribed determinant the program prints z in exact radical form, without simplifying. For example `9881/52 + sqrt(19989841/2704)` from `--det 186524 --show 26 100 101 102 103 104` equals 276, since 19989841 = 4471². In the test for two admissible roots it writes them as w ± √r. Both must be inside (M, P−M) and within [Y, P−Y], where Y is the final observation. This is tested by comparing squared distances to the vertex w. No floating-point square roots are used.

## 3. Force the boundary cases

```text
python -I -B recognize.py 9 32 33 34 35 36
python -I -B recognize.py 9 32 33 34 35 36 36
python -I -B recognize.py 9 32 33 34 35 36 36 37
python -I -B recognize.py 10 34 35 36 37 38 40
python -I -B recognize.py 10 34 35 36 37 38 40 40
```

Expect NO, YES, NO, YES, NO. In the first three lists a proper multiple gives the first 36. The sixth primitive pair is required. At 37 an extra pair occurs for only six labelings. In the last two lists the boundary K is 40 and every lattice already has a 40 from doubling the shortest vector. A second copy eliminates 24 of them.

Count a multiple only when the ratio is the square of an integer. In `18 46 47 48 49 50`, the ratio 50/18 = (5/3)² does not come from an integer multiplier. All six observations here are primitive, and the result is YES.

A negative response is `NO - the criterion for thirty isolated answers fails.` This says nothing about realizability or how many other answers there are. For example `10 11 12 13 14 16` gives NO, while [page 32](paper.pdf#page=32) proves by hand that this list has twenty-seven isolated answers. A malformed input is an error with a nonzero exit code.

## 4. Find the next value or the allowed volumes

Use `--next` when the volume is free. It counts the classes giving each possible next squared length. The six observed labels admit fifteen matchings into opposite edges and two placements per matching. The first square outside the six root lines equals the sum of the six labels less twice the largest matched sum. Take the smaller of this and the next multiple on a root line.

```text
python -I -B recognize.py --next 20 21 25 26 29 31
```

Expected output

```text
YES - exactly thirty completions.
Next square   Number of classes
32   6
38   6
40   6
42   4
44   4
48   2
50   2
```

For prescribed volume the option `--window` gives every frequency determinant D that works. The volume is 1/√D. In particular, going from determinant to volume reverses the bounds and their endpoints.

```text
python -I -B recognize.py --window 19 20 21 22 23
python -I -B recognize.py --window 26 100 101 102 103 104
python -I -B recognize.py --window 79 81 154 155 156
```

The respective results are

```text
19129/4 < D < 114243/23
186524 <= D < 76859117/412
No determinant gives thirty isolated answers.
```

In the second example, remove the multiple 104 = 4 × 26. The largest primitive label is 103. Equality is permitted at the lower endpoint because the last observation exceeds 103. The matrix from page 9 with a, b, c, d, e, z equal to 100, 26, 102, 101, 103, 276 has determinant 186524. It gives a second pair of square 104, from A−C. No other solution gives it.

```text
python -I -B recognize.py --det 186524 26 100 101 102 103 104
python -I -B recognize.py --det 186524 26 100 101 102 103 104 104
```

Expect YES, then NO. The third window example above shows why the vertex comparison matters even when the two determinant bounds alone leave room.

[The additional checks](crosscheck.py) run inside `verify.py` or separately using `python -I -B crosscheck.py`. They compare the short rule with all fifteen determinant quadratics, each interpolated from values of a matrix determinant. There are 1,064 tests of labels and thresholds, including intermediate thresholds that need not occur as observations. The 442 nonempty intervals also give five determinant tests each. Five ordinary examples are compared with direct enumeration on all thirty forms. These are checks of the implementation. The general conclusions follow from the proofs.

### Why the next measurement may tell you nothing

With unknown volume, a new direction competes against the next multiple of one of the six known ones. Try these two examples from the [last table](paper.pdf#page=28).

```text
python -I -B recognize.py --next 9 29 30 31 32 33
python -I -B recognize.py --next 9 31 32 33 34 35
python -I -B frequencies.py
```

The first list gives 34 for six classes and 36 for twenty-four. In the second list all thirty classes give 36, since doubling the shortest vector costs 4 · 9 = 36. In six of those classes a second pair has the same square. The next copy of 36 matters.

[frequencies.py](frequencies.py) checks all seventeen rows in [paper.tex](paper.tex). It computes the possible group sizes by counting paths, evaluates the formula for opposite edges and enumerates vectors of all thirty forms in each row through the first multiple. The main verifier also compares the table with the output of the recognition program. The individual test should print

```text
Seventeen frequency lists verified on 510 ternary forms.
```

## 5. Test the examples at different lengths

```text
python -I -B lengths.py
```

Expected output

```text
Seventeen patterns at each of four lengths: 288 examples.
Seven groups at determinant 1660000. All counts 1 through 30 verified.
```

[The program](lengths.py) reads the six templates on [page 29](paper.pdf#page=29) and tests 72 choices at each of 6, 7, 12 and 305 pairs. Every time, counting the fifteen matchings gives all seventeen patterns on [page 28](paper.pdf#page=28). When an initial list ends halfway through a pair, the next entry is forced. The split in the paper occurs at the first position of the following pair.

For [the final example](paper.pdf#page=31) the five labels are 54, 209, 210, 211 and 212. The determinant is 1,660,000. The program compares the thirty thresholds against it, taking four times the determinant to keep the input arithmetic integral. It checks both rows of the table and excludes shared quadratic roots by the resultant identity. Twenty-four answers give 216 next. The remaining six give six distinct smaller values.

There are thirty distinct thresholds in one open interval. The program also takes a rational determinant in each of the 31 gaps, including the two end gaps, and checks the number of groups by exact comparisons. The proof on pages 29–31 applies to every eligible length, including those beyond the finite examples.

## 6. Check the files or rebuild the PDF

On systems with GNU coreutils, `sha256sum -c SHA256SUMS` checks the digests. On Windows the first command in this guide checks them directly. For a manual comparison PowerShell's `Get-FileHash -Algorithm SHA256 .\paper.pdf` prints the PDF digest, usually in uppercase.

For a local build, copy [paper.tex](paper.tex) to a separate folder. With Tectonic 0.17.0 and its resource bundle available, set the environment variable `SOURCE_DATE_EPOCH` to `1798243200`, use UTC and run `tectonic --only-cached paper.tex`. A first build without a populated cache may require Tectonic to obtain standard TeX resources. Reproduction of exact PDF bytes depends on the TeX engine and resources. No TeX installation is needed for the checks above.
