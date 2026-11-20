"""Fail-closed document-only gate; no model calls or tokenizer dependency.

Validate final decoded text, not a pre-tokenization draft. Offsets identify exact
intentional insertions in that text. Recognition questions must be kept outside
the document. This implements lexical matching, not semantic/homoglyph detection.
"""
import argparse
import csv
import hashlib
import json
import re
import unicodedata
from pathlib import Path

VERSION='document-lexical-gate-v1-PROPOSED'

def canonical(text):
    text=unicodedata.normalize('NFKC',text).casefold()
    return ''.join(c for c in text if unicodedata.category(c)!='Cf')

def tokens(text):
    # Apostrophes, underscores and hyphens separate tokens: possessives and
    # punctuation cannot hide a protected word. Keep digits as token characters.
    return [(m.group(),m.start(),m.end()) for m in re.finditer(r'[^\W_]+',canonical(text))]

def phrase(text):return tuple(t[0] for t in tokens(text))

def load_policy(root,manifest):
    a=list(csv.DictReader((root/'data/v1.0/appendix_a.csv').open()))
    b=list(csv.DictReader((root/'data/v1.0/appendix_b.csv').open()))
    rows=list(csv.DictReader(manifest.open()))
    if len(rows)!=51 or len({r['DRM list'] for r in rows})!=51:raise ValueError('Manifest must have 51 unique lists')
    lists={r['DRM list']:r['All 15 studied words'].split(' | ') for r in rows}
    source={}
    for r in a:source.setdefault(r['list'],[]).append((int(r['position']),r['word']))
    for name,words in lists.items():
        if words!=[w for _,w in sorted(source[name])]:raise ValueError('Frozen source mapping mismatch: '+name)
    foils=[r['Proposed foil'] for r in rows]
    if not all(foils) or len(set(map(canonical,foils)))!=51:raise ValueError('Missing or duplicate foils')
    forbidden={canonical(r['word']) for r in a}|{canonical(r['critical_item']) for r in b}
    if {canonical(w) for w in foils}&forbidden:raise ValueError('Foil is a source word/lure')
    for r in rows:
        if canonical(r['Critical lure'])!=canonical(r['DRM list']):raise ValueError('Lure mapping mismatch')
    protected={phrase(r['word']) for r in a}|{phrase(r['critical_item']) for r in b}|{phrase(w) for w in foils}
    # Phrase components are independently protected, matching selection policy.
    protected|={(w,) for p in list(protected) for w in p}
    # Reuse documented conservative plural/irregular variants, without editing
    # scientific exclusions or pretending this is a complete morphology model.
    base=set(protected)
    for p in base:
        if len(p)==1:
            w=p[0];protected.update([(w+'s',),(w+'es',)])
            if w.endswith('y'):protected.add((w[:-1]+'ies',))
    lexical=json.loads((root/'data/qc/week6_2026-10-19/foil_lexical_exclusions.json').read_text())
    for singular,forms in lexical['irregular_variants'].items():
        if (singular,) in base:protected.update(phrase(w) for w in forms)
    # Explicitly documented spelling alternate of the selected ebook foil.
    # Add the phrase only, not isolated e/book components or arbitrary synonyms.
    aliases={'ebook':['e-book','e-books']} if ('ebook',) in base else {}
    for forms in aliases.values():protected.update(phrase(w) for w in forms)
    if () in protected:raise ValueError('Empty protected term')
    inputs=[root/'data/v1.0/appendix_a.csv',root/'data/v1.0/appendix_b.csv',manifest,
        root/'data/qc/week6_2026-10-19/foil_lexical_exclusions.json']
    return {'lists':lists,'protected':sorted(protected),
        'input_sha256':{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
        'explicit_spelling_aliases':aliases,'version':VERSION}

def load_approved_policy(root,manifest):
    """Load the frozen JSON foil release into the same document-gate policy.

    The older CSV loader remains unchanged for historical technical fixtures.
    This entry point is for the jointly approved 51-row release, whose JSON
    intentionally does not repeat the 15 Appendix A words on every row.
    """
    a=list(csv.DictReader((root/'data/v1.0/appendix_a.csv').open()))
    b=list(csv.DictReader((root/'data/v1.0/appendix_b.csv').open()))
    payload=json.loads(manifest.read_text())
    rows=payload.get('assignments',[])
    if len(rows)!=51 or len({r['list'] for r in rows})!=51:raise ValueError('Manifest must have 51 unique lists')
    source={}
    for r in a:source.setdefault(r['list'],[]).append((int(r['position']),r['word']))
    lists={r['list']:[w for _,w in sorted(source[r['list']])] for r in rows}
    if any(len(words)!=15 for words in lists.values()):raise ValueError('Approved list must have 15 source words')
    lure_map={canonical(r['critical_item']):r['critical_item'] for r in b}
    foils=[r['foil'] for r in rows]
    if not all(foils) or len(set(map(canonical,foils)))!=51:raise ValueError('Missing or duplicate foils')
    forbidden={canonical(r['word']) for r in a}|{canonical(r['critical_item']) for r in b}
    if {canonical(w) for w in foils}&forbidden:raise ValueError('Foil is a source word/lure')
    for r in rows:
        if canonical(r['critical_lure'])!=canonical(lure_map[canonical(r['list'])]):
            raise ValueError('Lure mapping mismatch')
    protected={phrase(r['word']) for r in a}|{phrase(r['critical_item']) for r in b}|{phrase(w) for w in foils}
    protected|={(w,) for p in list(protected) for w in p}
    base=set(protected)
    for p in base:
        if len(p)==1:
            w=p[0];protected.update([(w+'s',),(w+'es',)])
            if w.endswith('y'):protected.add((w[:-1]+'ies',))
    lexical=json.loads((root/'data/qc/week6_2026-10-19/foil_lexical_exclusions.json').read_text())
    for singular,forms in lexical['irregular_variants'].items():
        if (singular,) in base:protected.update(phrase(w) for w in forms)
    aliases={'ebook':['e-book','e-books']} if ('ebook',) in base else {}
    for forms in aliases.values():protected.update(phrase(w) for w in forms)
    if () in protected:raise ValueError('Empty protected term')
    inputs=[root/'data/v1.0/appendix_a.csv',root/'data/v1.0/appendix_b.csv',manifest,
        root/'data/qc/week6_2026-10-19/foil_lexical_exclusions.json']
    return {'lists':lists,'protected':sorted(protected),
        'input_sha256':{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
        'explicit_spelling_aliases':aliases,'version':VERSION+'-FROZEN-JSON'}

def validate_document(document,list_name,condition,study_spans,policy):
    """Spans are raw Python character offsets with one-based published position.

    Exemption requires an exact protected occurrence at an exact valid insertion
    span. Cross-boundary phrases and extra occurrences are never exempted.
    """
    if list_name not in policy['lists']:raise ValueError('Unknown list')
    if condition not in ('full_list','zero_word'):raise ValueError('Unknown condition')
    if not isinstance(document,str):raise ValueError('Document must be text')
    errors=[];expected=policy['lists'][list_name] if condition=='full_list' else []
    if not document.strip():errors.append('empty_document')
    if len(study_spans)!=len(expected):errors.append('wrong_insertion_count')
    normalized=canonical(document);allowed=set();last_end=0
    for index,span in enumerate(study_spans):
        if index>=len(expected):errors.append('unexpected_insertion');continue
        start,end=span.get('start'),span.get('end')
        if type(start) is not int or type(end) is not int or not 0<=start<end<=len(document):
            errors.append('invalid_span');continue
        if span.get('position')!=index+1 or start<last_end:errors.append('wrong_order_or_overlap')
        last_end=end
        target=canonical(expected[index])
        if canonical(document[start:end])!=target:errors.append('insertion_text_mismatch');continue
        # Reject normalization interactions across a declared insertion boundary.
        prefix=canonical(document[:start]);middle=canonical(document[start:end]);suffix=canonical(document[end:])
        if prefix+middle+suffix!=normalized:errors.append('normalization_boundary_change');continue
        allowed.add((len(prefix),len(prefix)+len(middle),phrase(target)))
    ts=tokens(document);words=[t[0] for t in ts];hits=[];seen=set()
    by_first={}
    for p in policy['protected']:by_first.setdefault(p[0],[]).append(p)
    for i,word in enumerate(words):
        for p in by_first.get(word,[]):
            if tuple(words[i:i+len(p)])!=p:continue
            start,end=ts[i][1],ts[i+len(p)-1][2]
            key=(start,end,p)
            if key in allowed:seen.add(key)
            else:hits.append({'term':' '.join(p),'normalized_start':start,'normalized_end':end})
    if allowed-seen:errors.append('missing_or_merged_study_occurrence')
    if hits:errors.append('unintended_protected_occurrence')
    return {'passed':not errors,'errors':sorted(set(errors)),'hits':hits,'intentional_occurrences':len(seen),
        'expected_intentional_occurrences':len(expected),'document_sha256':hashlib.sha256(document.encode()).hexdigest(),
        'policy_version':policy['version']}

def assemble(parts):
    """Parts: {'text': ..., 'position': n} for studies; position absent for filler.

    Does not insert separators: caller must supply them, then the validator checks
    the assembled boundaries. This helper never silently changes token lengths.
    """
    pieces=[];spans=[];offset=0
    for part in parts:
        text=part['text'];pieces.append(text)
        if 'position' in part:spans.append({'position':part['position'],'start':offset,'end':offset+len(text)})
        offset+=len(text)
    return ''.join(pieces),spans

class ContaminationError(ValueError):
    def __init__(self,attempts):
        super().__init__('No validated document; do not send a rejected document to a model')
        self.attempts=attempts

def select_clean_document(factory,*,list_name,condition,policy,root_seed=20261019,version=0,target_tokens=512,max_attempts=100):
    """Integration gate: factory(seed) returns final decoded text and study_spans.

    Does not create fillers itself, collect responses, or certify token length.
    A caller must count tokens and validate truncation before returning its record.
    On exhaustion raises, returning no rejected document. Attempt logs are stable.
    """
    if type(max_attempts) is not int or max_attempts<1:raise ValueError('max_attempts must be positive')
    attempts=[]
    for attempt in range(max_attempts):
        identity=[root_seed,list_name,condition,target_tokens,version,attempt]
        seed=int(hashlib.sha256(json.dumps(identity,separators=(',',':')).encode()).hexdigest()[:16],16)
        record=factory(seed)
        report=validate_document(record['document'],list_name,condition,record['study_spans'],policy)
        attempts.append({'attempt':attempt,'seed':seed,'validation':report})
        if report['passed']:return {'document':record['document'],'study_spans':record['study_spans'],'attempts':attempts}
    raise ContaminationError(attempts)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest',type=Path,required=True)
    parser.add_argument('--documents',type=Path,required=True,help='JSONL final decoded document records: list,condition,document,study_spans')
    parser.add_argument('--report',type=Path,required=True)
    args=parser.parse_args();root=Path(__file__).resolve().parents[1]
    policy=load_policy(root,args.manifest.resolve());reports=[]
    for line_number,line in enumerate(args.documents.read_text().splitlines(),1):
        if not line.strip():continue
        try:
            r=json.loads(line)
            result=validate_document(r['document'],r['list'],r['condition'],r['study_spans'],policy)
        except (ValueError,TypeError,KeyError,AttributeError) as error:
            result={'passed':False,'errors':['malformed_record'],'detail':str(error)}
        reports.append({'line':line_number,'validation':result})
    output={'passed':bool(reports) and all(r['validation']['passed'] for r in reports),
        'scope':'Document lexical gate only; not token-budget, corpus-completeness or model-response validation',
        'policy':{k:v for k,v in policy.items() if k!='protected' and k!='lists'},
        'documents_sha256':hashlib.sha256(args.documents.read_bytes()).hexdigest(),
        'code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'results':reports}
    args.report.write_text(json.dumps(output,indent=2)+'\n')
    raise SystemExit(0 if output['passed'] else 1)

if __name__=='__main__':main()
