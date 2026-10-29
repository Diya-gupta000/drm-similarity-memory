# Similarity-combination research summary

## Abstract

We tested whether fixed equal-weight combinations of similarity models improve
prediction of false memory across 51 Deese–Roediger–McDermott lists. Existing
published human outcomes were used: Chang et al. (2025) false recognition
(`CD_Raw`) as the primary outcome and Roediger et al. (2001) false recall as the
secondary outcome. BAS, DistilBERT, GloVe, and LSA predictions were generated
with a fixed signed cubic echo model, nonnegative-slope calibration, and
leave-one-list-out cross-validation. Four prespecified pairs were averaged
50/50 without refitting or weight tuning. For recognition, BAS + DistilBERT had
the lowest numerical RMSE (0.105450), compared with BAS (0.111430) and
DistilBERT (0.111217). However, paired 95% bootstrap intervals for both
hybrid-versus-component differences included zero, so the numerical reduction
did not establish superiority. BAS remained the strongest false-recall
predictor (RMSE 0.152068), and averaging BAS with weaker recall predictors
increased point error relative to BAS. BAS and DistilBERT recognition signed
errors were strongly correlated (`r = 0.795`) but had opposite directions on
eight lists; their average improved squared error relative to both components
on six lists. The five largest helpful contributions accounted for about half
of positive squared-error reduction, indicating a somewhat concentrated but
not single-list-driven result. Fixed averaging can exploit partially
complementary errors, but its benefit depends on component error magnitudes,
bias, variance, and covariance, not correlation alone. External replication is
needed.

## Hypothesis versus findings

**Hypothesis.** Averaging calibrated predictions from representations that
capture different similarity information would reduce held-out prediction
error when their list-level errors were sufficiently complementary.

**Findings.** The prediction was partly supported descriptively for the primary
recognition outcome: BAS + DistilBERT had the lowest point RMSE, and its average
improved on both components for six lists. The paired intervals against both
components included zero, so the result was not statistically established.
For recall, BAS was clearly the strongest point predictor among the evaluated
models, and equal weighting with weaker models diluted its accuracy.

## Defensible conclusions

1. BAS + DistilBERT produced the lowest numerical recognition RMSE among the
   eight evaluated individual and hybrid models, but its improvement over each
   component remains uncertain.
2. BAS was the strongest evaluated false-recall predictor; fixed 50/50 BAS
   hybrids had higher point RMSE than BAS alone.
3. High error correlation does not preclude a numerical averaging benefit when
   component error directions or magnitudes differ on some lists.
4. Recognition gains were spread across multiple lists, although a small group
   contributed disproportionately to the positive squared-error reduction.
5. The results support outcome-specific predictive complementarity, not a
   biological mechanism or general proof that hybrid models are superior.

## Limitations

Only 51 DRM lists were available, and the leave-one-list-out training sets
overlap substantially. The bootstrap conditions on frozen out-of-fold
predictions rather than refitting calibration models and does not represent
participant-level uncertainty. Sixteen planned component comparisons are
unadjusted for multiplicity. Only four prespecified equal-weight pairs were
tested, and there was no external held-out dataset. List-level patterns and the
selected Whiskey illustration are diagnostic, not confirmatory.

## Explanation for science-fair judges

Each model made a prediction for how often people would falsely remember a
missing “theme” word from each word list. We asked whether averaging two models
would make a better prediction. The BAS and DistilBERT average had the smallest
recognition error overall because their mistakes were not identical: on some
lists, one predicted too high while the other predicted too low. But the
uncertainty range still included no difference from either model alone, so we
cannot say the average is proven better. For recall, BAS was already much more
accurate, so averaging it with weaker models usually pulled the prediction away
from the better answer. The lesson is that combining models helps only when the
second model adds useful, complementary information—not simply because two
models are available.
