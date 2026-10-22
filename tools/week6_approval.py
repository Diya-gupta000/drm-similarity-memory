"""Explicit local human decisions and a fail-closed, opt-in manifest export.

No inference, candidate search, automatic approval or source-data mutation.
This records local reviewer attestations; it is not identity authentication.
"""
import argparse
import copy
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parents[1]
Q=ROOT/'data/qc/week6_2026-10-19'
SOURCE=Q/'final_pos_review_2026-10-21/final_manifest_data.json'
HANDOFF=Q/'approval_handoff_2026-10-21'
DEFAULT_RECORDS=HANDOFF/'approval_records.json'
REVIEWERS=('Phoebe','Diya')
POLICIES={
 'strict_pos':'Strict matching to the explicitly chosen intended POS; no per-list POS fallback.',
 'length':'Absolute word-length gap <=1 letter, unchanged.',
 'frequency':'Uniform absolute wordfreq 3.1.1 Zipf gap <=1.00; no sensitivity expansion adopted.',
 'max_cosine':'GloVe 6B 300d max cosine <=0.20 across critical lure plus all 15 studied words.',
 'mean_cosine':'GloVe mean cosine <=0.10 across the same 16 words, retaining negative cosines.',
 'lexical_exclusions':'All 55-list studied/lure words, components, documented variants and both literal exclusion files; no name-only or rare-sense rescue.',
 'forms':'Ordinary base/singular or mass nouns, base verbs and positive adjectives; common mixed-POS words allowed in the intended sense; no unreviewed plural/gerund exception.',
 'shortenings':'Allow conventional dictionary lexicalizations in the intended sense, including blog/ebook; preserve explicit exclusions and check aliases. This does not restore a rejected pairing.',
 'coarse_pos':'Coarse POS matching is sufficient despite documented count/mass, gradability, syntax and POS-specific-frequency limitations.',
 'long_content_pos':'Uniform lexical clarification permits considering ordinary dictionary content-POS senses despite additional conversational uses; okay still needs separate pairing approval. No conversational-only/name-only token or literal excluded word is admitted.',
 'pos_Command':'Command: noun, an order; verb/action cues remain documented.',
 'pos_Sleep':'Sleep: noun, state/activity; verb reading remains documented.',
 'pos_Smell':'Smell: noun, odor/sensation; verb and smell-test concerns remain documented.',
 'pos_Smoke':'Smoke: noun, airborne substance; activity-verb reading remains documented.',
 'pos_Whistle':'Whistle: noun, sound/signal/instrument; action-verb reading remains documented.',
 'pos_Wish':'Wish: verb, desire/action. Explicit proposed change from prior noun; blog has common verb use.',
 'pos_Swift':'Swift: adjective, speed. Jonathan/Gulliver/author cues remain; no claim of exclusive source POS.',
 'schedule_verified':'The actual separate revised ASI schedule has been compared with the research plan and transformer specification: 51 lists, 15-word/zero-word, 512/2048/4096, 10 filler versions, 9180 calls. Attached evidence and comparison note are required.',
}


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for part in iter(lambda:stream.read(1048576),b''):h.update(part)
    return h.hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()


def source_context():
    return {'source_sha256':sha(SOURCE),'rows':json.loads(SOURCE.read_text()),'policies':POLICIES,'expected_count':51}


def blank_decision():return {'decision':'','reason':'','target_digest':''}


def new_records(context):
    return {'schema_version':1,'source_manifest_sha256':context['source_sha256'],
        'reviewers':list(REVIEWERS),'policies':{key:{'statement':text,**{who:blank_decision() for who in REVIEWERS}} for key,text in context['policies'].items()},
        'assignments':{r['DRM list']:{'critical_lure':r['Critical lure'],'intended_pos':r['Recommended intended POS'],
            'original_proposed_foil':r['Proposed foil'],'original_recommendation':r['Review recommendation'],
            'selected_foil':r['Proposed foil'],'selection_reason':'',**{who:blank_decision() for who in REVIEWERS}} for r in context['rows']},
        'schedule_evidence':None,'history':[]}


def schedule_state(records):
    evidence=records.get('schedule_evidence')
    if not evidence:return None
    result=copy.deepcopy(evidence)
    for key in ['schedule','research_plan','transformer_specification']:
        item=result.get(key,{})
        path=Path(item.get('path',''))
        result[key]={**item,'observed_sha256':sha(path) if path.is_file() else 'MISSING'}
    return result


