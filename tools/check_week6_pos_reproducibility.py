"""Reproduce the POS sensitivity artifacts with all human fields left untouched."""
import json
import os
from pathlib import Path
import subprocess
import sys
from prepare_week6_pos_matching import DEST,ROOT
from prepare_week6_noun_revision import sha


def main():
    node=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node'
    tracked=sorted(p for p in DEST.iterdir() if p.suffix in {'.json','.csv','.md'} and p.name not in {'reproducibility.json','file_manifest.json'})
    before={p.name:sha(p) for p in tracked}
    commands=[
        [sys.executable,'-B','tools/prepare_week6_pos_matching.py'],
        [str(node),'tools/build_week6_pos_matching.mjs'],
        [sys.executable,'-B','tools/document_week6_pos_matching.py'],
    ]
    for cmd in commands:
        subprocess.run(cmd,cwd=ROOT,env=dict(os.environ,OPENBLAS_NUM_THREADS='1'),capture_output=True,text=True,check=True)
    after={p.name:sha(p) for p in tracked}
    same=before==after
    (DEST/'reproducibility.json').write_text(json.dumps(dict(status='PASS' if same else 'FAIL',artifacts_compared=len(before),byte_identical=same,sha256_before=before,sha256_after=after,commands=commands,no_model_responses_collected=True,preservation='Prior noun-only package and source/frozen/result hashes checked in preparation'),indent=2)+'\n')
    assert same,[name for name in before if before[name]!=after[name]]
    print(f'PASS: {len(before)} POS review artifacts reproduced byte-for-byte.')


if __name__=='__main__':main()
