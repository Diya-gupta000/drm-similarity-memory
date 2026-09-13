import numpy as np
import pandas as pd
import pytest
from models.global_matching import summed_activation, fit_calibration
from eval.metrics import evaluate
from similarity.published_bas import PublishedBASSpace
from similarity.common import UnscorablePairError
from tools.correlate_similarity_spaces import load_pairs, load_spaces, score_pairs, ORDER
from experiments.single_space_baselines import complete_support, run


def test_sum_native():
    assert summed_activation(range(-7,8)) == 0
    assert summed_activation([.2]*15) == pytest.approx(3)
    for bad in [[1]*14,[np.nan]*15]:
        with pytest.raises(ValueError): summed_activation(bad)


def test_calibration():
    fit=fit_calibration([0,1,2],[1,3,5])
    assert (fit.intercept,fit.slope)==(1,2)
    assert fit.predict([3])[0]==7  # No clipping, including extrapolation.
    fit=fit_calibration([0,1,2],[3,2,1])
    assert (fit.intercept,fit.slope)==(2,0)
    assert fit_calibration([1,1],[2,4]).intercept==3
    assert fit_calibration([1,1],[2,4]).slope==0


def test_metrics():
    m=evaluate([1,2,3],[2,2,1],[3,2,1])
    assert m['rmse']==pytest.approx(np.sqrt(5/3))
    assert m['mae']==1
    assert m['pearson_r']==pytest.approx(-1)
    assert m['spearman_rho']==pytest.approx(-1)
    assert evaluate([1,2],[1,2],[1,1])['pearson_r'] is None


def test_sources_support_and_direction(tmp_path):
    spaces=load_spaces(); spaces['bas']=PublishedBASSpace()
    pairs=load_pairs(); table=score_pairs(pairs,spaces)
    assert table.bas.notna().sum()==825
    assert spaces['bas'].similarity('enrage','Anger')==.378
    with pytest.raises(UnscorablePairError): spaces['bas'].similarity('Anger','enrage')
    support=complete_support(table)
    assert support.sum().tolist()==[55,52,52,55,51]
    assert sorted(support.index[~support.all(axis=1)])==['Army','Citizen','City','Rubber']
    changed=table.copy(); changed.loc[changed['list']=='Bread','bas']=np.nan
    assert complete_support(changed).all(axis=1).sum()==50
    for name in ORDER:
        for key, group in table.groupby('list'):
            if support.loc[key,name]:
                assert summed_activation(group[name])==pytest.approx(sum(group[name]))
    # BAS construction needs no behavioral columns, and ignores added outcomes.
    a=pd.read_csv('data/v1.0/appendix_a.csv'); a['false_recall']=999
    a.to_csv(tmp_path/'a.csv',index=False)
    assert PublishedBASSpace(tmp_path/'a.csv').scores==spaces['bas'].scores


def test_reproducibility_and_separate_outcomes(tmp_path):
    a=tmp_path/'first'; b=tmp_path/'second'
    run(a); run(b)
    assert {p.name:p.read_bytes() for p in a.iterdir()}=={p.name:p.read_bytes() for p in b.iterdir()}
    records=pd.read_csv(a/'list_predictions.csv', float_precision='round_trip')
    truth=pd.read_csv('data/v1.0/appendix_b.csv').set_index('critical_item')
    assert len(records)==1100
    for row in records.itertuples():
        assert row.observed==truth.loc[row.list.casefold(),row.outcome]
    metrics=pd.read_csv(a/'primary_common_metrics.csv')
    assert len(metrics)==10 and set(metrics.n_lists)=={51}
