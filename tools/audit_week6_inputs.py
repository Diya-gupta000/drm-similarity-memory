"""Audit frozen DRM inputs without selecting foils or reading model outcomes."""
import hashlib
import json

import numpy as np
import pandas as pd

from models.support import compute_primary_support
from similarity.common import ROOT, normalize_word
from tools.validate import validate_appendices

OUTPUT = ROOT / 'data/qc/week6_2026-10-19'


def build_audit():
    a = pd.read_csv(ROOT / 'data/v1.0/appendix_a.csv')
    b = pd.read_csv(ROOT / 'data/v1.0/appendix_b.csv')
    validate_appendices(a, b, True)
    support = compute_primary_support()
    names = set(support.loc[support.included, 'list'])
    matched = a[a['list'].isin(names)].sort_values(['list', 'position'])
    lures = {normalize_word(x): x for x in b.critical_item}
    inventory = []
    for name, group in matched.groupby('list', sort=True):
        words = group.word.map(normalize_word)
        lure = lures[normalize_word(name)]
        assert len(group) == 15 and list(group.position) == list(range(1, 16))
        assert words.nunique() == 15 and normalize_word(lure) not in set(words)
        inventory.append(dict(list=name, critical_lure=lure, studied_count=15,
                              studied_words_in_order=' | '.join(group.word),
                              lure_length=len(lure), proposed_foil='', foil_length='',
                              lure_frequency='', foil_frequency='', semantic_screen='',
                              source='Pending external vocabulary and semantic vectors',
                              rationale='All cached vocabulary is DRM material; global exclusion leaves no eligible cached foil.',
                              status='PROPOSED',
                              screening_status='BLOCKED: vocabulary and external candidate vectors missing',
                              review_status='NEEDS REVIEW',
                              selection_rule='wordfreq-3.1.1_glove-6B-300d_seed-20261019_PROPOSED'))
    paths = ['data/v1.0/appendix_a.csv', 'data/v1.0/appendix_b.csv',
             'data/lsa/required_vectors.npz', 'data/embeddings/required_vectors.npz',
             'data/transformer/required_vectors.npz', 'data/phonemes.csv',
             'data/embeddings/metadata.json', 'data/transformer/metadata.json']
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in paths}
    copies = {}
    for suffix, entry1, entry2 in [('a', 'appendixA.csv', 'appendix_a.csv'),
                                  ('b', 'appendixB.csv', 'appendixB.csv')]:
        frozen = (ROOT / f'data/v1.0/appendix_{suffix}.csv').read_bytes()
        for p in [f'data/verified/appendix_{suffix}.csv', f'data/entry1/{entry1}', f'data/entry2/{entry2}']:
            copies[p] = (ROOT / p).read_bytes() == frozen
    forbidden = {normalize_word(x) for x in list(a.word) + list(b.critical_item)}
    cache_eligible = {}
    for relative, key in [('data/lsa/required_vectors.npz', 'tokens'),
                          ('data/embeddings/required_vectors.npz', 'tokens'),
                          ('data/transformer/required_vectors.npz', 'bare_tokens')]:
        with np.load(ROOT / relative, allow_pickle=False) as cache:
            cache_eligible[relative] = sorted({normalize_word(str(x)) for x in cache[key]} - forbidden)
    normalized = a.word.map(normalize_word)
    variants = a.assign(key=normalized).groupby('key').word.agg(lambda x: sorted(set(x)))
    evidence = dict(original_lists=int(a['list'].nunique()), original_rows=len(a),
                    matched_lists=len(names), matched_rows=len(matched),
                    missing_study_cells=int(a.isna().sum().sum()),
                    duplicate_list_positions=int(a.duplicated(['list', 'position']).sum()),
                    matched_multiword_rows=matched[matched.word.str.contains(r'\s', regex=True)].to_dict('records'),
                    original_multiword_rows=a[a.word.str.contains(r'\s', regex=True)].to_dict('records'),
                    spelling_case_variants={k:v for k,v in variants.items() if len(v)>1},
                    source_copy_byte_matches=copies, input_sha256=hashes,
                    unresolved_foils=len(inventory), eligible_non_drm_cached_words=cache_eligible, qwen_calls_generated=0,
                    recognition_only_calls=51*3*10*(3+2),
                    full_list_recall_plus_recognition_calls=51*3*10*(1+3+2),
                    both_conditions_recall_plus_recognition_calls=51*3*10*(1+3+1+2),
                    exclusion_rows=support[~support.included].to_dict('records'))
    return matched, pd.DataFrame(inventory), support, evidence


def main():
    matched, inventory, support, evidence = build_audit()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    matched.to_csv(OUTPUT / 'matched_studied_words.csv', index=False)
    # Preserve later screened proposals; this source audit must not erase them.
    if not (OUTPUT / 'foil_generation.json').exists():
        inventory.to_csv(OUTPUT / 'inventory_and_proposed_foils.csv', index=False)
    support.to_csv(OUTPUT / 'support.csv', index=False)
    (OUTPUT / 'validation.json').write_text(json.dumps(evidence, indent=2)+'\n')
    print(json.dumps(evidence, indent=2))


if __name__ == '__main__':
    main()
