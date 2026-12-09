"""Version the provisionally requested all51 assignment; no scientific approval."""
import csv
import json
from pathlib import Path
import numpy as np
from tools.propose_week6_foils import ROOT,OUT,sha,normalize

SOURCE=OUT/'policy_comparison_2026-10-20'
DEST=OUT/'provisional_51_2026-10-20'
FLAGS={
 'Long':'PRIORITY: app is a lexicalized shortening (application; also appetizer); shorthand allowance remains PROPOSED.',
 'Man':'PRIORITY: cent is a monetary-unit noun, homophonous with scent/sent; confirm no personal association. Zipf gap 0.99.',
 'Slow':'PRIORITY: hall is a room/corridor noun and possible surname; generic movement/traffic association merits confirmation.',
 'High':'PRIORITY: funny has humorous/odd senses; high can refer to intoxication or mood. Indirect sense judgment requires personal review.',
 'Cottage':'Betting is a lexicalized activity noun/gerund; confirm the proposed grammatical-form policy.',
 'Stove':'Ebook is a closed compound with a shortened e- form; e-book is an alternative spelling. Generic cookbook/media association needs review.',
 'Cold':'Text may occur in prompts/instructions; cold-texting is an indirect possible phrase. Actual document/template occurrences unchecked.',
 'Doctor':'Finish is noun/base verb; completing a treatment/cure is a generic indirect link, judged weak in desk review.',
 'Foot':'Drug has a generic body-part treatment association; verify against foot/ankle/knee and mouth senses.',
 'Justice':'Species may evoke animal rights; indirect connection to right/law/fair judged weak, not empirically ruled out.',
 'Health':'Artists is a plural noun; generic health/art-therapy contexts are possible. Approve plural policy consistently.',
 'Bitter':'Meters is a plural unit noun/base-verb form; accept plurality consistently rather than assuming POS matching.',
 'Window':'Skills is a plural noun; generic computer/window-interface skill associations are possible.',
 'Bread':'Reply is noun/base verb and can appear in response instructions; check actual templates.',
 'River':'Album has music/photo/book senses; no specific water-list relation identified.',
 'Music':'Fuel is noun/base verb; music fuels emotion is a generic metaphor rather than a specific instrument/melody link.',
 'Mountain':'Database is a computing noun; broad mountain-information content is possible but not a specific thematic link.',
 'Car':'Era is a time-period noun; ordinary car-era contexts are generic. Replaces the religious/name reading of god.',
 'Chair':'Ocean is a geographical noun; no specific sitting/furniture association identified.',
 'Smell':'Logic is an abstract noun; no face/nose link identified. Replaces inflected faced.',
 'Swift':'Clerk is an occupation noun; inspect surname readings without rejecting all common nouns that can be names.',
 'Mutton':'Stylus is an object noun; device/technical familiarity is not independently matched.',
 'Pen':'Ton is a unit noun; confirm unit vocabulary policy consistent with meters and cent.',
 'Soft':'Mile is a unit noun; generic figurative uses possible. Avoids soft-loan phrase.',
 'Sweet':'Coast is noun/base verb; multiple ordinary senses should be reviewed.',
 'Girl':'East is direction/noun/adjective and can be a name; dominant directional meaning judged suitable.',
 'King':'Cool has temperature, calm and approval senses; review evaluative polysemy.',
 'Wish':'Blog is a conventional lexicalized shortening of weblog; confirm the same shorthand policy as app/ebook.',
}

def main():
    DEST.mkdir(exist_ok=True)
    comparison=json.loads((SOURCE/'comparison_data.json').read_text())
    scores=json.loads((SOURCE/'selected_scores.json').read_text())
    cache=np.load(SOURCE/'vectors.npz',allow_pickle=False);vectors=dict(zip(cache['tokens'],cache['vectors']))
    foils=[];rows=[]
    for r in comparison:
        name=r['DRM list'];w=r['Preferred ±1.00 proposed foil'];foils.append(w)
        refs=[r['Critical lure']]+[normalize(t) for t in r['All 15 studied words'].split(' | ')]
        values=np.array([vectors[w]@vectors[t] for t in refs]);s=scores[name]
        assert s['length_gap']<=1 and s['zipf_gap']<=1 and values.max()<=.2 and values.mean()<=.1
        assert abs(values.max()-s['max_cosine'])<1e-12 and abs(values.mean()-s['mean_cosine'])<1e-12
        rows.append({'DRM list':name,'All 15 studied words':r['All 15 studied words'],'Critical lure':r['Critical lure'],
            'Proposed foil':w,'Word-length difference':s['length_gap'],'Zipf frequency difference':s['zipf_gap'],
            'Maximum GloVe cosine':s['max_cosine'],'Mean GloVe cosine':s['mean_cosine'],
            'Lexical review flags':FLAGS.get(name,'Review all ordinary senses and possible names; no specific salient association identified in prior desk review. Actual filler/template contamination remains unchecked.'),
            'Desk recommendation':'ACCEPT recommendation only; NOT APPROVED',
            'Selection explanation':r['Explanation'],
            'Resource source':'wordfreq 3.1.1 English large; Stanford GloVe 6B 300d; seed 20261019',
            'Numerical screening':'PASS under PROPOSED ±1.00 / ±1 letter / max≤0.20 / mean≤0.10',
            'Policy status':'Uniform ±1.00 and conventional lexicalized shortenings: PROPOSED, NOT APPROVED',
            'Final approval status':'PROPOSED — READY FOR JOINT SCIENTIFIC REVIEW; NOT APPROVED; NOT FROZEN',
            'Final human approval':'','Final human explanation':''})
    assert len(rows)==len(set(foils))==51
    assert {r['DRM list']:r['Proposed foil'] for r in rows if r['DRM list'] in ['Long','Man','Slow']}=={'Long':'app','Man':'cent','Slow':'hall'}
    a=list(csv.DictReader((ROOT/'data/v1.0/appendix_a.csv').open()))
    b=list(csv.DictReader((ROOT/'data/v1.0/appendix_b.csv').open()))
    forbidden={normalize(r['word']) for r in a}|{normalize(r['critical_item']) for r in b}
    assert not {normalize(w) for w in foils}&forbidden
    for r in rows:
        words=[x['word'] for x in sorted((x for x in a if x['list']==r['DRM list']),key=lambda x:int(x['position']))]
        assert words==r['All 15 studied words'].split(' | ') and len(words)==15
    (DEST/'manifest_data.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
    summary={'rows':51,'unique_foils':51,'all_numerical_pass':True,'approval':'NONE; user provisionally selected assignments only',
        'policy':{'zipf_gap':1.0,'length_gap':1,'max_cosine':.2,'mean_cosine':.1,'conventional_lexicalized_shortenings':'PROPOSED; NOT APPROVED'},
        'changed_from_prior_080':['Long','Man','Slow'],'seed':20261019,
        'maximum_observed_zipf_gap':max(r['Zipf frequency difference'] for r in rows),
        'source_sha256':{str(p.relative_to(ROOT)):sha(p) for p in [SOURCE/'comparison_data.json',SOURCE/'selected_scores.json',SOURCE/'vectors.npz',
            OUT/'proposed_final_51_foils.csv',OUT/'foil_lexical_exclusions.json',OUT/'sensitivity_lexical_exclusions.json',ROOT/'data/v1.0/appendix_a.csv',ROOT/'data/v1.0/appendix_b.csv']},
        'code_sha256':sha(Path(__file__))}
    (DEST/'validation_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({k:summary[k] for k in ['rows','unique_foils','all_numerical_pass','approval']},indent=2))

if __name__=='__main__':main()
