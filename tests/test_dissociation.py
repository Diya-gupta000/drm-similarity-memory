"""Canonical source discipline and deterministic, cautious presentation."""
import ast
import hashlib
import json
import shutil
from pathlib import Path

import numpy as np
import pytest

from similarity.common import ROOT
from tools import build_dissociation_figure as builder


@pytest.fixture(scope='module')
def generated(tmp_path_factory):
    destination = tmp_path_factory.mktemp('dissociation')
    table = builder.build(destination)
    return destination, table


def protected():
    return {str(p): builder.sha(p) for directory in ['data','models','similarity','eval','experiments',
                                                      'results/recall_cv','results/recognition_cv','results/task_d']
            for p in (ROOT/directory).rglob('*') if p.is_file() and '__pycache__' not in p.parts}


def test_all_ten_points_and_intervals_equal_sources(generated):
    _, table = generated
    assert len(table)==10 and (table.n_lists==51).all()
    assert not table.duplicated(['behavior','space']).any()
    for behavior in builder.BEHAVIORS:
        subset=table[table.behavior==behavior].set_index('space')
        assert subset.index.tolist()==list(builder.ORDER)
        directory=ROOT/'results'/(behavior+'_cv')
        metrics=builder.read(directory/'metrics.csv').set_index('space')
        intervals=builder.read(directory/'bootstrap_intervals.csv').set_index('space')
        for column in ['rmse','mae','pearson_r','spearman_rho','rank_by_rmse','zero_slope_fold_count']:
            np.testing.assert_array_equal(subset[column],metrics.loc[list(builder.ORDER),column])
        for column in ['ci_lower','ci_upper']:
            np.testing.assert_array_equal(subset[column],intervals.loc[list(builder.ORDER),column])


def test_plot_artists_use_all_source_values(monkeypatch,tmp_path,generated):
    from matplotlib.axes import Axes
    original=Axes.errorbar;seen=[]
    def checked(self,x,y,*args,**kwargs):
        seen.append((np.array(y),np.array(kwargs['yerr'])))
        return original(self,x,y,*args,**kwargs)
    monkeypatch.setattr(Axes,'errorbar',checked)
    _,table=generated
    builder.plot(table,tmp_path/'figure.png')
    assert len(seen)==2
    for (points,errors),behavior in zip(seen,builder.BEHAVIORS):
        t=table[table.behavior==behavior]
        np.testing.assert_array_equal(points,t.rmse)
        np.testing.assert_array_equal(errors,np.vstack([t.rmse-t.ci_lower,t.ci_upper-t.rmse]))
    assert builder.sha(tmp_path/'figure.png')==builder.sha(generated[0]/'figs/recall_vs_recognition.png')


def test_deterministic_outputs_and_protected_sources(tmp_path,generated):
    before=protected()
    builder.build(tmp_path)
    for name in ['figs/recall_vs_recognition.png','results/dissociation.md']:
        assert (tmp_path/name).read_bytes()==(generated[0]/name).read_bytes()
    assert before==protected()


def test_cautious_memo_and_actual_fork_sources(generated):
    destination,table=generated
    text=(destination/'results/dissociation.md').read_text()
    assert builder.CATEGORY=='suggestive / partial dissociation'
    assert 'Best-supported description: suggestive / partial dissociation' in text
    assert 'No explicit dated December-fork list' in text
    assert 'not justify a strong claim' in text and 'no formal representation-by-behavior interaction test' in text
    assert '50/51' in text and '51/51' in text and '9/10' in text
    assert 'CD_Raw' in text and 'no such experiment is implemented' in text
    assert 'robustness analysis has not been run' in text
    assert 'docs/project_plan.md' in text and 'notes/residuals.md' in text and 'TASK_D.md' in text
    for behavior,space in [('recall','bas'),('recognition','bas'),('recognition','transformer')]:
        r=table[(table.behavior==behavior)&(table.space==space)].iloc[0]
        for column in ['rmse','ci_lower','ci_upper']:
            assert f'{r[column]:.6f}' in text


def test_no_hard_coded_scientific_values(generated):
    values=set()
    for column in ['rmse','mae','pearson_r','spearman_rho','ci_lower','ci_upper']:
        values.update(float(v) for v in generated[1][column] if abs(v) not in (0,1))
    code=ast.parse((ROOT/'tools/build_dissociation_figure.py').read_text())
    for node in ast.walk(code):
        if isinstance(node,ast.Constant) and isinstance(node.value,float):
            assert node.value not in values


@pytest.mark.parametrize('corruption',['criterion','hash','pairwise'])
def test_source_corruption_rejected(tmp_path,corruption):
    for behavior in builder.BEHAVIORS:
        shutil.copytree(ROOT/'results'/(behavior+'_cv'),tmp_path/(behavior+'_cv'))
    directory=tmp_path/'recognition_cv'
    meta=json.loads((directory/'provenance.json').read_text())
    if corruption=='criterion':
        meta['criterion']='false_recognition_2001'
    else:
        frame=builder.read(directory/'pairwise_rmse_differences.csv')
        frame.loc[0,'ci_lower']+=.01
        frame.to_csv(directory/'pairwise_rmse_differences.csv',index=False,float_format='%.17g')
        if corruption=='pairwise':
            meta['output_hashes']['pairwise_rmse_differences.csv']=builder.sha(directory/'pairwise_rmse_differences.csv')
    (directory/'provenance.json').write_text(json.dumps(meta))
    with pytest.raises((ValueError,AssertionError)):
        builder.load_sources(tmp_path)
