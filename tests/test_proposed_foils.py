"""Test matching correctness and the actual proposed scientific constraints."""
import csv
import json
from pathlib import Path

import numpy as np

from tools.propose_week6_foils import select, normalize

OUT=Path(__file__).resolve().parents[1]/'data/qc/week6_2026-10-19'


def test_matching_avoids_greedy_dead_end():
    options={'a':['one','two'],'b':['one']}
    assert select(options)=={'a':'two','b':'one'}
    assert select(options)==select(dict(reversed(list(options.items()))))


def test_matching_reports_maximum_when_complete_is_impossible():
    assert len(select({'a':['one'],'b':['one'],'c':[]}))==1


def test_actual_proposals_satisfy_screening_and_exclusions():
    rows=list(csv.DictReader((OUT/'inventory_and_proposed_foils.csv').open()))
    generation=json.loads((OUT/'foil_generation.json').read_text())
    cache=np.load(OUT/'proposed_foil_vectors.npz',allow_pickle=False)
    vectors=dict(zip(cache['tokens'],cache['vectors']))
    forbidden=set()
    for filename,col in [('appendix_a.csv','word'),('appendix_b.csv','critical_item')]:
        for row in csv.DictReader((OUT.parents[1]/'v1.0'/filename).open()):
            forbidden.add(normalize(row[col]))
    foils=[r['proposed_foil'] for r in rows if r['proposed_foil']]
    assert len(foils)==len(set(foils))==generation['assigned']
    assert set(foils).isdisjoint(forbidden)
    for row in rows:
        assert row['status']=='PROPOSED' and row['approval_status']=='NOT APPROVED'
        foil=row['proposed_foil']
        if not foil:
            assert row['list'] in generation['unassigned']
            continue
        assert abs(len(foil)-len(row['critical_lure']))<=1
        assert abs(float(row['foil_frequency'])-float(row['lure_frequency']))<=0.500001
        refs=[row['critical_lure']]+row['studied_words_in_order'].split(' | ')
        cosines=np.array([vectors[normalize(w)]@vectors[foil] for w in refs])
        assert cosines.max()<=0.20 and cosines.mean()<=0.10
        assert np.isclose(cosines.max(),float(row['max_cosine']))
        assert np.isclose(cosines.mean(),float(row['mean_cosine']))
