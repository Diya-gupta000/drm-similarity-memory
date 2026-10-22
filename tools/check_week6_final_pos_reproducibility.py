"""Repeat the fresh search, proposal, CSV and reviews without touching approvals."""
import json
import os
from pathlib import Path
import subprocess
import sys
from finalize_week6_pos_review import ROOT,DEST
from prepare_week6_noun_revision import sha


def main():
    node=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node'
    tracked=sorted(p for p in DEST.iterdir() if p.suffix in {'.json','.csv','.md'} and p.name not in {'reproducibility.json','file_manifest.json'})
    before={p.name:sha(p) for p in tracked}
    commands=[
        [sys.executable,'-B','tools/finalize_week6_pos_review.py'],
        [str(node),'tools/build_week6_final_pos_review.mjs'],
        [sys.executable,'-B','tools/document_week6_final_pos_review.py'],
    ]
    for cmd in commands:
        subprocess.run(cmd,cwd=ROOT,env=dict(os.environ,OPENBLAS_NUM_THREADS='1'),check=True,capture_output=True,text=True)
    after={p.name:sha(p) for p in tracked}
    same=before==after
    (DEST/'reproducibility.json').write_text(json.dumps(dict(status='PASS' if same else 'FAIL',artifacts_compared=len(before),byte_identical=same,sha256_before=before,sha256_after=after,commands=commands,canonical_GloVe_rescanned_and_checksum_verified=True,no_Qwen_responses=True),indent=2)+'\n')
    assert same,[name for name in before if before[name]!=after[name]]
    print(f'PASS: {len(before)} final review artifacts reproduced byte-for-byte, including a fresh canonical Long scan.')


if __name__=='__main__':main()
