"""Generate unapproved foil proposals from pinned external resources, no outcomes."""
import argparse
import csv
import hashlib
import gzip
import io
import importlib.metadata
import json
from pathlib import Path
import re
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/qc/week6_2026-10-19'
SEED = 20261019


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()


def normalize(word):
    return ' '.join(word.casefold().split())


def matching(options):
    owners = {}
    def augment(name, seen):
        for word in options[name]:
            if word in seen:
                continue
            seen.add(word)
            if word not in owners or augment(owners[word], seen):
                owners[word] = name
                return True
        return False
    for name in sorted(options, key=str.casefold):
        augment(name, set())
    return {name: word for word, name in owners.items()}


def select(options):
    """Lexicographically first feasible complete assignment, else maximum matching."""
    initial = matching(options)
    if len(initial) != len(options):
        return initial
    selected = {}
    names = sorted(options, key=str.casefold)
    used = set()
    for index, name in enumerate(names):
        for word in options[name]:
            if word in used:
                continue
            rest = {n: [w for w in options[n] if w not in used and w != word]
                    for n in names[index+1:]}
            if len(matching(rest)) == len(rest):
                selected[name] = word
                used.add(word)
                break
    return selected


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--packages', type=Path, required=True)
    parser.add_argument('--vectors', type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.packages))
    import wordfreq
    assert importlib.metadata.version('wordfreq') == '3.1.1'
    assert sha(args.vectors) == '91125602f730fea7ca768736c6f442e668b49db095682bf2aad375db061c21ed'
    with (OUT/'inventory_and_proposed_foils.csv').open() as f:
        reader = csv.DictReader(f); rows = list(reader); fields = list(reader.fieldnames)
    with (ROOT/'data/v1.0/appendix_a.csv').open() as f:
        forbidden = {normalize(r['word']) for r in csv.DictReader(f)}
    with (ROOT/'data/v1.0/appendix_b.csv').open() as f:
        forbidden.update(normalize(r['critical_item']) for r in csv.DictReader(f))
    forbidden.update(w for phrase in list(forbidden) for w in phrase.split())
    variants = set(forbidden)
    for w in forbidden:
        variants.update([w+'s', w+'es'])
        if w.endswith('y'):
            variants.add(w[:-1]+'ies')
    lexical=json.loads((OUT/'foil_lexical_exclusions.json').read_text())
    variants.update(lexical['excluded'])
    for singular, forms in lexical['irregular_variants'].items():
        if singular in forbidden:
            variants.update(forms)
    pool = []
    for w in wordfreq.top_n_list('en',50000,wordlist='large'):
        if re.fullmatch('[a-z]{3,12}',w) and w not in variants:
            freq = wordfreq.zipf_frequency(w,'en',wordlist='large')
            if freq >= 3:
                pool.append((w,freq))
    pool = sorted(set(pool))
    (OUT/'foil_candidate_pool.json').write_text(json.dumps(pool,indent=2)+'\n')
    needed = {w for w,_ in pool}
    needed.update(forbidden)
    for row in rows:
        needed.add(normalize(row['critical_lure']))
        needed.update(normalize(w) for w in row['studied_words_in_order'].split(' | '))
    vectors = {}
    with args.vectors.open() as f:
        for line in f:
            word, _, values = line.partition(' ')
            if word in needed:
                vector = np.fromstring(values,sep=' ',dtype=np.float64)
                if len(vector)==300 and np.isfinite(vector).all() and np.linalg.norm(vector)>0:
                    vectors[word] = vector/np.linalg.norm(vector)
    # Confirm extraction agrees with the existing frozen DRM cache, without rewriting it.
    cache = np.load(ROOT/'data/embeddings/required_vectors.npz',allow_pickle=False)
    max_delta=0.0
    compared=0
    for token, vector in zip(cache['tokens'],cache['vectors']):
        key=normalize(str(token))
        if key in vectors:
            compared+=1
            normed=vector.astype(np.float64)/np.linalg.norm(vector.astype(np.float64))
            max_delta=max(max_delta,float(np.max(np.abs(normed-vectors[key]))))
    assert compared == len(cache['tokens'])
    assert max_delta < 1e-6
    screen=[]; options={}; stats={}; counts={}
    for row in rows:
        name=row['list']; lure=normalize(row['critical_lure'])
        lf=wordfreq.zipf_frequency(lure,'en',wordlist='large')
        refs=[lure]+[normalize(w) for w in row['studied_words_in_order'].split(' | ')]
        assert all(w in vectors for w in refs)
        candidates=[(w,f) for w,f in pool if abs(len(w)-len(lure))<=1 and round(abs(f-lf),6)<=0.5]
        covered=[(w,f) for w,f in candidates if w in vectors]
        counts[name]={'length_frequency_matches':len(candidates),'vector_covered':len(covered),'eligible':0}
        if covered:
            sims=np.array([vectors[w] for w,_ in covered])@np.array([vectors[w] for w in refs]).T
            for (w,f), values in zip(covered,sims):
                mx=float(values.max()); mean=float(values.mean())
                passed=mx<=0.20 and mean<=0.10
                record=dict(list=name,critical_lure=lure,candidate=w,lure_zipf=lf,foil_zipf=f,length_gap=abs(len(w)-len(lure)),zipf_gap=round(abs(f-lf),6),max_cosine=mx,mean_cosine=mean,closest_reference=refs[int(values.argmax())],numerical_pass=passed,cosines=json.dumps(values.tolist()),status='PROPOSED',approval_status='NOT APPROVED')
                screen.append(record);stats[(name,w)]=record
        eligible=[s for s in screen if s['list']==name and s['numerical_pass']]
        eligible.sort(key=lambda s:(s['length_gap'],s['zipf_gap'],s['max_cosine'],hashlib.sha256(f'{SEED}|{name}|{s["candidate"]}'.encode()).hexdigest(),s['candidate']))
        options[name]=[s['candidate'] for s in eligible];counts[name]['eligible']=len(eligible)
    assigned=select(options)
    for row in rows:
        name=row['list'];w=assigned.get(name,'');row['proposed_foil']=w
        for key in ['foil_length','foil_frequency','semantic_screen','max_cosine','mean_cosine','length_gap','zipf_gap','closest_reference']:
            row[key]=''
        row['lure_frequency']=wordfreq.zipf_frequency(row['critical_lure'],'en',wordlist='large')
        row.update(status='PROPOSED',review_status='NEEDS REVIEW',approval_status='NOT APPROVED',eligible_candidate_count=counts[name]['eligible'])
        row['source']='wordfreq 3.1.1 English large; Stanford GloVe 6B 300d'
        if w:
            s=stats[(name,w)]
            row.update(foil_length=len(w),foil_frequency=s['foil_zipf'],semantic_screen='NUMERICAL PASS; human review pending',screening_status='NUMERICAL PASS',max_cosine=s['max_cosine'],mean_cosine=s['mean_cosine'],length_gap=s['length_gap'],zipf_gap=s['zipf_gap'],closest_reference=s['closest_reference'],rationale='Deterministic feasible assignment under proposed matching and semantic thresholds; not approved.')
        else:
            row.update(screening_status='NO ELIGIBLE ASSIGNMENT',rationale='No complete assignment under unchanged proposed rules; see screening counts.')
    extra=['approval_status','eligible_candidate_count','max_cosine','mean_cosine','length_gap','zipf_gap','closest_reference']
    with (OUT/'inventory_and_proposed_foils.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=fields+[k for k in extra if k not in fields]);writer.writeheader();writer.writerows(rows)
    with (OUT/'foil_screening.csv.gz').open('wb') as raw:
        with gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as packed:
            with io.TextIOWrapper(packed,encoding='utf-8',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=list(screen[0]) if screen else ['list','candidate']);writer.writeheader();writer.writerows(screen)
    package_files={str(p.relative_to(args.packages)):sha(p) for p in sorted(args.packages.rglob('*')) if p.is_file() and ('wordfreq/data' in str(p.relative_to(args.packages)) or p.name=='METADATA')}
    selected_tokens=set(assigned.values())
    for row in rows:
        selected_tokens.add(normalize(row['critical_lure']))
        selected_tokens.update(normalize(w) for w in row['studied_words_in_order'].split(' | '))
    selected_tokens=sorted(selected_tokens)
    np.savez_compressed(OUT/'proposed_foil_vectors.npz', tokens=np.array(selected_tokens), vectors=np.array([vectors[w] for w in selected_tokens]))
    summary=dict(pool_rule={'source':'wordfreq 3.1.1 English large top 50000','ascii_letters_only':True,'minimum_length':3,'maximum_length':12,'minimum_zipf':3},missing_embedding_words=sorted(w for w,_ in pool if w not in vectors),screened_pairs=len(screen),thresholds={'length_gap_max':1,'zipf_gap_max':0.5,'max_cosine':0.20,'mean_cosine':0.10},status='PROPOSED',approval_status='NOT APPROVED',seed=SEED,assigned=len(assigned),unassigned=sorted(set(options)-set(assigned)),no_eligible_candidates=sorted(n for n,x in options.items() if not x),counts=counts,pool_size=len(pool),vector_covered_pool=sum(w in vectors for w,_ in pool),max_drm_cache_delta=max_delta,drm_cache_vectors_compared=compared,libraries={'python':sys.version,'numpy':np.__version__},vector_sha256=sha(args.vectors),package_data_sha256=package_files,dependencies={d.metadata['Name']:d.version for d in importlib.metadata.distributions(path=[str(args.packages)])},output_sha256={p.name:sha(p) for p in [OUT/'foil_candidate_pool.json',OUT/'foil_screening.csv.gz',OUT/'inventory_and_proposed_foils.csv',OUT/'proposed_foil_vectors.npz']},lexical_exclusions_sha256=sha(OUT/'foil_lexical_exclusions.json'),code_sha256=sha(Path(__file__)))
    (OUT/'foil_generation.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({k:summary[k] for k in ['assigned','unassigned','no_eligible_candidates','pool_size']},indent=2))

if __name__=='__main__':
    main()
