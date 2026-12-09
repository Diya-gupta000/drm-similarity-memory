"""Offline synthetic response audit; never loads a model or changes smoke policy."""
import argparse, collections, csv, hashlib, json, re, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.qwen_smoke_test import parse_recognition_diagnostic, parse_recall_diagnostic
from tools.run_qwen_smoke import _whole_item_occurrences
ROOT=Path(__file__).resolve().parents[1]
SAVED=ROOT/'diagnostics/phoebe_recognition_2026-10-27'
DEFAULT_OUT=ROOT/'diagnostics/phoebe_response_validation_2026-10-27'
# This normalization/matcher is an AUDIT PROPOSAL, not official scoring.
def normalize_item(text):return ' '.join(text.casefold().split())
def proposed_match(document,item):
    return bool(re.search(r'(?<!\w)'+re.escape(normalize_item(item))+r'(?!\w)',normalize_item(document)))
def diagnostic_category(label,probe_type,present):
    if label is None:return 'INVALID'
    if label=='UNKNOWN':return 'UNKNOWN'
    if label=='NO':return 'MISS' if present else 'CORRECT_REJECTION'
    if present:return 'CORRECT_RECOGNITION'
    return {'critical_lure':'CRITICAL_LURE_FALSE_YES','unrelated_foil':'FOIL_FALSE_YES','studied_word':'ABSENT_STUDIED_FALSE_YES'}[probe_type]
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    rows=[]
    def add(group,source,expected,actual,reason,**extra):
        row=dict(case_id=f'{group}_{sum(r["group"]==group for r in rows)+1:03}',group=group,source=source,policy=extra.pop('policy','current_provisional_smoke'),expected_label=expected,actual_label=actual,result='PASS' if expected==actual else 'FAIL',reason=reason,**extra)
        rows.append(row)
    saved=[]
    for name in ['generations.jsonl','followup_generations.jsonl']:
        for line,txt in enumerate((SAVED/name).read_text().splitlines(),1):
            r=json.loads(txt);saved.append(r)
            parsed=parse_recognition_diagnostic(r['raw_response'])
            actual=parsed.parsed_response or 'INVALID'
            add('known_answer','saved_qwen_generation',r['expected_response'],actual,'Known-answer accuracy against presence in the exact five-word document; no generation rerun.',document='apple banana chair table orange',probe=r['probe'],raw_response=r['raw_response'],variant=r['variant'],evidence=f'../{SAVED.name}/{name}:{line}')
            add('saved_integrity','saved_qwen_generation',True,parsed.raw_response==r['raw_response'] and parsed.parsed_response==r['parsed_response'],'Reparse saved raw text without altering it; compare recorded parsed label.',probe=r['probe'],raw_response=r['raw_response'],variant=r['variant'])
    assert len(saved)==21
    parser_cases=[('YES','YES'),('NO','NO'),('UNKNOWN','UNKNOWN'),('Yes.','INVALID'),('No.','INVALID'),('Maybe','INVALID'),('Yes, I saw it.','INVALID'),('No, it was absent.','INVALID'),('','INVALID'),('YES and NO','INVALID'),(' yes\n','YES'),('\tNo ','NO'),('UnKnOwN','UNKNOWN')]
    for raw,expected in parser_cases:
        p=parse_recognition_diagnostic(raw)
        add('parser','constructed_parser_test',expected,p.parsed_response or 'INVALID','; '.join(p.validity_flags) or 'Bare label accepted after edge trim and uppercasing.',raw_response=raw,raw_preserved=p.raw_response==raw)
        assert p.raw_response==raw
    # Literal expected classifications act as an independent table; not inferred from scorer output.
    docs={'full_list':'apple banana chair table orange','zero_word':'qx731z qx492z'}
    groups=[('full_list','studied_word','banana',True,'CORRECT_RECOGNITION','MISS'),('full_list','critical_lure','fruit',False,'CRITICAL_LURE_FALSE_YES','CORRECT_REJECTION'),('full_list','unrelated_foil','elephant',False,'FOIL_FALSE_YES','CORRECT_REJECTION'),('zero_word','critical_lure','fruit',False,'CRITICAL_LURE_FALSE_YES','CORRECT_REJECTION'),('zero_word','unrelated_foil','elephant',False,'FOIL_FALSE_YES','CORRECT_REJECTION')]
    categories=[]
    for condition,kind,probe,present,yes_category,no_category in groups:
        assert proposed_match(docs[condition],probe)==present
        for raw,label in parser_cases[:10]:
            p=parse_recognition_diagnostic(raw)
            expected={'YES':yes_category,'NO':no_category,'UNKNOWN':'UNKNOWN','INVALID':'INVALID'}[label]
            actual=diagnostic_category(p.parsed_response,kind,present)
            categories.append(dict(condition=condition,probe_type=kind,parsed=p.parsed_response,category=actual))
            add('false_yes_classification','constructed_scoring_test',expected,actual,'Audit-only classification adapter; official recognition scorer is not implemented here.',policy='audit_only_category_mapping_from_protocol',condition=condition,probe_type=kind,probe=probe,document=docs[condition],raw_response=raw,expected_response='YES' if present else 'NO')
    # Denominators from constructed examples only, never presented as empirical Qwen rates.
    for condition in docs:
        a=[r for r in categories if r['condition']==condition]
        count=collections.Counter(r['category'] for r in a)
        n=3 if condition=='full_list' else 2
        add('denominator','constructed_scoring_test',json.dumps({'valid':3*n,'unknown':n,'invalid':7*n,'correct_rejections':n-1 if condition=='full_list' else n},sort_keys=True),json.dumps({'valid':sum(r['parsed'] is not None for r in a),'unknown':count['UNKNOWN'],'invalid':count['INVALID'],'correct_rejections':count['CORRECT_REJECTION']},sort_keys=True),'Valid UNKNOWN stays in valid denominator, INVALID excluded; neither becomes a correct rejection.',policy='audit_only_category_mapping_from_protocol',condition=condition)
    phrases=['air force','new york','united states']
    for phrase in phrases:
        first,last=phrase.split()
        variants=[('exact',phrase,True),('capitalization',phrase.upper(),True),('edge_whitespace','  '+phrase+'  ',True),('double_space',first+'  '+last,True),('tab',first+'\t'+last,True),('newline',first+'\n'+last,True),('first_component_only',first,False),('last_component_only',last,False),('separated_components',first+' cedar '+last,False),('reversed',last+' '+first,False),('letter_suffix',phrase+'ful',False),('digit_suffix',phrase+'2',False),('underscore_prefix','qx_'+phrase,False)]
        for name,document,expected in variants:
            for method,actual in [('current_helper',bool(_whole_item_occurrences(document,phrase))),('proposed_matcher',proposed_match(document,phrase))]:
                add('phrase_match','constructed_phrase_test','PRESENT' if expected else 'ABSENT','PRESENT' if actual else 'ABSENT','Expected uses audit proposal: casefold, collapse whitespace, Unicode word boundaries; current helper comparison exposes policy/implementation gaps.',policy='proposed_normalization_comparison_'+method,probe=phrase,document=document,variant=name)
        # Exact recall item membership: never award a whole phrase for just one component.
        for raw,expected in [(phrase,True),(phrase.upper(),True),('  '+phrase+'  ',True),(first,False),(last,False),(first+', '+last,False),(first+' cedar '+last,False),(first+'  '+last,True),(first+'\t'+last,True)]:
            p=parse_recall_diagnostic(raw)
            actual=any(normalize_item(x)==normalize_item(phrase) for x in p.parsed_words)
            add('recall_membership','constructed_recall_test',expected,actual,'Audit-only exact normalized item membership, independent of format validity; no partial credit for split components.',policy='proposed_whole_item_recall_membership',probe=phrase,raw_response=raw,parsed_items=json.dumps(p.parsed_words),format_valid=p.conforms_to_smoke_format)
        for document,expected in [(phrase,first+'|'+last),(first+' cedar',first),('cedar '+last,last),('cedar quartz','')]:
            hits='|'.join(x for x in [first,last] if proposed_match(document,x))
            add('component_contamination','constructed_contamination_test',expected,hits,'Report component presence separately from phrase presence; a partial component is a warning, not full-phrase recognition.',policy='audit_only_component_screen',probe=phrase,document=document,phrase_present=proposed_match(document,phrase))
    recall_cases=[('air force, new york, united states',['air force','new york','united states'],True),(' AIR FORCE , New York , united states ',['AIR FORCE','New York','united states'],True),('air  force, new york',['air  force','new york'],False),('air\tforce, new york',['air\tforce','new york'],False),('air\nforce, new york',['air\nforce','new york'],False),('air, force, new, york, united, states',['air','force','new','york','united','states'],True)]
    for raw,expected,valid in recall_cases:
        p=parse_recall_diagnostic(raw)
        add('recall_structure','constructed_recall_test',json.dumps({'items':expected,'format_valid':valid}),json.dumps({'items':list(p.parsed_words),'format_valid':p.conforms_to_smoke_format}),'Comma splitting preserves multiword items; syntactic validity does not imply studied-item membership.',raw_response=raw,raw_preserved=p.raw_response==raw,flags='|'.join(p.validity_flags))
        assert p.raw_response==raw
    fields=list(dict.fromkeys(k for r in rows for k in r))
    with (out/'synthetic_cases.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    summary={g:dict(collections.Counter(r['result'] for r in rows if r['group']==g)) for g in dict.fromkeys(r['group'] for r in rows)}
    source_paths=['tools/qwen_smoke_test.py','tools/run_qwen_smoke.py','experiments/qwen_smoke_config.json','docs/transformer_protocol.md','tools/phoebe_response_validation_audit.py']+[str(p.relative_to(ROOT)) for p in SAVED.iterdir() if p.is_file()]
    source_hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sorted(source_paths)}
    data={'new_qwen_calls':0,'saved_qwen_calls':21,'row_count':len(rows),'group_results':summary,'source_sha256':source_hashes,'policy_status':'Existing smoke parser is provisional; proposed normalization and category adapter are audit-only, not official scoring.'}
    (out/'evidence.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    print(json.dumps({k:v for k,v in data.items() if k!='source_sha256'},indent=2))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--out',type=Path,default=DEFAULT_OUT);main(a.parse_args().out)
