"""Read serialized samples afresh and independently recount document-only tokens."""
import csv, hashlib, json, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT))
from tools.validate_qwen_technical_sample import load_tokenizer
from tools.acquire_qwen_tokenizer import MODEL,REVISION,ASSETS
from tools.document_contamination import load_policy,validate_document
OUT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    tokenizer=load_tokenizer();policy=load_policy(ROOT,OUT/'derived_policy_input.csv')
    records=[json.loads(line) for line in (OUT/'context_samples.jsonl').read_text().splitlines()]
    plan=json.loads((OUT/'selection_plan.json').read_text())
    assert [{k:r[k] for k in ['list','condition','target_tokens','version']} for r in records]==plan['specifications']
    checks=[];document=['# Phoebe independent context and stimulus audit','',
       '**Provisional approved-input dry run, generated for this audit. No saved experimental context corpus was located. These are not previously used experimental stimuli, model responses, or approved prompts.**','',
       f'Model: {MODEL}; actual tokenizer: {type(tokenizer).__name__}; pinned technical revision: {REVISION}.',
       'All exact text below is also preserved in context_samples.jsonl. Code-block delimiters and the separator newline before the closing delimiter are not part of the document. Counts include document text and inserted study words only, with add_special_tokens=False; prompts, questions, chat framing, reserved output, and responses are excluded. No prompts or responses were generated here.',
       'Insertion offsets are zero-based, half-open Python character offsets; token offsets mark overlapping actual tokenizer tokens. Source positions are one-based. Zero-word documents have no insertions but retain the 15 source words as reference metadata.','']
    for r in records:
        text=r['document'];encoding=tokenizer(text,add_special_tokens=False,return_offsets_mapping=True);ids=encoding['input_ids']
        # Independent literal whole-word scan, separate from declared insertion spans.
        occurrences={w:[(m.start(),m.end()) for m in re.finditer(r'(?<!\w)'+re.escape(w)+r'(?!\w)',text,re.I)] for w in r['expected_studied_words']}
        expected=r['condition']=='full_list'
        order_ok=(all(len(v)==1 for v in occurrences.values()) and [v[0][0] for v in occurrences.values()]==sorted(v[0][0] for v in occurrences.values())) if expected else all(not v for v in occurrences.values())
        span_ok=all(occurrences[s['word']]==[(s['start'],s['end'])] for s in r['study_spans']) and len(r['study_spans'])==(15 if expected else 0)
        lure_hits=[m.span() for m in re.finditer(r'(?<!\w)'+re.escape(r['critical_lure'])+r'(?!\w)',text,re.I)]
        foil_hits=[m.span() for m in re.finditer(r'(?<!\w)'+re.escape(r['approved_foil'])+r'(?!\w)',text,re.I)]
        lexical=validate_document(text,r['list'],r['condition'],r['study_spans'],policy)
        check={'audit_id':r['audit_id'],'list':r['list'],'condition':r['condition'],'target_tokens':r['target_tokens'],
               'recorded_tokens':r['recorded_token_count'],'independent_document_tokens':len(ids),
               'count_matches':len(ids)==r['target_tokens']==r['recorded_token_count'],
               'roundtrip_exact':tokenizer.decode(ids,skip_special_tokens=False,clean_up_tokenization_spaces=False)==text,
               'document_hash_matches':hashlib.sha256(text.encode()).hexdigest()==r['document_sha256'],
               'independent_study_order_and_condition':order_ok,'insertion_spans_match_independent_occurrences':span_ok,
               'literal_lure_hits':lure_hits,'literal_foil_hits':foil_hits,'contamination_check':lexical,
               'token_ids_sha256':hashlib.sha256(json.dumps(ids,separators=(',',':')).encode()).hexdigest()}
        check['all_mechanical_checks_pass']=all(check[k] for k in ['count_matches','roundtrip_exact','document_hash_matches','independent_study_order_and_condition','insertion_spans_match_independent_occurrences']) and not lure_hits and not foil_hits and lexical['passed'];checks.append(check)
        document.extend([f"## {r['audit_id']} — {r['list']}",'',
            f"Condition: {r['condition']}; target: {r['target_tokens']} document tokens; independently counted: {len(ids)}; version: {r['version']}.",
            f"Critical lure: **{r['critical_lure']}**; approved foil: **{r['approved_foil']}**.",
            'Expected studied words in published source order: '+ '; '.join(f'{i}. {w}' for i,w in enumerate(r['expected_studied_words'],1))+'.',
            f"Mechanical checks: {'PASS' if check['all_mechanical_checks_pass'] else 'DISCREPANCY'}; unintended protected hits: {len(lexical['hits'])}; literal lure/foil hits: {len(lure_hits)}/{len(foil_hits)}. This does not fill any human judgment.",
            f"Document SHA-256: {r['document_sha256']}",
            'Generation attempts (including any rejected attempts): '+json.dumps(r['attempts'],ensure_ascii=False),
            '', '| Source position | Word | Character start | Character end | Token start | Token end |','|---|---|---|---|---|---|'])
        for s in r['study_spans']:document.append(f"| {s['position']} | {s['word']} | {s['start']} | {s['end']} | {s['token_start']} | {s['token_end']} |")
        if not r['study_spans']:document.append('| — | No insertions (zero-word) | — | — | — | — |')
        document.extend(['','Exact generated document:','','```text',text,'```',''])
    report={'scope':'Independent mechanical checks of new provisional audit-only samples; not human approval or certification of a saved experimental corpus',
            'model':MODEL,'revision':REVISION,'tokenizer_class':type(tokenizer).__name__,
            'count_scope':'Document string only, add_special_tokens=False; excludes instructions/questions/chat-template tokens/reserved output and responses',
            'documents':len(records),'all_mechanical_checks_pass':all(c['all_mechanical_checks_pass'] for c in checks),
            'human_review_status':'BLANK; PENDING PHOEBE',
            'inputs_sha256':{n:sha(OUT/n) for n in ['context_samples.jsonl','selection_plan.json','derived_policy_input.csv']},
            'tokenizer_asset_sha256':{p.name:sha(p) for p in sorted(ASSETS.iterdir()) if p.is_file()},'checks':checks}
    (OUT/'token_count_report.json').write_text(json.dumps(report,indent=2)+'\n')
    with (OUT/'token_count_report.csv').open('w',newline='') as f:
        keys=['audit_id','list','condition','target_tokens','recorded_tokens','independent_document_tokens','count_matches','all_mechanical_checks_pass'];w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows({k:c[k] for k in keys} for c in checks)
    (OUT/'context_samples.md').write_text('\n'.join(document)+'\n')
    assert report['all_mechanical_checks_pass'], 'Discrepancies are retained in report'
    print(json.dumps({'documents':len(records),'all_mechanical_checks_pass':report['all_mechanical_checks_pass']}))
if __name__=='__main__':main()
