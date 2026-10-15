"""Recognition criterion boundaries and reuse of the validated Week 11 design."""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.stats import pearsonr, spearmanr

from eval import cross_validation as cv
from eval.bootstrap import paired_rmse_bootstrap
from experiments import human_recognition as runner
from models.global_matching import fit_calibration
from similarity.common import ROOT, normalize_word
from tools.correlate_similarity_spaces import ORDER


@pytest.fixture(scope='module')
def generated(tmp_path_factory):
    path = tmp_path_factory.mktemp('recognition-cv')
    runner.run(path)
    return path


def test_exact_criterion_and_alignment():
    actual = runner.load_recognition()
    source = pd.read_csv(ROOT / 'data/criterion/chang_2025.csv', dtype=str)
    expected = source.set_index('critical_item').false_recognition_raw.astype(float).sort_index()
    assert len(actual) == 55 and actual.index.is_unique
    np.testing.assert_array_equal(actual.to_numpy(), expected.to_numpy())
    assert actual.index.tolist() == expected.index.tolist()
    assert not np.array_equal(actual.to_numpy(), source.set_index('critical_item')
                              .false_recognition_bias_corrected.astype(float).sort_index())


@pytest.mark.parametrize('corruption', ['2001', 'bias_corrected', 'rounded', 'duplicate', 'missing', 'unknown', 'nan', 'range'])
def test_wrong_primary_criterion_fails(monkeypatch, corruption):
    read = pd.read_csv
    def corrupt(path, *args, **kwargs):
        data = read(path, *args, **kwargs)
        if Path(path) == ROOT / 'data/criterion.csv':
            if corruption == '2001':
                data['false_recognition_2025'] = read(path, dtype=str).false_recognition_2001
            elif corruption == 'bias_corrected':
                source = read(ROOT / 'data/criterion/chang_2025.csv', dtype=str)
                data['false_recognition_2025'] = data['list'].map(
                    source.set_index('critical_item').false_recognition_bias_corrected)
            elif corruption == 'rounded':
                data.loc[0, 'false_recognition_2025'] = str(round(float(data.loc[0, 'false_recognition_2025']), 2))
            elif corruption == 'duplicate':
                data.loc[0, 'list'] = data.loc[1, 'list']
            elif corruption == 'missing':
                data = data.iloc[1:]
            elif corruption == 'unknown':
                data.loc[0, 'list'] = 'unknown'
            else:
                data.loc[0, 'false_recognition_2025'] = 'nan' if corruption == 'nan' else '1.1'
        return data
    monkeypatch.setattr(pd, 'read_csv', corrupt)
    with pytest.raises(ValueError):
        runner.load_recognition()


def test_shared_support_folds_and_independent_metrics(generated):
    folds = pd.read_csv(generated / 'fold_predictions.csv', float_precision='round_trip')
    support = pd.read_csv(generated / 'support.csv')
    lists = support.loc[support.included, 'list'].tolist()
    assert len(lists) == 51 and len(folds) == 255
    assert set(support.loc[~support.included, 'list']) == {'Army', 'Citizen', 'City', 'Rubber'}
    cv.validate_predictions(folds, lists, ORDER, outcome=runner.OUTCOME)
    recall_support = pd.read_csv(ROOT / 'results/recall_cv/support.csv')
    pd.testing.assert_frame_equal(support, recall_support)
    scores = pd.read_csv(generated / 'list_scores.csv', float_precision='round_trip')
    pd.testing.assert_frame_equal(scores, pd.read_csv(ROOT / 'results/recall_cv/list_scores.csv', float_precision='round_trip'))
    criterion = runner.load_recognition()
    metrics = pd.read_csv(generated / 'metrics.csv', float_precision='round_trip').set_index('space')
    for space in ORDER:
        block = folds[folds.space == space].sort_values('held_out_list')
        assert block.fold.tolist() == list(range(1, 52))
        assert (block.training_count == 50).all()
        y = block.observed_false_recognition.to_numpy()
        p = block.predicted_false_recognition.to_numpy()
        np.testing.assert_array_equal(y, [criterion.loc[normalize_word(k)] for k in lists])
        m = metrics.loc[space]
        assert m.rmse == pytest.approx(np.sqrt(np.mean((p-y)**2)))
        assert m.mae == pytest.approx(np.mean(np.abs(p-y)))
        assert m.pearson_r == pytest.approx(pearsonr(p,y).statistic)
        assert m.spearman_rho == pytest.approx(spearmanr(p,y).statistic)
        for row in block.itertuples():
            assert row.predicted_false_recognition == pytest.approx(row.intercept + row.slope * row.raw_model_score)
            if row.slope == 0:
                assert row.intercept == pytest.approx(block.loc[block.held_out_list != row.held_out_list, 'observed_false_recognition'].mean())
    assert metrics.rank_by_rmse.tolist() == metrics.rmse.rank(method='min').astype(int).tolist()


