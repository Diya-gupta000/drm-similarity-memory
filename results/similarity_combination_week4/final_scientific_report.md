# Combining similarity representations to predict DRM false memory

## Methods

### Design, data, and outcomes

This secondary analysis used previously published human false-memory outcomes;
no new participants were recruited or tested. The stimuli were the 55
Deese–Roediger–McDermott (DRM) lists transcribed in the repository's immutable
Roediger et al. (2001) release. Complete, outcome-independent support across the
prespecified representations retained 51 lists and excluded Army, Citizen,
City, and Rubber. The primary outcome was the recall-unconfounded critical-
distractor raw false-recognition rate (`CD_Raw`) from Chang et al. (2025). The
secondary outcome was the critical-lure false-recall rate from Roediger et al.
(2001). Both outcomes were analyzed on the same 51 lists.

### Similarity representations and fixed echo model

Four frozen representations supplied the combination inputs. BAS was the
published directional backward associative strength from each studied word to
its list's critical lure. LSA was cosine similarity in the pretrained
300-dimensional TASA latent semantic space. GloVe was cosine similarity in the
pretrained 300-dimensional `glove.6B.300d` static embedding space. DistilBERT
was cosine similarity between frozen 768-dimensional bare-word vectors from
`distilbert-base-uncased` revision
`12040accade4e8a0f71eabdb258fecc2e7e948be`; target subword vectors from the
final hidden layer were averaged, special tokens were excluded, and vectors
were L2-normalized. Representation caches and their metadata were fixed before
this combination analysis and checksum-verified.

For each representation and list, the model calculated the signed cubic echo

`E = sum(i = 1 to 15) similarity_i^3`,

using all 15 studied-word-to-critical-lure similarities. This echo definition
was fixed; no Week 4 calculation changed it.

### Calibration and leave-one-list-out predictions

Echo scores were calibrated separately for each representation and outcome
with an affine model containing an unrestricted intercept and a slope
constrained to be nonnegative. For each held-out list, the calibration used
only the other 50 lists. A negative unconstrained slope or constant training
echo would be replaced by slope zero and the training-outcome mean, although no
requested representation had a zero-slope fold for either outcome. Predictions
were not clipped. Repeating this procedure across all lists produced one
independently calibrated leave-one-list-out out-of-fold prediction per list,
representation, and outcome.

### Prespecified combinations and accuracy

The four pairs were fixed before hybrid results were generated: BAS +
DistilBERT, BAS + GloVe, DistilBERT + GloVe, and BAS + LSA. For list `l` and
outcome `o`, each hybrid was

`hybrid(l, o) = 0.5 × prediction_A(l, o) + 0.5 × prediction_B(l, o)`.

Thus, calibrated out-of-fold predictions—not raw similarities or echo
scores—were averaged. We did not fit a new calibration, optimize a weight,
select a pair from the outcomes, or remove a list. Root mean squared error
(RMSE) was the primary accuracy measure and mean absolute error (MAE) was
supplementary, each calculated over the 51 held-out list predictions.

### Paired bootstrap uncertainty

For each hybrid-versus-component contrast, uncertainty was quantified with a
paired nonparametric bootstrap over lists. Each of 10,000 resamples drew 51 list
indices with replacement using NumPy `default_rng` (PCG64), seed `20261029`.
Within a comparison, the observed outcome, hybrid prediction, and component
prediction remained aligned through a shared resampled-index vector. The
calibration models were not refit. Each contrast was defined as hybrid RMSE
minus component RMSE, so negative values favor the hybrid. Two-sided 95%
percentile intervals used the linear quantile method.

### Diagnostic error-complementarity analysis

Week 3 diagnostics defined signed error as prediction minus observed rate and
also recorded absolute and squared error for every list and model. For each
prespecified pair and outcome, we calculated the Pearson correlation of signed
errors, population covariance (denominator `N = 51`), the number of
opposite-direction errors, and whether averaging reduced squared error relative
to both components, one component, or neither. For the 50/50 average,

`MSE(hybrid) = [MSE(A) + MSE(B) + 2 mean(error_A × error_B)] / 4`.

These list-level analyses were diagnostic. They were not used to change the
primary comparisons, tune the model, or exclude influential observations.

## Results

### Predictive accuracy

Table 1 reports every individual and prespecified hybrid. For the primary
false-recognition outcome, BAS + DistilBERT had the lowest numerical RMSE
(0.105450), compared with 0.111430 for BAS and 0.111217 for DistilBERT. BAS +
GloVe also had a lower point RMSE than either of its components. DistilBERT +
GloVe had a slightly higher point RMSE than DistilBERT, and BAS + LSA had a
slightly higher point RMSE than BAS. These rankings are descriptive.

For the secondary false-recall outcome, BAS alone had the lowest RMSE
(0.152068) and MAE (0.129245) among all evaluated individual and hybrid models.
Each BAS-containing hybrid reduced point error relative to its weaker non-BAS
component but increased point error relative to BAS. DistilBERT + GloVe was
nearly unchanged relative to its two components.

