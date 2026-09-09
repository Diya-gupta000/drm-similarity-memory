"""Representation-only correlations, support selection, and failure checks."""

import numpy as np
import pandas as pd
import pytest

from tools.correlate_similarity_spaces import (
    ORDER, correlate, load_pairs, load_spaces, score_pairs, validate_matrix,
)
from similarity.common import DEFAULT_APPENDIX_A, DEFAULT_APPENDIX_B


def test_canonical_scores_and_support():
    table = score_pairs(load_pairs(), load_spaces())
    support, coverage, primary, secondary, counts = correlate(table)
    assert len(table) == 825
    assert coverage.scoreable.tolist() == [723, 821, 821, 825, 820]
    assert support.sum() == 721
    np.testing.assert_allclose(primary, table.loc[support, ORDER].corr())
    for left in ORDER:
        for right in ORDER:
            subset = table[[left, right]].dropna()
            assert counts.loc[left, right] == len(subset)
            expected = np.corrcoef(subset.iloc[:, 0], subset.iloc[:, 1])[0, 1]
            assert secondary.loc[left, right] == pytest.approx(expected)
    assert primary.loc['glove', 'transformer'] == pytest.approx(.615358199462779)


def test_outcome_isolation(tmp_path):
    # Inputs containing only allowed fields must suffice for identical pair construction.
    a = pd.read_csv(DEFAULT_APPENDIX_A, usecols=['list', 'position', 'word'])
    b = pd.read_csv(DEFAULT_APPENDIX_B, usecols=['critical_item'])
    a.to_csv(tmp_path / 'a.csv', index=False)
    b.to_csv(tmp_path / 'b.csv', index=False)
    pd.testing.assert_frame_equal(load_pairs(tmp_path / 'a.csv', tmp_path / 'b.csv'), load_pairs())


@pytest.mark.parametrize('fault', ['duplicate', 'position', 'lure', 'count', 'blank'])
def test_malformed_sources(tmp_path, fault):
    a = pd.read_csv(DEFAULT_APPENDIX_A, usecols=['list', 'position', 'word'])
    b = pd.read_csv(DEFAULT_APPENDIX_B, usecols=['critical_item'])
    if fault == 'duplicate':
        a.iloc[1] = a.iloc[0]
    elif fault == 'position':
        a.loc[0, 'position'] = 16
    elif fault == 'lure':
        b.iloc[1] = b.iloc[0]
    elif fault == 'count':
        a = a.iloc[:-1]
    else:
        a.loc[0, 'word'] = ' '
    a.to_csv(tmp_path / 'a.csv', index=False)
    b.to_csv(tmp_path / 'b.csv', index=False)
    with pytest.raises(ValueError):
        load_pairs(tmp_path / 'a.csv', tmp_path / 'b.csv')


@pytest.mark.parametrize('value', ['0.2', None, np.inf, np.nan, True])
def test_bad_similarity_fails(value):
    class BadSpace:
        def similarity(self, a, b):
            return value
    with pytest.raises(ValueError, match='non-numeric or non-finite'):
        score_pairs(load_pairs().iloc[:1], dict.fromkeys(ORDER, BadSpace()))


def test_empty_support_and_constant_scores():
    frame = pd.DataFrame(np.ones((3, 5)), columns=ORDER)
    primary = correlate(frame)[2]
    assert primary.isna().all().all()  # Constant columns have undefined correlations.
    frame['bas'] = np.nan
    with pytest.raises(ValueError, match='empty'):
        correlate(frame)


def test_common_support_is_not_pairwise_deletion():
    frame = pd.DataFrame({name: [1., 2., 4., 8.] for name in ORDER})
    frame.loc[3, 'bas'] = np.nan
    frame.loc[3, 'lsa'] = -8
    support, _, primary, secondary, counts = correlate(frame)
    assert support.sum() == 3
    assert primary.loc['lsa', 'glove'] == pytest.approx(1)
    assert secondary.loc['lsa', 'glove'] < 0
    assert counts.loc['lsa', 'glove'] == 4
    assert counts.loc['bas', 'glove'] == 3


@pytest.mark.parametrize('fault', ['order', 'size', 'asymmetric', 'range', 'diagonal'])
def test_invalid_matrix(fault):
    matrix = pd.DataFrame(np.eye(5), index=ORDER, columns=ORDER)
    if fault == 'order':
        matrix = matrix.loc[:, list(reversed(ORDER))]
    elif fault == 'size':
        matrix = matrix.iloc[:4]
    elif fault == 'asymmetric':
        matrix.iloc[0, 1] = .5
    elif fault == 'range':
        matrix.iloc[0, 1] = matrix.iloc[1, 0] = 1.1
    else:
        matrix.iloc[0, 0] = .9
    with pytest.raises(ValueError):
        validate_matrix(matrix)
