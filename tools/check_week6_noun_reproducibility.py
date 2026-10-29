"""Repeat proposal publication without modifying any human decisions or data."""
import json
import os
from pathlib import Path
import subprocess
import sys

from prepare_week6_noun_revision import DEST, ROOT, sha


def main():
    node=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node'
    tracked=sorted(p for p in DEST.iterdir() if p.suffix in {'.json','.csv','.md'}
                   and p.name not in {'reproducibility.json','file_manifest.json'})
    before={p.name:sha(p) for p in tracked}
    commands=[
        [sys.executable,'-B','tools/prepare_week6_noun_revision.py'],
        [str(node),'tools/build_week6_noun_revision.mjs'],
        [sys.executable,'-B','tools/document_week6_noun_revision.py'],
    ]
    for cmd in commands:
        subprocess.run(cmd,cwd=ROOT,env=dict(os.environ,OPENBLAS_NUM_THREADS='1'),check=True,capture_output=True,text=True)
    after={p.name:sha(p) for p in tracked}
    same=before==after
    report=dict(status='PASS' if same else 'FAIL',artifacts_compared=len(before),
                byte_identical=same,sha256_before=before,sha256_after=after,
                method='Repeat preparation, ArtifactTool CSV publication and narrative generation; no Qwen calls.',
                preservation_guard='Every frozen/source file in preservation_baseline.json rechecked in preparation.')
    (DEST/'reproducibility.json').write_text(json.dumps(report,indent=2)+'\n')
    assert same, [name for name in before if before[name]!=after[name]]
    print(f'PASS: {len(before)} scientific/review artifacts reproduced byte-for-byte.')


if __name__=='__main__':
    main()
