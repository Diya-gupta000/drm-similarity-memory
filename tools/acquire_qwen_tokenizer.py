"""Download only pinned official tokenizer/config/license assets, never weights."""
import hashlib
import importlib.metadata
import json
from pathlib import Path
import requests

ROOT=Path(__file__).resolve().parents[1]
REVISION='7ae557604adf67be50417f59c2c2f167def9a775'
MODEL='Qwen/Qwen2.5-0.5B-Instruct'
CACHE=ROOT/'data/transformer/.cache/week7-qwen'
ASSETS=CACHE/'tokenizer'/REVISION
REPORT=ROOT/'data/qc/week6_2026-10-19/qwen_technical_preparation_2026-10-20'
FILES=['tokenizer.json','tokenizer_config.json','vocab.json','merges.txt','config.json','generation_config.json','README.md','LICENSE']

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    ASSETS.mkdir(parents=True,exist_ok=True);REPORT.mkdir(parents=True,exist_ok=True)
    previous=REPORT/'tokenizer_resources.json'
    old=json.loads(previous.read_text()) if previous.exists() else None
    resources={}
    for name in FILES:
        path=ASSETS/name;url=f'https://huggingface.co/{MODEL}/resolve/{REVISION}/{name}'
        if not path.exists():
            response=requests.get(url,timeout=120);response.raise_for_status()
            temporary=path.with_suffix(path.suffix+'.part');temporary.write_bytes(response.content);temporary.replace(path)
        if old:assert digest(path)==old['files'][name]['sha256'],name+' changed'
        resources[name]={'official_source':url,'sha256':digest(path),'bytes':path.stat().st_size}
    config=json.loads((ASSETS/'config.json').read_text())
    versions={d.metadata['Name']:d.version for d in importlib.metadata.distributions()}
    info={'model':MODEL,'revision':REVISION,'assets_path':str(ASSETS.relative_to(ROOT)),
        'weights_downloaded':False,'files':resources,'dependency_versions':dict(sorted(versions.items(),key=lambda x:x[0].lower())),
        'max_position_embeddings':config['max_position_embeddings'],
        'model_card_context':32768,'model_card_max_generation':8192,
        'source_metadata':'Official Hugging Face model API resolved main to the immutable revision above; model card and config agree on this 0.5B checkpoint context.',
        'code_sha256':digest(Path(__file__))}
    previous.write_text(json.dumps(info,indent=2)+'\n')
    (REPORT/'tokenizer_dependencies.lock.txt').write_text(''.join(f'{name}=={version}\n' for name,version in sorted(versions.items(),key=lambda x:x[0].lower())))
    print(json.dumps({'revision':REVISION,'files':len(resources),'max_position_embeddings':config['max_position_embeddings'],'weights_downloaded':False}))

if __name__=='__main__':main()
