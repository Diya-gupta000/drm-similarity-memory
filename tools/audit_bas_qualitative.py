"""Audit exact raw USF FSG records; never turn an unreported pair into zero."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from similarity.common import ROOT, normalize_word
from tools.bas_crosscheck import load_usf_pairs
from tools.correlate_similarity_spaces import load_pairs


def verified_raw(directory):
    metadata = json.loads((ROOT / 'data/bas/metadata.json').read_text())
    expected = {Path(p).name: h for p, h in metadata['source_data'].items()
                if 'Cue_Target_Pairs.' in p}
    actual_files = {p.name for p in Path(directory).glob('Cue_Target_Pairs.*')}
    if actual_files != set(expected):
        raise ValueError('Require the complete provenance-listed raw USF file set')
    for name, digest in expected.items():
        if hashlib.sha256((Path(directory) / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'Raw USF checksum mismatch: {name}')
    return load_usf_pairs(Path(directory)), expected


def audit(pairs, raw):
    lures = sorted({normalize_word(v) for v in pairs.critical_lure}, key=str)
    cues = {cue for cue, _ in raw}
    rows = []
    unique_requested, unique_found = set(), set()
    for row in pairs.itertuples(index=False):
        cue, own_lure = normalize_word(row.study_word), normalize_word(row.critical_lure)
        own = raw.get((cue, own_lure))
        others = [lure for lure in lures if lure != own_lure]
        found = [(lure, raw[cue, lure]) for lure in others if (cue, lure) in raw]
        for lure in lures:
            unique_requested.add((cue, lure))
            if (cue, lure) in raw:
                unique_found.add((cue, lure))
        # Threshold 1 is the minimum to define a mean, not an optimized cutoff.
        eligible = own is not None and bool(found)
        other_mean = float(np.mean([float(p.fsg) for _, p in found])) if found else np.nan
        own_score = float(own.fsg) if own is not None else np.nan
        difference = own_score - other_mean if eligible else np.nan
        rows.append(dict(list=row.list, position=row.position, study_word=row.study_word,
                         own_lure=own_lure, cue_reported=cue in cues,
                         own_explicit=own is not None, own_fsg=own_score,
                         own_source=f'{own.source_file.name}:{own.source_line}' if own else '',
                         other_expected=len(others), other_explicit=len(found),
                         other_records='; '.join(f'{lure}={p.fsg_raw}@{p.source_file.name}:{p.source_line}' for lure, p in found),
                         reported_other_mean=other_mean, conditional_eligible=eligible,
                         difference=difference, passes_expected_direction=difference > 0 if eligible else None,
                         status='eligible_reported_only' if eligible else
                         'own_unreported' if own is None else 'no_reported_other'))
    frame = pd.DataFrame(rows)
    good = frame[frame.conditional_eligible]
    total_pairs = len(frame) * len(lures)
    found_pairs = int(frame.own_explicit.sum() + frame.other_explicit.sum())
    summary = dict(direction='studied-word CUE -> critical-lure TARGET; raw FSG, not BSG',
                   raw_records=len(raw), raw_cues=len(cues), studied_rows=len(frame),
                   own_explicit=int(frame.own_explicit.sum()),
                   rows_with_reported_cue=int(frame.cue_reported.sum()),
                   rows_with_any_other=int((frame.other_explicit >= 1).sum()),
                   rows_with_complete_other=int((frame.other_explicit == len(lures)-1).sum()),
                   eligible_full_panel=int((frame.own_explicit & (frame.other_explicit == len(lures)-1)).sum()),
                   other_explicit_pairs=int(frame.other_explicit.sum()),
                   requested_directed_occurrences=total_pairs, explicit_directed_occurrences=found_pairs,
                   directed_occurrence_coverage=found_pairs / total_pairs,
                   unique_requested_pairs=len(unique_requested), unique_explicit_pairs=len(unique_found),
                   unique_pair_coverage=len(unique_found)/len(unique_requested),
                   other_count_histogram={str(k):int(v) for k,v in frame.other_explicit.value_counts().sort_index().items()},
                   coverage_thresholds={str(k):dict(rows=int((frame.other_explicit>=k).sum()),
                                                  with_explicit_own=int((frame.own_explicit & (frame.other_explicit>=k)).sum()))
                                        for k in (1,5,10,27,54)},
                   conditional=dict(eligible=len(good),
                                    own_mean=float(good.own_fsg.mean()) if len(good) else None,
                                    own_median=float(good.own_fsg.median()) if len(good) else None,
                                    reported_other_mean=float(good.reported_other_mean.mean()) if len(good) else None,
                                    reported_other_median=float(good.reported_other_mean.median()) if len(good) else None,
                                    difference_mean=float(good.difference.mean()) if len(good) else None,
                                    positive=int((good.difference>0).sum()), ties=int((good.difference==0).sum()),
                                    negative=int((good.difference<0).sum()),
                                    proportion_positive=float((good.difference>0).mean()) if len(good) else None))
    return frame, summary


def run(raw_directory, output):
    raw, hashes = verified_raw(raw_directory)
    rows, summary = audit(load_pairs(), raw)
    summary['raw_sha256'] = hashes
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    rows.to_csv(output / 'rows.csv', index=False, na_rep='NA', float_format='%.12g', lineterminator='\n')
    (output / 'summary.json').write_text(json.dumps(summary, indent=2, sort_keys=True, allow_nan=False)+'\n')
    return summary


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw-usf-dir', required=True, type=Path)
    parser.add_argument('--output-dir', type=Path, default=ROOT/'data/qc/qualitative/bas_raw')
    args=parser.parse_args()
    print(json.dumps(run(args.raw_usf_dir,args.output_dir),indent=2,sort_keys=True))
