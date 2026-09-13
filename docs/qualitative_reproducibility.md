# Qualitative QC reproducibility contract

Two fresh runs in the same environment must remain byte-identical, and frozen
input SHA-256 checks remain exact. Against committed cross-platform CSVs, row
count, column names/order, row identifiers/order, text, booleans, integers and
missing-value locations must match exactly. Only explicitly enumerated derived
floating-point columns receive tolerance; no dtype inference relaxes counts.

Floating-point reduction/BLAS implementations can differ in their last bits.
The unchanged %.12g serializer can expose that difference at a rounding boundary.
Byte equality across platforms is therefore inappropriate for derived numeric
artifacts, while deterministic serialization within an environment is required.
No source, cache, representation, scientific behavior or frozen artifact changes.

The retained failing run (pytest-10) differed in exactly the nine cells below;
all other qualitative CSV cells matched. Decimal arithmetic on serialized strings
measured maximum absolute discrepancy **1e-12**, maximum relative discrepancy
**6.804168512773298993190374279e-12** (relative to committed magnitude).
Use **rtol=7e-12, atol=0**, the next one-significant-digit upper bound on the
measured maximum. This is a narrow empirical allowance, not a guarantee for
all platforms. Zero references remain exact; cancellation near zero may require
new evidence rather than automatically widening tolerance. Decimal comparison
avoids additional binary parsing error. The comparison is
abs(fresh - committed) <= 7e-12 * abs(committed).

Tests accept all nine observed changes, reject a 1e-6 perturbation and an 8e-12
relative perturbation, and reject structural, categorical and missingness changes.

| CSV line | Space / list / position | Column | Committed | Fresh | Absolute difference |
|---|---|---|---|---|---|
| 1200 | lsa / Justice / 14 | comparison_similarity | -6.43161194685e-05 | -6.43161194684e-05 | 1E-16 |
| 1492 | lsa / Spider / 6 | comparison_similarity | -3.26747705692e-05 | -3.26747705693e-05 | 1E-16 |
| 1606 | lsa / Whiskey / 15 | difference | 0.00611872300145 | 0.00611872300144 | 1E-14 |
| 1630 | lsa / Window / 9 | comparison_similarity | 0.0069085237449 | 0.00690852374491 | 1E-14 |
| 2240 | glove / Sleep / 4 | own_similarity | 0.361759120063 | 0.361759120064 | 1E-12 |
| 2381 | glove / Thief / 10 | difference | 0.00039937546639 | 0.000399375466389 | 1E-15 |
| 2762 | transformer / Foot / 1 | difference | 0.146968729261 | 0.146968729262 | 1E-12 |
| 2860 | transformer / King / 9 | difference | 0.000578740885464 | 0.000578740885463 | 1E-15 |
| 3214 | transformer / Trash / 3 | difference | -0.00840980444615 | -0.00840980444614 | 1E-14 |
