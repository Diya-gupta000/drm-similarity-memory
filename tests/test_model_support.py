"""Runtime support, input boundary, and historical-baseline agreement."""
import builtins
import hashlib
import io
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from experiments import bas_echo
from experiments.single_space_baselines import complete_support
from models import support
from similarity.common import ROOT, UnscorablePairError
from tools.correlate_similarity_spaces import ORDER, load_pairs, score_pairs
from tools.verify_checksums import verify_manifest


def test_current_support_matches_preserved_baseline_and_is_deterministic():
    table = score_pairs(load_pairs(), support.load_support_spaces())
    pd.testing.assert_frame_equal(support.complete_list_support(table), complete_support(table))
    first = support.compute_primary_support()
    pd.testing.assert_frame_equal(first, support.compute_primary_support())
    saved = pd.read_csv(ROOT / 'results/single_space_baselines/list_predictions.csv')
    saved = saved[(saved.support_type == 'primary_common') & (saved.space == 'bas')
                  & (saved.outcome == 'false_recall')]
    assert support.primary_list_set() == frozenset(saved.loc[saved.included, 'list'])
    assert set(first.loc[~first.included, 'list']) == {'Army', 'Citizen', 'City', 'Rubber'}


@pytest.mark.parametrize('space_name', ORDER)
def test_each_current_space_controls_support_without_fixed_count(monkeypatch, space_name):
    spaces = support.load_support_spaces()
    original = spaces[space_name].similarity
    def missing_one_pair(word, lure):
        if lure.casefold() == 'bread':
            raise UnscorablePairError('Simulated missing current representation')
        return original(word, lure)
    monkeypatch.setattr(spaces[space_name], 'similarity', missing_one_pair)
    monkeypatch.setattr(support, 'load_support_spaces', lambda: spaces)
    lists = bas_echo.build_list_echoes(bas_echo.build_trace_table())
    assert lists.included.sum() == 50
    assert not lists.set_index('list').loc['Bread', 'included']
    # The readout must accept dynamic support instead of enforcing 51.
    assert bas_echo.summarize(bas_echo.join_false_recall(lists)).iloc[0].n_lists == 50


@pytest.mark.parametrize('state', ['deleted', 'corrupted'])
def test_entry_point_allowlists_reads_and_does_not_need_saved_csv(monkeypatch, tmp_path, state):
    allowed = set(support.SUPPORT_INPUT_PATHS) | {
        ROOT / 'data/v1.0/SHA256SUMS', ROOT / 'data/v1.0/README.md',
    }
    seen = set()
    saved = ROOT / 'results/single_space_baselines/list_predictions.csv'
    data_paths = [p for p in (ROOT / 'data').rglob('*') if p.is_file()]
    def hashes():
        return {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in data_paths}
    before = hashes()
    def guard(original):
        def checked(file, mode='r', *args, **kwargs):
            if isinstance(file, (str, Path)):
                path = Path(file).resolve()
                if path == saved:
                    if state == 'deleted':
                        raise FileNotFoundError(path)
                    return io.StringIO('corrupt derived output,not support\n')
                if path.is_relative_to(ROOT / 'data') or path.is_relative_to(ROOT / 'results'):
                    assert path in allowed, f'Unapproved scientific read: {path}'
                    assert not any(c in mode for c in 'wax+'), 'Scientific input write'
                    seen.add(path)
            return original(file, mode, *args, **kwargs)
        return checked
    with monkeypatch.context() as patch:
        patch.setattr(builtins, 'open', guard(builtins.open))
        patch.setattr(io, 'open', guard(io.open))
        summary = bas_echo.run(tmp_path / state)
        assert summary.iloc[0].n_lists == 51
    assert set(support.SUPPORT_INPUT_PATHS).issubset(seen)
    assert before == hashes()
    assert len(verify_manifest(ROOT / 'data/v1.0/SHA256SUMS')) == 3


def test_outcomes_not_read_for_support_or_echo(monkeypatch):
    expected = support.compute_primary_support()
    original = pd.read_csv
    def identifiers_only(path, *args, **kwargs):
        if Path(path) == ROOT / 'data/v1.0/appendix_b.csv':
            assert kwargs['usecols'] == ['critical_item']
            # Return only identities: all outcome columns are absent.
            return original(path, usecols=['critical_item'], keep_default_na=False)
        return original(path, *args, **kwargs)
    monkeypatch.setattr(pd, 'read_csv', identifiers_only)
    pd.testing.assert_frame_equal(expected, support.compute_primary_support())
    assert bas_echo.build_list_echoes(bas_echo.build_trace_table()).included.sum() == 51


def test_support_ignores_extra_outcomes_and_rejects_invalid_pairs():
    table = score_pairs(load_pairs(), support.load_support_spaces())
    expected = support.complete_list_support(table)
    table['false_recall'] = np.nan
    table['false_recognition'] = 999
    pd.testing.assert_frame_equal(expected, support.complete_list_support(table))
    with pytest.raises(ValueError, match='positions'):
        support.complete_list_support(table.iloc[1:])
    with pytest.raises(ValueError, match='Duplicate'):
        support.complete_list_support(pd.concat([table, table.iloc[:1]]))
    table.loc[0, 'bas'] = np.inf
    with pytest.raises(ValueError, match='Infinite'):
        support.complete_list_support(table)
