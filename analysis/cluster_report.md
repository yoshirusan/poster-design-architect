# Phase 1 - corpus clustering report

Corpus **1000** images · embedding `openai/clip-vit-base-patch32` (512-d) · UMAP-10 → k-means, k=**12**

## k sweep

| k | sil (UMAP-10) | sil (CLIP-512) | smallest | largest |
| --- | --- | --- | --- | --- |
| 8 | 0.2334 | 0.0020 | 78 | 153 |
| 9 | 0.2411 | -0.0039 | 91 | 139 |
| 10 | 0.2477 | -0.0040 | 41 | 138 |
| 11 | 0.2473 | -0.0016 | 55 | 130 |
| 12 **← chosen** | 0.2493 | -0.0017 | 56 | 130 |
| 13 | 0.2553 | -0.0027 | 55 | 127 |
| 14 | 0.2582 | -0.0031 | 34 | 105 |

HDBSCAN cross-check: **11** natural density clusters, 505 noise (50.5%).

## Cluster summary

| C | n | whitespace % | colours | contrast | sat p90 | mono % | light ground % | edge | texture | symmetry | aspect | dominant mass zones |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **C0** | 56 | 51.9 | 5.0 | 15.55 | 0.018 | 66 | 43 | 0.0789 | 0.795 | 0.796 | 0.8 | mid 0.56 > ctr 0.56 > left 0.47 |
| **C1** | 63 | 34.8 | 6.0 | 2.57 | 0.8 | 3 | 33 | 0.1457 | 0.798 | 0.729 | 0.8 | mid 0.69 > ctr 0.67 > right 0.65 |
| **C2** | 69 | 45.1 | 6.0 | 2.36 | 0.569 | 17 | 41 | 0.0818 | 0.729 | 0.764 | 1.0 | ctr 0.65 > mid 0.63 > left 0.55 |
| **C3** | 63 | 48.4 | 5.0 | 14.42 | 0.529 | 30 | 37 | 0.0889 | 0.793 | 0.846 | 1.0 | ctr 0.66 > mid 0.55 > bot 0.51 |
| **C4** | 130 | 45.9 | 5.0 | 5.17 | 0.665 | 15 | 26 | 0.0916 | 0.751 | 0.777 | 0.8 | ctr 0.64 > mid 0.62 > top 0.53 |
| **C5** | 87 | 52.8 | 5.0 | 7.43 | 0.086 | 63 | 37 | 0.0794 | 0.758 | 0.744 | 1.0 | ctr 0.57 > mid 0.51 > bot 0.47 |
| **C6** | 94 | 49.2 | 5.0 | 6.74 | 0.404 | 35 | 29 | 0.0704 | 0.751 | 0.872 | 1.0 | ctr 0.72 > mid 0.56 > top 0.50 |
| **C7** | 92 | 47.1 | 6.0 | 4.99 | 0.308 | 39 | 42 | 0.1006 | 0.749 | 0.747 | 0.8 | ctr 0.62 > mid 0.59 > left 0.52 |
| **C8** | 121 | 54.1 | 5.0 | 3.72 | 0.525 | 33 | 55 | 0.0604 | 0.715 | 0.774 | 0.8 | ctr 0.55 > mid 0.53 > left 0.45 |
| **C9** | 74 | 49.5 | 5.0 | 10.51 | 0.149 | 58 | 46 | 0.0861 | 0.784 | 0.783 | 1.0 | ctr 0.58 > mid 0.53 > left 0.50 |
| **C10** | 76 | 51.6 | 5.0 | 9.77 | 0.31 | 38 | 26 | 0.0845 | 0.764 | 0.818 | 1.0 | ctr 0.66 > mid 0.56 > top 0.47 |
| **C11** | 75 | 51.3 | 5.0 | 3.95 | 0.604 | 15 | 52 | 0.0828 | 0.75 | 0.821 | 0.82 | ctr 0.64 > mid 0.55 > bot 0.47 |

## Ink-mass grids (5 × 7 — blank = empty, `@` = saturated)

**C0** (n=56)
```
- - = = = - -
- + * * + + -
- + * # * + =
- + * * * + -
- - = = = - -
```

**C1** (n=63)
```
+ + + * + * +
* # # # * # *
+ # # # # # *
* # # # # # *
+ * * + + * +
```

