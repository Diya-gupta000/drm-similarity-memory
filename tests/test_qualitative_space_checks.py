"""Sanity-check design invariants, independently of the observed hypothesis."""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from similarity import UnscorablePairError
from similarity.common import ROOT, DEFAULT_APPENDIX_A, DEFAULT_APPENDIX_B
from tools.correlate_similarity_spaces import load_pairs, load_spaces
from tools.qualitative_space_checks import SEMANTIC, run, semantic_checks, score
from tools.qc_phonological_space import select_probes


class Directed:
    def similarity(self, word, lure):
        values = {('word', 'own'): .2, ('word', 'other'): .6,
                  ('second', 'own'): .0, ('second', 'other'): .4}
        if (word, lure) not in values:
            raise UnscorablePairError('missing direction')
        return values[word, lure]


def fixture_pairs():
    return pd.DataFrame([['Own', 1, 'word', 'own'], ['Other', 1, 'second', 'other']],
                        columns=['list', 'position', 'study_word', 'critical_lure'])


def test_correct_lure_direction_and_no_self_comparison():
    result = semantic_checks(fixture_pairs(), dict.fromkeys(SEMANTIC, Directed()))
    for _, g in result.groupby('space'):
        assert g.own_similarity.tolist() == [.2, .4]
        assert g.comparison_similarity.tolist() == [.6, 0.]
        assert g.strongest_other_lure.tolist() == ['other', 'own']
        assert g.passes_expected_direction.tolist() == [False, True]


def test_missing_panels_are_not_imputed_or_partially_averaged():
    class Missing(Directed):
        def similarity(self, word, lure):
            if lure == 'other':
                raise UnscorablePairError('not cached')
            return super().similarity(word, lure)
    rows = semantic_checks(fixture_pairs(), dict.fromkeys(SEMANTIC, Missing()))
    assert set(rows.status) == {'own_unavailable', 'comparison_incomplete'}
    assert rows.difference.isna().all()
    assert rows.passes_expected_direction.isna().all()
    assert rows[rows.study_word == 'word'].comparison_similarity.isna().all()


@pytest.mark.parametrize('bad', [True, '0.5', np.nan, np.inf, None])
def test_invalid_scores_fail(bad):
    class Bad:
        def similarity(self, a, b):
            return bad
    with pytest.raises(ValueError):
        score(Bad(), 'word', 'lure')


def test_outcomes_are_not_requested_or_needed(tmp_path, monkeypatch):
    a = pd.read_csv(DEFAULT_APPENDIX_A, usecols=['list', 'position', 'word'])
    b = pd.read_csv(DEFAULT_APPENDIX_B, usecols=['critical_item'])
    a.to_csv(tmp_path / 'a.csv', index=False)
    b.to_csv(tmp_path / 'b.csv', index=False)
    expected = load_pairs()
    original = pd.read_csv
    calls = []
    def guarded(path, *args, **kwargs):
        calls.append(kwargs.get('usecols'))
        return original(path, *args, **kwargs)
    monkeypatch.setattr(pd, 'read_csv', guarded)
    pd.testing.assert_frame_equal(load_pairs(tmp_path / 'a.csv', tmp_path / 'b.csv'), expected)
    assert calls == [['list', 'position', 'word'], ['critical_item']]


def test_reproducible_artifacts_and_frozen_inputs(tmp_path):
    sources = [p for directory in ['v1.0', 'bas', 'lsa', 'embeddings', 'transformer']
               for p in (ROOT / 'data' / directory).glob('*') if p.is_file()]
    sources += [ROOT / 'data/phonemes.csv', ROOT / 'data/qc/phonological_neighbors.md']
    def hashes():
        return {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    before = hashes()
    outputs = run(tmp_path / 'first')
    run(tmp_path / 'second')
    assert hashes() == before
    for name in outputs:
        first = (tmp_path / 'first' / f'{name}.csv').read_bytes()
        assert first == (tmp_path / 'second' / f'{name}.csv').read_bytes()
        assert first == (ROOT / 'data/qc/qualitative' / f'{name}.csv').read_bytes()
    rows = outputs['rows']
    assert rows[rows.space == 'bas'].status.ne('eligible').all()
    assert rows[rows.status == 'eligible'].comparison_count.eq(54).all()
    assert len(rows) == 4 * 825
    phones = outputs['phonological']
    space = load_spaces()['phonological']
    assert tuple(phones.probe.drop_duplicates()) == select_probes(space) == (
        'feline', 'do', 'milk', 'emotion', 'water', 'sour', 'frame', 'obey', 'fur', 'refuse')
    for row in phones.itertuples():
        assert tuple(row.probe_phonemes.split()) == space.phonemes(row.probe)
        assert not any(char.isdigit() for char in row.probe_phonemes)
        assert row.similarity == space.similarity(row.probe, row.neighbor)
    assert outputs['contrasts'].selection.value_counts().to_dict() == {
        'semantic_over_sound': 3, 'sound_over_semantic': 3}