**Table 1. Accuracy across 51 held-out DRM lists.** RMSE and MAE are in human
false-memory rate units.

| Outcome | Model | Type | RMSE | MAE |
| --- | --- | --- | ---: | ---: |
| Primary: 2025 false recognition (`CD_Raw`) | BAS | Individual | 0.111430 | 0.093756 |
| Primary: 2025 false recognition (`CD_Raw`) | DistilBERT | Individual | 0.111217 | 0.093373 |
| Primary: 2025 false recognition (`CD_Raw`) | GloVe | Individual | 0.117179 | 0.095562 |
| Primary: 2025 false recognition (`CD_Raw`) | LSA | Individual | 0.121583 | 0.103984 |
| Primary: 2025 false recognition (`CD_Raw`) | BAS + DistilBERT | Hybrid | 0.105450 | 0.087514 |
| Primary: 2025 false recognition (`CD_Raw`) | BAS + GloVe | Hybrid | 0.110382 | 0.092287 |
| Primary: 2025 false recognition (`CD_Raw`) | DistilBERT + GloVe | Hybrid | 0.111870 | 0.092316 |
| Primary: 2025 false recognition (`CD_Raw`) | BAS + LSA | Hybrid | 0.112481 | 0.094666 |
| Secondary: 2001 false recall | BAS | Individual | 0.152068 | 0.129245 |
| Secondary: 2001 false recall | DistilBERT | Individual | 0.192746 | 0.161473 |
| Secondary: 2001 false recall | GloVe | Individual | 0.191298 | 0.162486 |
| Secondary: 2001 false recall | LSA | Individual | 0.198166 | 0.165909 |
| Secondary: 2001 false recall | BAS + DistilBERT | Hybrid | 0.162179 | 0.138267 |
| Secondary: 2001 false recall | BAS + GloVe | Hybrid | 0.162009 | 0.138073 |
| Secondary: 2001 false recall | DistilBERT + GloVe | Hybrid | 0.191250 | 0.161481 |
| Secondary: 2001 false recall | BAS + LSA | Hybrid | 0.164741 | 0.139611 |

### Paired uncertainty

Table 2 retains all 16 planned hybrid-versus-component comparisons. For BAS +
DistilBERT recognition, the point differences were -0.005980 versus BAS and
-0.005767 versus DistilBERT; both 95% intervals included zero. Consequently,
the lowest numerical RMSE does not establish superiority over either
component. For recognition, only BAS + LSA versus LSA had an interval wholly
below zero. For recall, BAS + DistilBERT, BAS + GloVe, and BAS + LSA each had an
interval wholly below zero versus the weaker non-BAS component, but their
intervals versus BAS included zero. These unadjusted intervals should not be
interpreted as a comprehensive multiple-comparison testing procedure.

**Table 2. Paired bootstrap RMSE differences.** Difference = hybrid RMSE minus
component RMSE; negative values favor the hybrid. Each interval used 10,000
paired list resamples and seed `20261029`.

| Outcome | Hybrid | Component | Difference | 95% CI lower | 95% CI upper |
| --- | --- | --- | ---: | ---: | ---: |
| Primary recognition | BAS + DistilBERT | BAS | -0.005980 | -0.015172 | 0.002626 |
| Primary recognition | BAS + DistilBERT | DistilBERT | -0.005767 | -0.013633 | 0.002475 |
| Primary recognition | BAS + GloVe | BAS | -0.001048 | -0.008159 | 0.005658 |
| Primary recognition | BAS + GloVe | GloVe | -0.006797 | -0.013791 | 0.000043 |
| Primary recognition | DistilBERT + GloVe | DistilBERT | 0.000653 | -0.004837 | 0.006507 |
| Primary recognition | DistilBERT + GloVe | GloVe | -0.005309 | -0.010946 | 0.000129 |
| Primary recognition | BAS + LSA | BAS | 0.001050 | -0.005598 | 0.007301 |
| Primary recognition | BAS + LSA | LSA | -0.009102 | -0.016121 | -0.002230 |
| Secondary recall | BAS + DistilBERT | BAS | 0.010110 | -0.004893 | 0.025145 |
| Secondary recall | BAS + DistilBERT | DistilBERT | -0.030567 | -0.045740 | -0.014736 |
| Secondary recall | BAS + GloVe | BAS | 0.009940 | -0.003966 | 0.023511 |
| Secondary recall | BAS + GloVe | GloVe | -0.029289 | -0.044953 | -0.013980 |
| Secondary recall | DistilBERT + GloVe | DistilBERT | -0.001496 | -0.007611 | 0.004082 |
| Secondary recall | DistilBERT + GloVe | GloVe | -0.000048 | -0.005299 | 0.005847 |
| Secondary recall | BAS + LSA | BAS | 0.012672 | -0.003934 | 0.030267 |
| Secondary recall | BAS + LSA | LSA | -0.033426 | -0.050802 | -0.015705 |

### Error complementarity

