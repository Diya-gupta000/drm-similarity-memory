"""Sanity-check design invariants, independently of the observed hypothesis."""
import csv
from decimal import Decimal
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


# Measured cross-platform serialized drift: max relative 6.8041685127733e-12.
# Tight round-up, no absolute floor. See docs/qualitative_reproducibility.md.
QC_RTOL = Decimal('7e-12')
QC_ATOL = Decimal('0')
SUMMARY_FLOATS = {'own_mean', 'own_median', 'unrelated_mean', 'unrelated_median',
                  'difference_mean', 'difference_median', 'proportion_expected'}
FLOAT_COLUMNS = {
    'rows': {'own_similarity', 'comparison_similarity', 'difference',
             'strongest_other_similarity'},
    'summary': SUMMARY_FLOATS,
    'lists': SUMMARY_FLOATS,
    'phonological': {'similarity', 'strongest_associate_similarity'},
    'contrasts': {'bas', 'lsa', 'glove', 'transformer', 'phonological', 'contrast'},
}


def assert_frozen_qc_matches(actual_path, expected_path, artifact):
    """Compare ordered CSV structure exactly; tolerate only declared float fields.

    Decimal parses serialized values without introducing binary parser error.
    Missing values, counts, booleans, identifiers and text remain exact strings.
    """
    with actual_path.open(newline='') as stream:
        actual = list(csv.reader(stream))
    with expected_path.open(newline='') as stream:
        expected = list(csv.reader(stream))
    assert actual and expected
    assert actual[0] == expected[0], 'Column names/order changed'
    assert len(actual) == len(expected), 'Row count changed'
    assert FLOAT_COLUMNS[artifact].issubset(expected[0])
    for line, (fresh, frozen) in enumerate(zip(actual[1:], expected[1:]), 2):
        assert len(fresh) == len(frozen) == len(expected[0]), f'Malformed row {line}'
        for column, value, reference in zip(expected[0], fresh, frozen):
            context = f'{artifact}.csv:{line} {column}: {value!r} vs {reference!r}'
            if column not in FLOAT_COLUMNS[artifact] or value in ('', 'NA') or reference in ('', 'NA'):
                assert value == reference, context
            else:
                a, b = Decimal(value), Decimal(reference)
                assert a.is_finite() and b.is_finite(), context
                assert abs(a-b) <= QC_ATOL + QC_RTOL * abs(b), context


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
        assert_frozen_qc_matches(tmp_path / 'first' / f'{name}.csv',
                                 ROOT / 'data/qc/qualitative' / f'{name}.csv', name)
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


@pytest.mark.parametrize('reference,fresh', [
    ('-6.43161194685e-05', '-6.43161194684e-05'),
    ('-3.26747705692e-05', '-3.26747705693e-05'),
    ('0.00611872300145', '0.00611872300144'),
    ('0.0069085237449', '0.00690852374491'),
    ('0.361759120063', '0.361759120064'),
    ('0.00039937546639', '0.000399375466389'),
    ('0.146968729261', '0.146968729262'),
    ('0.000578740885464', '0.000578740885463'),
    ('-0.00840980444615', '-0.00840980444614'),
])
def test_frozen_comparison_accepts_measured_drift(tmp_path, reference, fresh):
    source = ROOT / 'data/qc/qualitative/rows.csv'
    with source.open(newline='') as stream:
        rows = list(csv.reader(stream))[:3]
    index = rows[0].index('own_similarity')
    for name, value in [('reference', reference), ('fresh', fresh)]:
        rows[1][index] = value
        with (tmp_path / name).open('w', newline='') as stream:
            csv.writer(stream).writerows(rows)
    assert_frozen_qc_matches(tmp_path/'fresh', tmp_path/'reference', 'rows')


@pytest.mark.parametrize('fault', ['numeric', 'tiny_beyond_tolerance', 'count',
                                  'boolean', 'text', 'missing', 'row_order',
                                  'column_order', 'row_count'])
def test_frozen_comparison_rejects_changes(tmp_path, fault):
    source = ROOT / 'data/qc/qualitative/rows.csv'
    with source.open(newline='') as stream:
        rows = list(csv.reader(stream))
    if fault in ('numeric', 'tiny_beyond_tolerance'):
        index = rows[0].index('own_similarity')
        target = next(i for i in range(1, len(rows))
                      if rows[i][index] not in ('NA', '') and Decimal(rows[i][index]) != 0)
        value = Decimal(rows[target][index])
        rows[target][index] = str(value + (Decimal('0.000001') if fault == 'numeric' else abs(value)*Decimal('8e-12')))
    elif fault in ('count', 'boolean', 'text', 'missing'):
        column, value = {'count': ('position', '2'),
                         'boolean': ('passes_expected_direction', 'True'),
                         'text': ('study_word', 'changed'),
                         'missing': ('own_similarity', 'NA')}[fault]
        rows[1][rows[0].index(column)] = value
    elif fault == 'row_order':
        rows[1], rows[2] = rows[2], rows[1]
    elif fault == 'column_order':
        rows = [row[::-1] for row in rows]
    else:
        rows.pop()
    with (tmp_path/'changed').open('w', newline='') as stream:
        csv.writer(stream).writerows(rows)
    with pytest.raises(AssertionError):
        assert_frozen_qc_matches(tmp_path/'changed', source, 'rows')
