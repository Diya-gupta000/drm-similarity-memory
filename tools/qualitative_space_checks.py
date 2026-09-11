"""Outcome-free descriptive QC using frozen spaces and complete other-lure panels."""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from similarity import UnscorablePairError
from similarity.common import ROOT, normalize_word
from tools.correlate_similarity_spaces import load_pairs, load_spaces
from tools.qc_phonological_space import select_probes

DEFAULT_OUTPUT = ROOT / 'data/qc/qualitative'
SEMANTIC = ('bas', 'lsa', 'glove', 'transformer')


def score(space, word, lure):
    try:
        value = space.similarity(word, lure)
    except UnscorablePairError:
        return np.nan
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, float, np.number)) or not np.isfinite(value):
        raise ValueError('Expected a finite numeric similarity')
    return float(value)


def semantic_checks(pairs, spaces):
    lures = sorted(pairs.critical_lure.unique(), key=normalize_word)
    records = []
    for name in SEMANTIC:
        space = spaces[name]
        # Preserve source spelling for GloVe's exact-first lookup.
        cache = {(word, lure): score(space, word, lure)
                 for word in pairs.study_word.unique() for lure in lures}
        for row in pairs.itertuples(index=False):
            other = [lure for lure in lures if normalize_word(lure) != normalize_word(row.critical_lure)]
            if not other:
                raise ValueError('At least two distinct lures required')
            own = cache[row.study_word, row.critical_lure]
            available = [(lure, cache[row.study_word, lure]) for lure in other
                         if np.isfinite(cache[row.study_word, lure])]
            complete = len(available) == len(other)
            comparison = float(np.mean([v for _, v in available])) if complete else np.nan
            status = ('own_unavailable' if not np.isfinite(own) else
                      'comparison_incomplete' if not complete else 'eligible')
            difference = own - comparison if status == 'eligible' else np.nan
            best = sorted(available, key=lambda x: (-x[1], normalize_word(x[0])))
            records.append(dict(space=name, list=row.list, position=row.position,
                                study_word=row.study_word, own_lure=row.critical_lure,
                                own_similarity=own, comparison_count=len(available),
                                comparison_expected=len(other), comparison_similarity=comparison,
                                difference=difference,
                                passes_expected_direction=difference > 0 if status == 'eligible' else None,
                                status=status, strongest_other_lure=best[0][0] if best else '',
                                strongest_other_similarity=best[0][1] if best else np.nan))
    return pd.DataFrame(records)


def summarize(rows, keys):
    records = []
    for key, group in rows.groupby(keys, sort=True):
        key = key if isinstance(key, tuple) else (key,)
        good = group[group.status == 'eligible']
        records.append(dict(zip(keys, key)) | dict(
            total=len(group), eligible=len(good), excluded=len(group)-len(good),
            own_unavailable=int((group.status == 'own_unavailable').sum()),
            comparison_incomplete=int((group.status == 'comparison_incomplete').sum()),
            own_available=int(group.own_similarity.notna().sum()),
            own_mean=good.own_similarity.mean(), own_median=good.own_similarity.median(),
            unrelated_mean=good.comparison_similarity.mean(), unrelated_median=good.comparison_similarity.median(),
            difference_mean=good.difference.mean(), difference_median=good.difference.median(),
            proportion_expected=(good.difference > 0).mean() if len(good) else np.nan,
            nonpositive=int((good.difference <= 0).sum())))
    return pd.DataFrame(records)


def phonological_checks(pairs, space):
    records = []
    for probe in select_probes(space):
        # Source-list association is an operational baseline, not a semantic judgment.
        mask = pairs.study_word.map(normalize_word).eq(normalize_word(probe)) | pairs.critical_lure.map(normalize_word).eq(normalize_word(probe))
        associated = set()
        for row in pairs[mask].itertuples(index=False):
            associated.add(row.critical_lure if normalize_word(row.study_word) == normalize_word(probe) else row.study_word)
        associated = sorted((w for w in associated if normalize_word(w) != normalize_word(probe)), key=normalize_word)
        available = [(w, score(space, probe, w)) for w in associated]
        valid = [(w, v) for w, v in available if np.isfinite(v)]
        best = sorted(valid, key=lambda x: (-x[1], normalize_word(x[0])))
        for rank, (neighbor, value) in enumerate(space.nearest_neighbors(probe, limit=3), 1):
            records.append(dict(probe=probe, probe_phonemes=' '.join(space.phonemes(probe)), rank=rank,
                                neighbor=neighbor, neighbor_phonemes=' '.join(space.phonemes(neighbor)), similarity=value,
                                source_associates='; '.join(associated), associate_count=len(associated),
                                associate_missing=len(available)-len(valid),
                                strongest_associate=best[0][0] if best else '',
                                strongest_associate_similarity=best[0][1] if best else np.nan,
                                above_strongest_associate=value > best[0][1] if best else None))
    return pd.DataFrame(records)


def contrast_examples(pairs, phonological, spaces):
    candidates = {(r.study_word, r.critical_lure) for r in pairs.itertuples(index=False)}
    candidates.update((r.probe, r.neighbor) for r in phonological.itertuples(index=False))
    rows = [dict(word=a, comparison_word=b, **{name: score(space, a, b) for name, space in spaces.items()})
            for a, b in sorted(candidates, key=lambda p: (normalize_word(p[0]), normalize_word(p[1])))]
    frame = pd.DataFrame(rows)
    complete = frame[['lsa', 'glove', 'transformer', 'phonological']].notna().all(axis=1)
    frame = frame[complete].copy()
    ranks = frame[['lsa', 'glove', 'transformer', 'phonological']].rank(method='average', pct=True)
    frame['contrast'] = ranks[['lsa', 'glove', 'transformer']].mean(axis=1) - ranks.phonological
    frame['candidate_count'] = len(frame)
    selected = []
    for direction, ascending in [('semantic_over_sound', False), ('sound_over_semantic', True)]:
        group = frame.sort_values(['contrast', 'word', 'comparison_word'], ascending=[ascending, True, True]).head(3).copy()
        group['selection'] = direction
        selected.append(group)
    return pd.concat(selected, ignore_index=True)


def run(output=DEFAULT_OUTPUT):
    pairs, spaces = load_pairs(), load_spaces()
    rows = semantic_checks(pairs, spaces)
    phones = phonological_checks(pairs, spaces['phonological'])
    outputs = {'rows': rows, 'summary': summarize(rows, ['space']),
               'lists': summarize(rows, ['space', 'list']), 'phonological': phones,
               'contrasts': contrast_examples(pairs, phones, spaces)}
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    for name, frame in outputs.items():
        frame.to_csv(output / f'{name}.csv', index=False, na_rep='NA', float_format='%.12g', lineterminator='\n')
    return outputs


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=DEFAULT_OUTPUT)
    print(run(parser.parse_args().output_dir)['summary'].to_string(index=False))