def test_recognition_training_only_and_held_out_perturbation(monkeypatch):
    scores = pd.DataFrame({'a':[1.,2.,4.,7.], 'b':[7.,4.,2.,1.]}, index=list('ABCD'))
    outcomes = pd.Series([.1,.3,.4,.8], index=scores.index)
    calls = []
    def checked_fit(x,y):
        space, held = divmod(len(calls), len(scores))
        train = np.arange(len(scores)) != held
        np.testing.assert_array_equal(x, scores.iloc[train, space])
        np.testing.assert_array_equal(y, outcomes.iloc[train])
        calls.append(1)
        return fit_calibration(x,y)
    with monkeypatch.context() as patch:
        patch.setattr(cv, 'fit_calibration', checked_fit)
        original = cv.leave_one_list_out(scores, outcomes, outcome=runner.OUTCOME)
    assert len(calls)==8
    for name in outcomes.index:
        changed = outcomes.copy(); changed.loc[name] += 100
        other = cv.leave_one_list_out(scores, changed, outcome=runner.OUTCOME)
        cols=['predicted_false_recognition','intercept','slope']
        np.testing.assert_array_equal(original.loc[original.held_out_list==name,cols],
                                      other.loc[other.held_out_list==name,cols])


def test_recognition_seed_and_paired_bootstrap_against_manual_indices(generated):
    folds = pd.read_csv(generated / 'fold_predictions.csv', float_precision='round_trip')
    wide = folds.pivot(index='held_out_list',columns='space',values='predicted_false_recognition')[list(ORDER)]
    y = folds[folds.space=='bas'].sort_values('held_out_list').observed_false_recognition.to_numpy()
    indices = np.random.default_rng(12001).integers(0,51,size=(10000,51))
    samples = np.sqrt(((wide.to_numpy()-y[:,None])**2)[indices].mean(axis=1))
    intervals = pd.read_csv(generated/'bootstrap_intervals.csv',float_precision='round_trip')
    assert (intervals.seed==12001).all() and (intervals.bootstrap_n==10000).all()
    assert (intervals.confidence_level==.95).all()
    np.testing.assert_allclose(intervals[['ci_lower','ci_upper']],np.quantile(samples,[.025,.975],axis=0,method='linear').T,rtol=0,atol=1e-15)
    differences = pd.read_csv(generated/'pairwise_rmse_differences.csv',float_precision='round_trip')
    assert len(differences)==10
    for row in differences.itertuples():
        i,j=ORDER.index(row.space_a),ORDER.index(row.space_b)
        np.testing.assert_allclose([row.ci_lower,row.ci_upper],np.quantile(samples[:,i]-samples[:,j],[.025,.975]),rtol=0,atol=1e-15)
    same = paired_rmse_bootstrap(y,np.column_stack([wide.iloc[:,0],wide.iloc[:,0]]),['a','b'],seed=runner.SEED)
    assert (same[1][['rmse_difference','ci_lower','ci_upper']]==0).all().all()


def test_read_boundary_stale_outputs_and_frozen_data(monkeypatch,tmp_path,generated):
    protected = [p for d in ['data','models','similarity','results/recall_cv'] for p in (ROOT/d).rglob('*') if p.is_file()]
    before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
    read=pd.read_csv;seen=set()
    allowed={
        ROOT/'data/criterion.csv': {'list','false_recognition_2025'},
        ROOT/'data/criterion/chang_2025.csv': {'critical_item','false_recognition_raw'},
        ROOT/'data/v1.0/appendix_b.csv': {'critical_item'},
    }
    def checked(path,*args,**kwargs):
        path=Path(path)
        assert ROOT/'results' not in path.parents, 'Results must not control recognition'
        if path in allowed:
            assert set(kwargs['usecols'])==allowed[path]
            seen.add(path)
        return read(path,*args,**kwargs)
    for name in ['fold_predictions.csv','metrics.csv','bootstrap_intervals.csv','provenance.json']:
        (tmp_path/name).write_text('corrupt stale output\n')
    with monkeypatch.context() as patch:
        patch.setattr(pd,'read_csv',checked)
        runner.run(tmp_path)
    assert seen==set(allowed)
    assert before=={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
    for p in generated.iterdir():
        assert p.read_bytes()==(tmp_path/p.name).read_bytes(),p.name


def test_all_artifacts_byte_deterministic(generated,tmp_path):
    runner.run(tmp_path)
    for p in generated.iterdir():
        assert p.read_bytes()==(tmp_path/p.name).read_bytes(),p.name
    provenance=json.loads((tmp_path/'provenance.json').read_text())
    for name,h in provenance['output_hashes'].items():
        assert hashlib.sha256((tmp_path/name).read_bytes()).hexdigest()==h


@pytest.mark.parametrize('path',['data','results/recall_cv','results/bas_echo','results/single_space_baselines'])
def test_protected_outputs_rejected(path):
    with pytest.raises(ValueError):
        runner.run(ROOT/path)
