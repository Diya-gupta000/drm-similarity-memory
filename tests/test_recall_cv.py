"""Week 11 coverage, leakage, pairing and regeneration guardrails."""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.stats import pearsonr, spearmanr

from eval import cross_validation as cv
from eval.bootstrap import paired_rmse_bootstrap
from eval.metrics import evaluate
from experiments import human_recall as runner
from models.global_matching import fit_calibration
from similarity.common import ROOT
from tools.correlate_similarity_spaces import ORDER


def test_held_out_outcome_inaccessible_to_fit(monkeypatch):
    scores = pd.DataFrame({'a': [1., 2., 4., 7.], 'b': [7., 4., 2., 1.]}, index=list('ABCD'))
    recall = pd.Series([.1, .3, .4, .8], index=scores.index)
    calls = []
    def checked_fit(x, y):
        space_index, held_out = divmod(len(calls), len(scores))
        mask = np.arange(len(scores)) != held_out
        np.testing.assert_array_equal(x, scores.iloc[mask, space_index])
        np.testing.assert_array_equal(y, recall.iloc[mask])
        calls.append((x.copy(), y.copy()))
        return fit_calibration(x, y)
    with monkeypatch.context() as patch:
        patch.setattr(cv, 'fit_calibration', checked_fit)
        first = cv.leave_one_list_out(scores, recall)
    assert len(calls) == 8
    for name in recall.index:
        changed = recall.copy()
        changed.loc[name] += 100
        other = cv.leave_one_list_out(scores, changed)
        cols = ['predicted_false_recall', 'intercept', 'slope']
        np.testing.assert_array_equal(first.loc[first.held_out_list == name, cols],
                                      other.loc[other.held_out_list == name, cols])


def test_metrics_against_known_values():
    y, p = np.array([0., 1., 3.]), np.array([1., 2., 0.])
    result = evaluate(y, p, p)
    assert result['rmse'] == pytest.approx(np.sqrt(11 / 3))
    assert result['mae'] == pytest.approx(5 / 3)
    assert result['pearson_r'] == pytest.approx(pearsonr(y, p).statistic)
    assert result['spearman_rho'] == pytest.approx(spearmanr(y, p).statistic)
    assert evaluate(y, [1, 1, 1], [1, 1, 1])['correlation_status'].startswith('undefined')


def test_paired_bootstrap_matches_manual_indices():
    y = np.array([0., 1., 2., 4.])
    p = np.array([[1., 2.], [3., 1.], [2., 3.], [1., 4.]])
    first = paired_rmse_bootstrap(y, p, ['a', 'b'], seed=71, bootstrap_n=123)
    second = paired_rmse_bootstrap(y, p, ['a', 'b'], seed=71, bootstrap_n=123)
    for a, b in zip(first, second):
        pd.testing.assert_frame_equal(a, b)
    indices = np.random.default_rng(71).integers(0, 4, size=(123, 4))
    samples = np.sqrt(((p - y[:, None]) ** 2)[indices].mean(axis=1))
    np.testing.assert_allclose(first[0][['ci_lower', 'ci_upper']],
                               np.quantile(samples, [.025, .975], axis=0).T)
    np.testing.assert_allclose(first[1][['ci_lower', 'ci_upper']].iloc[0],
                               np.quantile(samples[:, 0] - samples[:, 1], [.025, .975]))
    same = paired_rmse_bootstrap(y, np.column_stack([p[:, 0], p[:, 0]]), ['a', 'b'])
    assert (same[1][['rmse_difference', 'ci_lower', 'ci_upper']] == 0).all().all()


@pytest.fixture(scope='module')
def generated(tmp_path_factory):
    path = tmp_path_factory.mktemp('recall-cv')
    runner.run(path)
    return path


