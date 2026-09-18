"""Integrity and source-preservation checks for the joined Week 9 table."""
import hashlib

import pandas as pd
import pytest

from similarity.common import ROOT
from tools.build_criterion_table import (
    OUTPUT, assemble, load_sources, read_strings, run, validate_table,
)


def test_each_field_matches_its_prespecified_source():
    b, c = load_sources()
    output = read_strings(OUTPUT)
    validate_table(output, b, c)
    assert len(output) == output['list'].nunique() == 55
    assert output['list'].tolist() == b.critical_item.tolist()
    assert not output.isna().any().any()
    # Independent explicit mapping protects against swapping the builder mapping.
    for row in output.to_dict('records'):
        old = b[b.critical_item == row['list']].iloc[0]
        new = c[c.critical_item == row['list']].iloc[0]
        assert row['false_recall_2001'] == old.false_recall
        assert row['false_recognition_2001'] == old.false_recognition
        assert row['veridical_recall_2001'] == old.veridical_recall
        assert row['false_recognition_2025'] == new.false_recognition_raw
        assert row['gist_rating_2025'] == new.mean_gist_strength


def test_join_uses_keys_and_normalizes_only_trim_casefold():
    b, c = load_sources()
    expected = assemble(b, c)
    changed = c.iloc[::-1].copy()
    changed['critical_item'] = changed.critical_item.map(lambda v: f'  {v.upper()}  ')
    pd.testing.assert_frame_equal(expected, assemble(b, changed))
    # Reordering the authoritative source controls output order, not value identity.
    reversed_output = assemble(b.iloc[::-1], changed)
    pd.testing.assert_frame_equal(expected, reversed_output.iloc[::-1].reset_index(drop=True))


@pytest.mark.parametrize('fault', ['duplicate', 'missing', 'alias'])
def test_invalid_source_keys_fail(fault):
    b, c = load_sources()
    if fault == 'duplicate':
        c.loc[1, 'critical_item'] = c.loc[0, 'critical_item'].upper()
    elif fault == 'missing':
        c = c.iloc[:-1]
    else:
        c.loc[0, 'critical_item'] = 'anger-alias'
    with pytest.raises(ValueError):
        assemble(b, c)


@pytest.mark.parametrize('fault', ['missing_row', 'duplicate', 'order', 'swapped',
                                  'blank', 'nonnumeric', 'infinity', 'rate', 'gist',
                                  'corrected', 'precision'])
def test_corrupted_output_fails(fault):
    b, c = load_sources()
    table = assemble(b, c)
    if fault == 'missing_row': table = table.iloc[:-1]
    elif fault == 'duplicate': table.loc[1, 'list'] = table.loc[0, 'list']
    elif fault == 'order': table = table.iloc[::-1]
    elif fault == 'swapped':
        table[['false_recall_2001', 'false_recognition_2001']] = table[
            ['false_recognition_2001', 'false_recall_2001']].to_numpy()
    elif fault == 'gist': table.loc[0, 'gist_rating_2025'] = '7.1'
    elif fault == 'corrected':
        table.loc[0, 'false_recognition_2025'] = c.iloc[0].false_recognition_bias_corrected
    else:
        table.loc[0, 'false_recognition_2025'] = {
            'blank': '', 'nonnumeric': 'unknown', 'infinity': 'Infinity',
            'rate': '1.1', 'precision': '0.6814814814814810',
        }[fault]
    with pytest.raises(ValueError): validate_table(table, b, c)


def test_reproduction_leaves_all_frozen_files_untouched(tmp_path):
    paths = [p for directory in ('v1.0', 'criterion', 'verified')
             for p in (ROOT / 'data' / directory).iterdir() if p.is_file()]
    def hashes():
        return {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    before = hashes()
    first, second = tmp_path / 'first.csv', tmp_path / 'second.csv'
    run(first)
    run(second)
    run(first, check=True)
    assert first.read_bytes() == second.read_bytes() == OUTPUT.read_bytes()
    assert hashes() == before
    with pytest.raises(ValueError, match='frozen'):
        run(ROOT / 'data/criterion/chang_2025.csv')
    assert hashes() == before