def target_digest(records,scope,item,context):
    if scope=='policy':
        value={'policy':item,'statement':context['policies'][item]}
        if item=='schedule_verified':value['evidence']=schedule_state(records)
    else:
        row=records['assignments'][item]
        value={'list':item,'source':context['source_sha256'],'lure':row['critical_lure'],
            'intended_pos':row['intended_pos'],'foil':row['selected_foil'],'selection_reason':row['selection_reason'],
            'selection_policies':context['policies']}
    return digest(value)


def append_event(records,action,**fields):
    records['history'].append({'at_utc':datetime.now(timezone.utc).isoformat(),'action':action,**fields})


def record_decision(records,scope,item,who,decision,reason,context):
    if who not in REVIEWERS or decision not in {'approve','reject','defer'}:raise ValueError('Use an explicit reviewer and approve/reject/defer.')
    mapping=records['policies'] if scope=='policy' else records['assignments']
    if item not in mapping:raise ValueError('Unknown decision item: '+item)
    modified=scope=='assignment' and mapping[item]['selected_foil']!=mapping[item]['original_proposed_foil']
    if (decision=='reject' or modified) and not reason.strip():raise ValueError('Written reason required for rejection or a modified assignment.')
    if scope=='assignment' and decision=='approve' and not mapping[item]['selected_foil']:raise ValueError('Cannot approve an unresolved blank foil.')
    if scope=='policy' and item=='schedule_verified' and decision=='approve':
        if not records.get('schedule_evidence'):raise ValueError('Attach the actual schedule and a comparison note first.')
        if not reason.strip():raise ValueError('Each reviewer must state why the attached schedule is the authoritative revised version.')
    value={'decision':decision,'reason':reason,'target_digest':target_digest(records,scope,item,context)}
    append_event(records,'decision',scope=scope,item=item,reviewer=who,previous=copy.deepcopy(mapping[item][who]),value=value)
    mapping[item][who]=value


def select_foil(records,name,foil,reason):
    if not reason.strip():raise ValueError('A written reason is required for a selection change.')
    row=records['assignments'][name]
    allowed={row['original_proposed_foil']}
    if name=='Long':allowed.add('okay')
    if foil not in allowed:raise ValueError('Only the reviewed proposal or conditional Long-okay can be selected here; other changes require a new documented scientific review.')
    append_event(records,'selection',item=name,previous=row['selected_foil'],selected=foil,reason=reason)
    row['selected_foil']=foil;row['selection_reason']=reason
    # Do not delete previous decisions: their target digests become stale.


def attach_schedule(records,path,note,version):
    path=Path(path).resolve()
    if not path.is_file() or path.stat().st_size==0 or not note.strip() or not version.strip():raise ValueError('An actual nonempty schedule, version label and written comparison note are required.')
    files={'schedule':path,'research_plan':ROOT/'docs/project_plan.md','transformer_specification':ROOT/'docs/transformer_protocol_review.md'}
    if path in [files['research_plan'],files['transformer_specification']]:raise ValueError('The separate revised schedule cannot be replaced with the plan/specification.')
    evidence={key:{'path':str(p),'sha256':sha(p)} for key,p in files.items()}
    evidence['comparison_note']=note
    evidence['version_label']=version
    append_event(records,'schedule_evidence',previous=records.get('schedule_evidence'),value=evidence)
    records['schedule_evidence']=evidence


