"""Explicit-record BAS audit: direction, missingness, provenance, no fitting."""
from decimal import Decimal
from pathlib import Path
import hashlib
import json

import pandas as pd
import pytest

from tools.bas_crosscheck import UsfPair
from tools.audit_bas_qualitative import audit, verified_raw


def pair(a,b,value):
    return UsfPair(a,b,value,Decimal(value),Path('Cue_Target_Pairs.test'),10)


def stimuli():
    return pd.DataFrame([['A',1,'word','a'],['B',1,'second','b'],['C',1,'absent','c']],
                        columns=['list','position','study_word','critical_lure'])


def test_explicit_direction_and_available_mean():
    raw={('word','a'):pair('word','a','.2'),('word','b'):pair('word','b','.6'),
         ('a','word'):pair('a','word','.9'),('second','b'):pair('second','b','.8')}
    rows,s=audit(stimuli(),raw)
    assert rows.iloc[0].own_fsg==.2  # FSG in the requested direction, not reverse .9.
    assert rows.iloc[0].reported_other_mean==.6  # Missing c must not become zero.
    assert rows.iloc[0].difference==pytest.approx(-.4)
    assert s['conditional']['eligible']==1
    assert s['conditional']['negative']==1
    assert s['own_explicit']==2
    assert s['rows_with_any_other']==1
    assert s['rows_with_complete_other']==0
    assert s['explicit_directed_occurrences']==3
    assert s['requested_directed_occurrences']==9
    assert rows.iloc[1].status=='no_reported_other'
    assert rows.iloc[2].status=='own_unreported'
    assert pd.isna(rows.iloc[2].own_fsg)


def test_recorded_zero_is_distinct_from_absence_and_ties_retained():
    raw={('word','a'):pair('word','a','0'),('word','b'):pair('word','b','0')}
    rows,s=audit(stimuli(),raw)
    assert s['conditional']['eligible']==1
    assert s['conditional']['ties']==1
    assert rows.iloc[0].own_explicit
    assert not rows.iloc[0].passes_expected_direction
    assert pd.isna(rows.iloc[1].passes_expected_direction)


def test_determinism_outcome_independence_and_empty_support():
    frame=stimuli()
    raw={('a','word'):pair('a','word','.7')}  # Reverse alone supplies no requested score.
    rows,s=audit(frame,raw)
    frame['false_recall']=[1,0,1]
    frame['false_recognition']=['unused']*3
    other,t=audit(frame,dict(reversed(list(raw.items()))))
    pd.testing.assert_frame_equal(rows,other)
    assert s==t
    assert s['conditional']['eligible']==0
    assert s['conditional']['own_mean'] is None
    json.dumps(s,allow_nan=False)


def test_duplicate_occurrences_are_separate_from_unique_pairs():
    frame=stimuli()
    frame=pd.concat([frame,frame.iloc[:1]],ignore_index=True)
    _,s=audit(frame,{('word','a'):pair('word','a','.2')})
    assert s['own_explicit']==2
    assert s['explicit_directed_occurrences']==2
    assert s['unique_explicit_pairs']==1


@pytest.mark.parametrize('fault',['missing','extra','changed'])
def test_raw_provenance_gate(tmp_path,monkeypatch,fault):
    import tools.audit_bas_qualitative as module
    meta=tmp_path/'data/bas';meta.mkdir(parents=True)
    raw=tmp_path/'raw';raw.mkdir()
    data=b'CUE,TARGET,FSG\nword,a,.2\n'
    f=raw/'Cue_Target_Pairs.test';f.write_bytes(data)
    (meta/'metadata.json').write_text(json.dumps({'source_data':{'data/raw/usf/Cue_Target_Pairs.test':hashlib.sha256(data).hexdigest()}}))
    monkeypatch.setattr(module,'ROOT',tmp_path)
    assert ('word','a') in verified_raw(raw)[0]
    if fault=='missing': f.unlink()
    elif fault=='extra': (raw/'Cue_Target_Pairs.extra').write_bytes(data)
    else: f.write_bytes(data+b'changed')
    with pytest.raises(ValueError): verified_raw(raw)