BAS and DistilBERT recognition signed errors were positively correlated
(`r = 0.795`; exact value 0.794554), with population covariance 0.009847. They
had opposite signs for 8 of 51 lists. Their average had lower squared error than
both components for six lists: Cold, Cup, Doctor, Fruit, Sleep, and Whiskey. It
improved only on BAS for 22 lists and only on DistilBERT for 23 lists. Because a
50/50 prediction lies between its components, it cannot have a larger absolute
error than both components on the same observation; therefore, the absence of
a “worse than both” list is a geometric fact, not inferential evidence.

The numerical recognition gain was distributed across helpful and harmful
list-level contributions. The five largest positive reductions represented
54.6% of total positive squared-error reduction versus BAS and 50.1% versus
DistilBERT. The single largest contributions represented 15.3% and 18.4%,
respectively, and five lists were needed to reach half of the positive
reduction in each comparison. The result was therefore somewhat concentrated
but not driven by one list. No list was removed from the analysis.

Across all four pairs, recognition error correlations ranged from 0.795 to
0.919, while recall error correlations ranged from 0.766 to 0.984. Correlation
alone did not determine whether averaging improved RMSE: component bias, error
magnitude and variance, and the cross-error term also contributed.

## Discussion

Equal-weight averaging can reduce error when the component predictions make at
least partly complementary mistakes. If one model overpredicts a list while
the other underpredicts it, the average can move closer to the observed rate.
Even when errors usually move together, differences in their magnitude can
make the average less extreme and improve aggregate squared error. This is why
the high BAS–DistilBERT recognition error correlation did not eliminate a
numerical ensemble benefit. At the same time, high correlation limits the
available cancellation, and correlation by itself omits bias, variance, and
the scale of each model's errors.

The recall pattern illustrates the cost of averaging a strong predictor with a
weaker one. BAS had substantially lower recall RMSE than DistilBERT, GloVe, or
LSA. A fixed 50/50 average pulled predictions away from BAS often enough to
worsen point accuracy relative to BAS, even though it improved point accuracy
relative to the weaker component. DistilBERT + GloVe combined two similarly
performing, highly correlated recall predictors and changed RMSE very little.

False recall and false recognition are related but distinct measured outcomes,
collected in different studies and represented by different published rates.
The differing combination patterns indicate that the representations carry
predictive information with outcome-dependent usefulness. In this dataset,
the associative BAS signal was especially useful for recall, whereas BAS and
DistilBERT supplied enough nonidentical recognition prediction error for their
average to have the lowest point RMSE. These results concern prediction across
lists. They do not establish a biological memory mechanism, demonstrate that
the representations are psychologically equivalent, or prove that any hybrid
is generally superior.

### Limitations

The analysis contains only 51 published DRM lists. Leave-one-list-out training
sets overlap heavily, so fold predictions are not independent. Bootstrap
intervals resample the frozen out-of-fold predictions and do not refit the
calibration models, model participant-level variability, or include every
source of training uncertainty. Sixteen prespecified component contrasts are
reported without multiplicity adjustment. The design evaluated four fixed
pairs and cannot support conclusions about untested combinations or optimized
weights. Finally, there is no independently held-out external dataset, so the
observed ranking and error-complementarity pattern require external
replication.

## Presentation figures and captions

**Figure 1. Primary outcome: false-recognition RMSE.** Out-of-fold RMSE across
51 DRM lists for the four individual representations and four fixed 50/50
hybrids. Values are in false-recognition rate units and come from Chang et al.
(2025) `CD_Raw`. BAS + DistilBERT has the lowest point RMSE, but its paired
intervals versus BAS and DistilBERT include zero. Source:
`results/similarity_combination_week2/performance.csv`.

**Figure 2. Secondary outcome: false-recall RMSE.** Out-of-fold RMSE across 51
DRM lists using Roediger et al. (2001) false-recall rates. BAS has the lowest
point RMSE; BAS-containing averages dilute that advantage while improving on
their weaker component. Units are false-recall rate. Source:
`results/similarity_combination_week2/performance.csv`.

**Figure 3. BAS versus DistilBERT signed recognition errors.** Each point is one
DRM list. Axes show prediction minus observed `CD_Raw` rate; zero denotes exact
prediction. Colors identify whether the 50/50 average reduces squared error
relative to both components or only one. The relationship is diagnostic
(`r = 0.795`) and not an independent significance test. Source:
`results/similarity_combination_week3/bas_distilbert_recognition_lists.csv`.

**Figure 4. Whiskey-list illustration of averaging.** The observed recognition
rate was 0.6320; frozen held-out predictions were 0.5457 for BAS, 0.7275 for
DistilBERT, and 0.6366 for their 50/50 average. Absolute errors were 0.0864,
0.0954, and 0.0045. Whiskey was selected only to illustrate opposite-direction
component errors; it is one of eight such lists and one of six improved versus
both components. It is not representative evidence and was not used to change
the full 51-list analysis. Source:
`results/similarity_combination_week3/bas_distilbert_recognition_lists.csv`.