def test_complete_identical_support_and_derived_metrics(generated):
    folds = pd.read_csv(generated / 'fold_predictions.csv', float_precision='round_trip')
    support = pd.read_csv(generated / 'support.csv')
    lists = support.loc[support.included, 'list'].tolist()
    assert len(lists) == 51
    assert set(support.loc[~support.included, 'list']) == {'Army', 'Citizen', 'City', 'Rubber'}
    assert len(folds) == 255 and set(folds.space) == set(ORDER)
    cv.validate_predictions(folds, lists, ORDER)
    metrics = pd.read_csv(generated / 'metrics.csv', float_precision='round_trip')
    pd.testing.assert_frame_equal(runner.summarize(folds, lists), metrics)
    assert metrics.rank_by_rmse.tolist() == metrics.rmse.rank(method='min').astype(int).tolist()
    scores = pd.read_csv(generated / 'list_scores.csv').set_index('list')
    for row in folds.itertuples():
        assert row.raw_model_score == pytest.approx(scores.loc[row.held_out_list, row.space])
    changed = folds.copy()
    changed.loc[changed.space == 'bas', 'predicted_false_recall'] += 10
    changed.out_of_range = (changed.predicted_false_recall < 0) | (changed.predicted_false_recall > 1)
    assert runner.summarize(changed, lists).set_index('space').loc['bas', 'rank_by_rmse'] == 5


@pytest.mark.parametrize('corruption', ['missing', 'duplicate', 'nan', 'criterion', 'fold'])
def test_bad_fold_results_fail(generated, corruption):
    folds = pd.read_csv(generated / 'fold_predictions.csv')
    lists = sorted(folds.held_out_list.unique())
    if corruption == 'missing':
        folds = folds.iloc[1:]
    elif corruption == 'duplicate':
        folds.iloc[0] = folds.iloc[1]
    elif corruption == 'nan':
        folds.loc[0, 'predicted_false_recall'] = np.nan
    elif corruption == 'criterion':
        folds.loc[0, 'observed_false_recall'] += .1
    else:
        folds.loc[0, 'fold'] = 99
    with pytest.raises(ValueError):
        cv.validate_predictions(folds, lists, ORDER)


def test_rerun_input_boundary_and_frozen_data(monkeypatch, tmp_path, generated):
    def hashes():
        return {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in (ROOT / 'data').rglob('*') if p.is_file()}
    before = hashes()
    read = pd.read_csv
    seen = []
    def checked(path, *args, **kwargs):
        path = Path(path)
        if path == ROOT / 'data/v1.0/appendix_b.csv':
            assert set(kwargs['usecols']) <= {'critical_item', 'false_recall'}
            seen.append(path)
        if path == ROOT / 'data/criterion.csv':
            assert set(kwargs['usecols']) == {'list', 'false_recall_2001'}
            seen.append(path)
        if (ROOT / 'results') in path.parents:
            assert path == ROOT / 'results/single_space_baselines/primary_common_metrics.csv'
            assert (tmp_path / 'metrics.csv').exists()  # QC happens after CV.
            raise FileNotFoundError('Simulated unavailable historical result')
        return read(path, *args, **kwargs)
    # A stale output directory may exist, but none of its tables may be read.
    (tmp_path / 'fold_predictions.csv').write_text('corrupt stale output\n')
    original_note = runner.results_note
    def no_qc(*args):
        # Simulate absence of optional historical QC via Path.exists, not scientific data.
        exists = Path.exists
        def exists_without_qc(path):
            if path == ROOT / 'results/single_space_baselines/primary_common_metrics.csv':
                return False
            return exists(path)
        with monkeypatch.context() as patch:
            patch.setattr(Path, 'exists', exists_without_qc)
            return original_note(*args)
    with monkeypatch.context() as patch:
        patch.setattr(pd, 'read_csv', checked)
        patch.setattr(runner, 'results_note', no_qc)
        runner.run(tmp_path)
    assert seen and before == hashes()
    for name in ['fold_predictions', 'metrics', 'bootstrap_intervals',
                 'pairwise_rmse_differences', 'list_scores', 'support']:
        assert (tmp_path / f'{name}.csv').read_bytes() == (generated / f'{name}.csv').read_bytes()


def test_all_outputs_byte_deterministic(generated, tmp_path):
    runner.run(tmp_path)
    for path in generated.iterdir():
        assert path.read_bytes() == (tmp_path / path.name).read_bytes(), path.name


def test_zero_slope_folds_predict_training_mean(generated):
    folds = pd.read_csv(generated / 'fold_predictions.csv', float_precision='round_trip')
    for space in ORDER:
        block = folds[folds.space == space]
        for row in block[block.slope == 0].itertuples():
            training = block[block.held_out_list != row.held_out_list]
            assert row.predicted_false_recall == pytest.approx(training.observed_false_recall.mean())
            assert row.intercept == row.predicted_false_recall