def review_errors(records,context,screen):
    """Generic decision gate; tests supply invented contexts, never real approvals."""
    errors=[];scores={}
    expected={r['DRM list']:r for r in context['rows']}
    if records.get('source_manifest_sha256')!=context['source_sha256']:errors.append('Source proposal checksum changed.')
    if len(expected)!=context['expected_count'] or set(records.get('assignments',{}))!=set(expected):errors.append('Assignment list identities/count do not match source.')
    if records.get('reviewers')!=list(REVIEWERS):errors.append('Separate Phoebe and Diya records are required.')
    if set(records.get('policies',{}))!=set(context['policies']):errors.append('Policy identities differ from the proposed policy record.')
    if errors:return errors,scores
    for key,statement in context['policies'].items():
        if records['policies'][key].get('statement')!=statement:errors.append('Policy text changed without a new reviewed policy: '+key)
    used=[]
    for name,original in expected.items():
        row=records['assignments'][name]
        for key,value in [('critical_lure',original['Critical lure']),('intended_pos',original['Recommended intended POS']),('original_proposed_foil',original['Proposed foil']),('original_recommendation',original['Review recommendation'])]:
            if row.get(key)!=value:errors.append('Original recommendation/identity was modified: '+name+'/'+key)
        word=row.get('selected_foil','')
        allowed={original['Proposed foil']}|({'okay'} if name=='Long' else set())
        if word not in allowed:errors.append('Unreviewed replacement requires a new scientific review: '+name)
        if not word:errors.append('Unresolved foil: '+name)
        else:
            used.append(word.casefold())
            try:scores[name]=screen(original,word)
            except (ValueError,KeyError) as error:errors.append('Screening failed '+name+': '+str(error))
        if word!=original['Proposed foil'] and not row.get('selection_reason','').strip():errors.append('Modified selection needs a written reason: '+name)
    if len(used)!=len(set(used)):errors.append('Foils are not globally unique.')
    if 'schedule_verified' in context['policies']:
        evidence=schedule_state(records)
        if not evidence:errors.append('Separate revised schedule and comparison evidence missing.')
        else:
            if not evidence.get('comparison_note','').strip():errors.append('Schedule comparison note missing.')
            if not evidence.get('version_label','').strip():errors.append('Authoritative revised schedule version label missing.')
            for key in ['schedule','research_plan','transformer_specification']:
                if evidence[key].get('sha256')!=evidence[key].get('observed_sha256'):errors.append('Schedule/comparison source changed or missing: '+key)
    for scope,mapping in [('policy',records['policies']),('assignment',records['assignments'])]:
        for item,row in mapping.items():
            modified=scope=='assignment' and row['selected_foil']!=row['original_proposed_foil']
            for who in REVIEWERS:
                decision=row.get(who,{})
                value=decision.get('decision','')
                if value not in {'','approve','reject','defer'}:errors.append('Invalid decision '+scope+'/'+item+'/'+who)
                if value!='approve':errors.append('Pending/rejected/deferred '+scope+'/'+item+'/'+who)
                if value and decision.get('target_digest')!=target_digest(records,scope,item,context):errors.append('Stale or unbound decision '+scope+'/'+item+'/'+who)
                if value and (value=='reject' or modified) and not decision.get('reason','').strip():errors.append('Reason required '+scope+'/'+item+'/'+who)
                if scope=='policy' and item=='schedule_verified' and value=='approve' and not decision.get('reason','').strip():errors.append('Schedule authority attestation missing: '+who)
    return errors,scores


def numeric_screener():
    """Recheck only recorded selections; never generate or rank candidate foils."""
    import numpy as np
    source_provenance=json.loads((SOURCE.parent/'provenance.json').read_text())
    for name,h in source_provenance['source_sha256'].items():
        if sha(ROOT/name)!=h:raise ValueError('Screening resource changed: '+name)
    pool=dict(json.loads((Q/'foil_candidate_pool.json').read_text()))
    candidates=json.load(gzip.open(Q/'policy_comparison_2026-10-20/numerical_candidates_100.json.gz','rt'))
    zip_path=ROOT/'data/embeddings/.cache/week6-wordnet/wordnet.zip'
    with zipfile.ZipFile(zip_path) as z:
        pos_words={p:{line.split()[0] for line in z.read('wordnet/index.'+p).decode().splitlines() if line and not line.startswith(' ')} for p in ['noun','adj','verb']}
    cache=np.load(Q/'final_resolution_2026-10-20/vectors.npz',allow_pickle=False)
    vectors=dict(zip(cache['tokens'],cache['vectors']))
    with (ROOT/'data/v1.0/appendix_a.csv').open() as f:forbidden={r['word'].casefold() for r in csv.DictReader(f)}
    with (ROOT/'data/v1.0/appendix_b.csv').open() as f:forbidden.update(r['critical_item'].casefold() for r in csv.DictReader(f))
    forbidden.update(w for phrase in list(forbidden) for w in phrase.split())
    variants=set(forbidden)
    for word in forbidden:
        variants.update([word+'s',word+'es'])
        if word.endswith('y'):variants.add(word[:-1]+'ies')
    lexical=json.loads((Q/'foil_lexical_exclusions.json').read_text())
    variants.update(lexical['excluded']);variants.update(json.loads((Q/'sensitivity_lexical_exclusions.json').read_text())['excluded'])
    for singular,forms in lexical['irregular_variants'].items():
        if singular in forbidden:variants.update(forms)
    def screen(row,word):
        name=row['DRM list'];pos=row['Recommended intended POS']
        if word in variants:raise ValueError('Protected or excluded word.')
        if word not in pos_words[pos] and not (word=='ebook' and pos=='noun'):raise ValueError('Documented intended POS mismatch.')
        refs=[row['Critical lure']]+[w.casefold() for w in row['All 15 studied words'].split(' | ')]
        values=np.array([vectors[word]@vectors[t] for t in refs])
        prior=next((s for s in candidates[name] if s['candidate']==word),None)
        if prior is None:raise ValueError('Not in the existing numerically screened pool.')
        length=abs(len(word)-len(refs[0]));gap=round(abs(pool[word]-prior['lure_zipf']),6)
        if length>1 or gap>1 or values.max()>.2 or values.mean()>.1:raise ValueError('Unchanged numerical threshold failure.')
        return {'length_gap':length,'zipf_gap':gap,'max_cosine':float(values.max()),'mean_cosine':float(values.mean())}
    return screen