**C2** (n=69)
```
= = + + + = -
= * # # # * -
= * # # # * =
= * # # * * -
- = + + + = -
```

**C3** (n=63)
```
: = + + * = :
: + * # # + :
: + # # # * :
: + # # # + :
: = + + + + :
```

**C4** (n=130)
```
- = = + + = -
- * # # # * -
- * # # # * -
- * # # # * -
- = = = + = -
```

**C5** (n=87)
```
: - = = = = -
- = * * * + -
- + * * * + -
- + * * * + -
- = = + + = -
```

**C6** (n=94)
```
. = * * * = .
. * # # % * .
. * % % % + .
. * % % % * .
. = + + + = .
```

**C7** (n=92)
```
- + + + + = -
- + * * * + -
- * * # # * -
- * * * * + -
- + + + + = -
```

**C8** (n=121)
```
: - = = - - :
: + * * * + -
: + * * * + -
- + * * + + :
- = = = - - :
```

**C9** (n=74)
```
- + + + + = -
- + + + + + -
- + * * * + -
- + * * * + -
- + + + + = -
```

**C10** (n=76)
```
. - + + + = .
. + # # # + :
. * # # # * :
. + # # # + :
. = + + + = .
```

**C11** (n=75)
```
: - = = = = :
: + # # # + :
: + # # # + :
: + * # # + :
: = + + + = :
```

## Representatives

**C0** — `poster_0188.jpg`, `poster_0437.jpg`, `poster_0222.jpg`, `poster_0593.jpg`, `poster_0053.jpg`, `poster_0710.jpg`, `poster_0461.jpg`, `poster_0478.jpg`

**C1** — `poster_0453.jpg`, `poster_0850.jpg`, `poster_0674.jpg`, `poster_0706.jpg`, `poster_0816.jpg`, `poster_0399.jpg`, `poster_0748.jpg`, `poster_0733.jpg`

**C2** — `poster_0483.jpg`, `poster_0877.jpg`, `poster_0166.jpg`, `poster_0888.jpg`, `poster_0636.jpg`, `poster_0799.jpg`, `poster_0824.jpg`, `poster_0886.webp`

**C3** — `poster_0127.jpg`, `poster_0941.jpg`, `poster_0372.jpg`, `poster_0583.jpg`, `poster_0967.jpg`, `poster_0087.jpg`, `poster_0334.jpg`, `poster_0346.jpg`

**C4** — `poster_0262.jpg`, `poster_0084.jpg`, `poster_0564.jpg`, `poster_0940.jpg`, `poster_0017.jpg`, `poster_0900.jpg`, `poster_0350.jpg`, `poster_0680.jpg`

**C5** — `poster_0149.jpg`, `poster_0693.jpg`, `poster_0703.jpg`, `poster_0873.jpg`, `poster_0095.jpg`, `poster_0518.jpg`, `poster_0861.jpg`, `poster_0027.jpg`

**C6** — `poster_0215.jpg`, `poster_0055.jpg`, `poster_0074.jpg`, `poster_0434.jpg`, `poster_0544.jpg`, `poster_0181.jpg`, `poster_0684.jpg`, `poster_0300.jpg`

**C7** — `poster_0250.jpg`, `poster_0923.jpg`, `poster_0134.jpg`, `poster_0891.jpg`, `poster_0198.jpg`, `poster_0153.jpg`, `poster_0610.jpg`, `poster_0009.jpg`

**C8** — `poster_0269.jpg`, `poster_0741.jpg`, `poster_0403.jpg`, `poster_0521.jpg`, `poster_0431.jpg`, `poster_0307.jpg`, `poster_0207.jpg`, `poster_0187.jpg`

**C9** — `poster_0077.jpg`, `poster_0968.jpg`, `poster_0288.jpg`, `poster_0512.jpg`, `poster_0942.jpg`, `poster_0625.jpg`, `poster_0210.jpg`, `poster_0528.jpg`

**C10** — `poster_1000.jpg`, `poster_0008.jpg`, `poster_0006.jpg`, `poster_0093.jpg`, `poster_0197.jpg`, `poster_0332.jpg`, `poster_0364.jpg`, `poster_0669.jpg`

**C11** — `poster_0018.jpg`, `poster_0375.jpg`, `poster_0558.jpg`, `poster_0742.jpg`, `poster_0648.jpg`, `poster_0883.jpg`, `poster_0447.jpg`, `poster_0075.jpg`