def validate(records,context):
    errors,scores=review_errors(records,context,numeric_screener())
    # Protect frozen inputs, results and previous reviewer/scientific artifacts.
    for filename,h in json.loads((SOURCE.parent/'preservation_baseline.json').read_text()).items():
        path=Path(filename)
        if sha(path if path.is_absolute() else ROOT/path)!=h:errors.append('Protected source changed: '+filename)
    return {'ready':not errors,'status':'READY FOR EXPLICIT EXPORT' if not errors else 'BLOCKED; NO APPROVAL OR FREEZE',
        'assigned_foils':sum(bool(r['selected_foil']) for r in records['assignments'].values()),
        'issues':errors,'scores':scores}


def emit_approved(records,report,output):
    if not report['ready']:raise ValueError('No manifest emitted: joint decisions, schedule evidence or screening incomplete.')
    output=Path(output).resolve()
    if any(output.is_relative_to(ROOT/p) for p in ['data/v1.0','results']):raise ValueError('Never write approved proposals into frozen human inputs/results.')
    manifest={'status':'JOINTLY APPROVED BY RECORDED HUMAN DECISIONS','source_manifest_sha256':records['source_manifest_sha256'],
        'approval_records_sha256':digest(records),'policies':records['policies'],'schedule_evidence':records['schedule_evidence'],
        'assignments':[dict(list=name,critical_lure=row['critical_lure'],intended_pos=row['intended_pos'],foil=row['selected_foil'],
            scores=report['scores'][name],Phoebe=row['Phoebe'],Diya=row['Diya']) for name,row in records['assignments'].items()]}
    with output.open('x') as stream:stream.write(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')


def save(records,path):Path(path).write_text(json.dumps(records,indent=2,ensure_ascii=False)+'\n')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--records',type=Path,default=DEFAULT_RECORDS)
    sub=p.add_subparsers(dest='action',required=True)
    sub.add_parser('init',help='Create blank records only; refuses overwrite.')
    d=sub.add_parser('decide',help='Record a decision explicitly supplied by that human; no automatic approvals.')
    d.add_argument('--scope',choices=['policy','assignment'],required=True);d.add_argument('--id',required=True)
    d.add_argument('--reviewer',choices=REVIEWERS,required=True);d.add_argument('--decision',choices=['approve','reject','defer'],required=True);d.add_argument('--reason',default='')
    s=sub.add_parser('select',help='Record reviewed selection, currently conditional Long-okay only beyond existing selections.')
    s.add_argument('--list',required=True);s.add_argument('--foil',required=True);s.add_argument('--reason',required=True)
    a=sub.add_parser('attach-schedule');a.add_argument('--path',type=Path,required=True);a.add_argument('--comparison-note',required=True);a.add_argument('--version',required=True)
    v=sub.add_parser('validate',help='Read-only unless an explicit, fully gated export is requested.')
    v.add_argument('--emit-approved',type=Path);v.add_argument('--report',type=Path)
    args=p.parse_args();context=source_context()
    try:
        if args.action=='init':
            args.records.parent.mkdir(parents=True,exist_ok=True)
            with args.records.open('x') as stream:stream.write(json.dumps(new_records(context),indent=2)+'\n')
            print('Blank records created; no decisions approved.');return
        records=json.loads(args.records.read_text())
        if records['source_manifest_sha256']!=context['source_sha256']:raise ValueError('Original proposal changed; prepare a separately reviewed handoff.')
        if args.action=='decide':record_decision(records,args.scope,args.id,args.reviewer,args.decision,args.reason,context)
        elif args.action=='select':select_foil(records,args.list,args.foil,args.reason)
        elif args.action=='attach-schedule':attach_schedule(records,args.path,args.comparison_note,args.version)
        else:
            report=validate(records,context)
            if args.report:
                if args.report.exists():raise ValueError('Report path already exists; preserve existing evidence.')
                args.report.write_text(json.dumps(report,indent=2)+'\n')
            if args.emit_approved:emit_approved(records,report,args.emit_approved)
            print(json.dumps({k:v for k,v in report.items() if k!='scores'},indent=2))
            raise SystemExit(0 if report['ready'] else 2)
        save(records,args.records);print('Explicit decision/selection recorded; no manifest approved or frozen automatically.')
    except (ValueError,KeyError,FileExistsError,OSError) as error:p.exit(2,str(error)+'\n')


if __name__=='__main__':main()
