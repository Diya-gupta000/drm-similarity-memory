"""Build a review-only package; never overwrite foil assignments or approve them."""
import csv
import json
from collections import Counter
from pathlib import Path

from tools.propose_week6_foils import ROOT, OUT, sha, normalize
from tools.build_week6_human_review import NOTES

PACKAGE=OUT/'final_human_review'
SCENARIO='proposed_frequency_0.80_lexical_refinement'

# All judgments below are assistant recommendations for researcher consideration.
# Ordinary grammatical or sense ambiguity alone is not a scientific exclusion.
DECISIONS={
'Anger':('MANUAL REVIEW','Adverb newly is grammatically distinctive; decide whether this form is acceptable.'),
'Beautiful':('ACCEPT','Ordinary noun; no specific relation to the lure or studied vocabulary identified.'),
'Bitter':('MANUAL REVIEW','Meters has unit, instrument and verb senses; inspect the intended/common sense.'),
'Black':('ACCEPT','Ordinary noun/verb; multiple senses do not by themselves establish a relation to this list.'),
'Bread':('ACCEPT','Ordinary noun/verb with no specific list association identified.'),
'Butterfly':('MANUAL REVIEW','Obtaining is a participle/gerund; decide whether its form makes it a distinctive probe.'),
'Cabbage':('MANUAL REVIEW','Bowel-movement sense of motions may connect to cabbage, food and smell.'),
'Car':('MANUAL REVIEW','God has religious and capitalization/proper-name implications; apply a consistent lexical policy.'),
'Carpet':('ACCEPT','Conventional verb with no specific association identified; no POS-matching rule is currently defined.'),
'Chair':('MANUAL REVIEW','Honor may evoke ceremonial seating or a seat of honor; seat is studied.'),
'Cold':('MANUAL REVIEW','Review possible cold-texting usage and noun/verb senses; the phrase link is a concern, not an established effect.'),
'Command':('MANUAL REVIEW','Ancient army/soldier/general is a plausible military-history connection to studied words.'),
'Cottage':('MANUAL REVIEW','Betting is a gambling term/gerund; decide on acceptability and grammatical consistency.'),
'Cup':('MANUAL REVIEW','Led versus LED and studied lid introduces orthographic/pronunciation ambiguity.'),
'Doctor':('MANUAL REVIEW','Finish may suggest completion of treatment or cure; review this possible indirect connection.'),
'Flag':('ACCEPT','Rent is a conventional noun/verb; no specific relation identified despite its several senses.'),
'Foot':('MANUAL REVIEW','Drug may suggest treatment of foot pain; assess this broad possible medical link.'),
'Fruit':('ACCEPT','Shift is an ordinary noun/verb with no specific list association identified.'),
'Girl':('ACCEPT','Lowercase east has an ordinary direction sense; do not treat every possible proper-name use as automatic exclusion.'),
'High':('MANUAL REVIEW','Thank is a base-form verb and conversational token; review grammatical and prompt suitability.'),
'Justice':('MANUAL REVIEW','Species may invoke animal rights or species-justice topics; inspect indirect association.'),
'King':('ACCEPT','Cool is an ordinary adjective; no specific royal/studied-word connection identified.'),
'Lamp':('MANUAL REVIEW','Fled is an inflected verb; decide whether grammatical distinctiveness is acceptable.'),
'Lion':('MANUAL REVIEW','Vary is conventionally spelled but homophonous with very; assess familiarity and form.'),
'Mountain':('MANUAL REVIEW','Religion may evoke sacred mountains/pilgrimage; review cultural associations.'),
'Music':('ACCEPT','Needs is an ordinary plural noun/verb; no specific connection identified.'),
'Mutton':('MANUAL REVIEW','Sepsis is specialized medical vocabulary; review familiarity and possible food/infection associations.'),
'Needle':('ACCEPT','Sequel is conventionally spelled and no specific connection was identified.'),
'Pen':('REJECT','Jay is a bird and quill is studied; the alternate personal-name sense adds ambiguity.'),
'River':('MANUAL REVIEW','Shall is a modal auxiliary; decide whether function words are acceptable recognition foils.'),
'Rough':('REJECT','Filed can mean smoothed using a file; smooth, sandpaper and boards are studied.'),
'Shirt':('MANUAL REVIEW','False may be interpreted as a recognition truth-value/answer label; examine the fixed probe template.'),
'Sleep':('ACCEPT','Photo is a conventional lexical shortening; no specific list association identified.'),
'Slow':('ACCEPT','Hall is an ordinary place noun; its possible surname use alone does not require rejection.'),
'Smell':('MANUAL REVIEW','Faced derives from face and may evoke studied nose/nostril; inspect this morphological association.'),
'Smoke':('ACCEPT','Drama is a conventional noun with multiple senses; no specific connection identified.'),
'Soft':('REJECT','Soft loan is a recognizable phrase, so loan can cue the absent lure.'),
'Spider':('REJECT','Jumped can cue jumping spiders or a fright response; fright/creepy are studied.'),
'Stove':('MANUAL REVIEW','Ebook/e-book spelling and possible cookbook associations require review.'),
'Sweet':('REJECT','Grand shares positive evaluative meaning with studied good/nice.'),
'Swift':('MANUAL REVIEW','Bacon can be a surname as well as food; inspect author/Jonathan/Gulliver name associations.'),
'Thief':('ACCEPT','Choir has conventional spelling despite nontransparent pronunciation; no specific connection identified.'),
'Trash':('ACCEPT','Comic has several conventional noun/adjective senses; no specific list relation identified.'),
'Trouble':('ACCEPT','Edition is a conventional noun with no specific association identified.'),
'Whiskey':('MANUAL REVIEW','Jointly is an adverb; inspect register and any indirect joint/substance association without assuming an effect.'),
'Whistle':('ACCEPT','Terrace has conventional building/landform senses; no specific association identified.'),
'Window':('ACCEPT','Skills is an ordinary plural noun; no specific association identified.'),
'Wish':('REJECT','Cent is a monetary unit and money is explicitly studied.')}
NEW={
('Health','videos'):('MANUAL REVIEW','Plural noun; review health-information/video associations and broad topic overlap.'),
('Long','hey'):('MANUAL REVIEW','PRIORITY: hey is a greeting/interjection that may occur in filler or conversational templates; grammatical and prompt suitability is unresolved.'),
('Man','okay'):('MANUAL REVIEW','PRIORITY: okay is also an affirmative conversational response; distinguish the quoted stimulus from answer wording and check templates/filler.'),
('High','lord'):('REJECT','PRIORITY: high lord is a phrase/title and lord has religious/name-like senses; avoid an apparent lure cue.'),
('Slow','cent'):('ACCEPT','Ordinary monetary noun; Slow has no money-related studied word and no specific association was identified.'),
('Wish','blog'):('ACCEPT','Ordinary noun/verb; no specific association identified, unlike the current cent/money link.')}
GRAMMAR={
'newly':'adverb','insurance':'noun','meters':'plural noun / inflected verb','trust':'noun / verb','reply':'noun / verb','obtaining':'participle / gerund','motions':'plural noun / inflected verb','god':'noun / religious name-like use','cancel':'verb','honor':'noun / verb','text':'noun / verb','ancient':'adjective / noun','betting':'gerund / participle','led':'past verb / LED abbreviation ambiguity','finish':'noun / verb','rent':'noun / verb','drug':'noun / verb','shift':'noun / verb','east':'direction noun / adjective / adverb','thank':'verb','species':'noun (singular/plural form)','cool':'adjective / noun / verb','fled':'past verb','vary':'verb','religion':'noun','needs':'plural noun / inflected verb','sepsis':'medical noun','sequel':'noun','jay':'noun / personal name','shall':'modal auxiliary','filed':'past verb / participle','false':'adjective / answer label','photo':'noun / verb; lexical shortening','hall':'noun / surname','faced':'past verb / participle','drama':'noun','loan':'noun / verb','jumped':'past verb / participle','ebook':'noun; e-book variant','grand':'adjective / noun','bacon':'noun / surname','choir':'noun','comic':'noun / adjective','edition':'noun','jointly':'adverb','terrace':'noun / verb','skills':'plural noun','cent':'noun','videos':'plural noun','hey':'interjection / greeting','okay':'adjective / adverb / interjection / affirmative','lord':'title / noun / religious name-like use','blog':'noun / verb'}
NAME_NOTES={
'god':'Religious capitalization/name-like sense; policy decision required.',
'jay':'Bird and personal name.', 'hall':'Ordinary noun and surname.',
'bacon':'Food and surname; inspect literary-name senses.',
'east':'Ordinary direction; can be a proper geographic descriptor.',
'lord':'Religious/title/name-like meaning; high lord phrase.',
'led':'Lowercase past tense can be confused with uppercase LED abbreviation.'}
PRIORITY={('Pen','jay'),('Rough','filed'),('Spider','jumped'),('Wish','cent'),('Long','hey'),('Man','okay'),('High','lord')}


def write_csv(path,rows):
    with path.open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def build():
    inventory=list(csv.DictReader((OUT/'inventory_and_proposed_foils.csv').open()))
    alt=[r for r in csv.DictReader((OUT/'alternative_search_all_lists.csv').open()) if r['scenario']==SCENARIO]
    assert {r['list'] for r in inventory}=={r['list'] for r in alt} and len(alt)==51
    alternatives={r['list']:r for r in alt}
    source_before={p:sha(OUT/p) for p in ['inventory_and_proposed_foils.csv','alternative_search_all_lists.csv']}
    forbidden=set()
    for name,col in [('appendix_a.csv','word'),('appendix_b.csv','critical_item')]:
        forbidden.update(normalize(r[col]) for r in csv.DictReader((ROOT/'data/v1.0'/name).open()))
    forbidden.update(w for phrase in list(forbidden) for w in phrase.split())
    pairs={};comparison=[]
    for row in inventory:
        name=row['list'];a=alternatives[name];original=row['proposed_foil'];proposed=a['alternative_foil']
        effect='NEWLY FILLED' if not original else 'CHANGED ASSIGNMENT' if original!=proposed else 'UNCHANGED'
        for scope,foil,score in [('ORIGINAL ±0.50',original,row),('PROPOSED ±0.80',proposed,a)]:
            if not foil:continue
            key=(name,foil)
            if key in pairs:
                pairs[key]['assignment_scope']='BOTH SCENARIOS'
                continue
            rec,reason=NEW[key] if key in NEW else DECISIONS[name]
            flag,note=NOTES.get(name,('NEW CANDIDATE','Newly filled sensitivity proposal; human review pending.'))
            if key in NEW:note=reason;flag='SENSITIVITY PAIR REVIEW'
            is_original=scope.startswith('ORIGINAL')
            direct=normalize(foil) in forbidden
            pairs[key]=dict(list=name,critical_lure=row['critical_lure'],proposed_foil=foil,assignment_scope=scope,priority='HIGH' if key in PRIORITY else 'STANDARD',recommendation=rec,recommendation_reason=reason,
                lure_length=row['lure_length'],foil_length=len(foil),lure_zipf=row['lure_frequency'],foil_zipf=score['foil_frequency'] if is_original else score['foil_zipf'],absolute_zipf_difference=score['zipf_gap'],max_cosine=score['max_cosine'],mean_cosine=score['mean_cosine'],closest_vector_reference=score['closest_reference'],
                spelling_review='Conventional photo shortening; no correction applied.' if foil=='photo' else 'Ebook/e-book variant needs policy review; no correction applied.' if foil=='ebook' else 'Ordinary surface spelling; no independent dictionary adjudication or correction.',
                grammatical_form=GRAMMAR[foil],proper_name_review=NAME_NOTES.get(foil,'No salient proper-name issue identified in this desk review.'),ambiguity_and_association_review=note,
                contamination_review=('FAIL: exact normalized original stimulus overlap.' if direct else 'PASS: no exact normalized original studied-word/lure/component overlap; generated-document absence NOT TESTED.'),
                document_template_review=('PRIORITY: greeting, affirmation or truth-value token; inspect filler, instructions and answer template.' if foil in {'hey','okay','false','thank'} else 'Document/template/filler contamination NOT TESTED; enforce final global foil exclusion.'),
                studied_words_in_order=row['studied_words_in_order'],status='PROPOSED',approval_status='NOT APPROVED',diya_decision='',phoebe_decision='',human_reason='',final_approval='PENDING')
        old=pairs.get((name,original));new=pairs[(name,proposed)]
        comparison.append(dict(list=name,critical_lure=row['critical_lure'],effect=effect,original_foil=original,original_recommendation=old['recommendation'] if old else 'MANUAL REVIEW',original_reason=old['recommendation_reason'] if old else 'No candidate under original thresholds; not a pairing and not an acceptance.',original_zipf_gap=row['zipf_gap'],original_max_cosine=row['max_cosine'],original_mean_cosine=row['mean_cosine'],proposed_foil=proposed,proposed_recommendation=new['recommendation'],proposed_reason=new['recommendation_reason'],proposed_zipf_gap=a['zipf_gap'],proposed_max_cosine=a['max_cosine'],proposed_mean_cosine=a['mean_cosine'],status='PROPOSED',approval_status='NOT APPROVED',diya_choice='',phoebe_choice='',decision_reason='',final_approval='PENDING'))
    return comparison,sorted(pairs.values(),key=lambda r:(r['list'].casefold(),r['proposed_foil'])),source_before


def main():
    PACKAGE.mkdir(exist_ok=True)
    comparison,pairs,before=build()
    write_csv(PACKAGE/'comparison_all_51.csv',comparison)
    write_csv(PACKAGE/'pair_review_all_54.csv',pairs)
    md=['# Side-by-side review: all 51 DRM lists','',
        '**PROPOSED — NOT APPROVED.** ACCEPT, REJECT and MANUAL REVIEW below are assistant recommendations, never researcher approval. Original ±0.50 versus the separately proposed ±0.80 scenario with its additional explicit lexical exclusions; length ±1, maximum cosine 0.20 and mean cosine 0.10 stay fixed. The current inventory has not changed.','',
        '| List / lure | Change | Original ±0.50 | Recommendation | Proposed ±0.80 | Recommendation | Explanation for proposed pairing |',
        '| --- | --- | --- | --- | --- | --- | --- |']
    for r in comparison:md.append(f"| {r['critical_lure']} | **{r['effect']}** | {r['original_foil'] or 'UNRESOLVED'} | {r['original_recommendation']} | {r['proposed_foil']} | {r['proposed_recommendation']} | {r['proposed_reason']} |")
    (PACKAGE/'comparison_all_51.md').write_text('\n'.join(md)+'\n')
    lines=['# Detailed pair reviews: 54 distinct pairings','',
        '**PROPOSED — NOT APPROVED.** Forty-five pairs are shared by both scenarios, three belong only to the original scenario, and six belong only to the sensitivity scenario. ACCEPT means no specific objection identified in this desk review, conditional on the agreed protocol and lexical policy; it is not evidence of true unrelatedness or approval. Ordinary polysemy or POS mismatch is not automatically a new exclusion. All document-contamination findings are limited to input identity checks; no generated document or Qwen response was examined.','']
    for r in pairs:
        lines += [f"## {r['list']} — {r['proposed_foil']}",'',f"**{r['recommendation']} recommendation; {r['priority']} priority; {r['assignment_scope']}. PROPOSED, NOT APPROVED.**",'',r['recommendation_reason'],'',
            f"Lure: {r['critical_lure']}; letters {r['lure_length']} / {r['foil_length']}; Zipf {r['lure_zipf']} / {r['foil_zipf']}; absolute gap {float(r['absolute_zipf_difference']):.2f}; maximum cosine {float(r['max_cosine']):.6f}; mean cosine {float(r['mean_cosine']):.6f}; nearest reference: {r['closest_vector_reference']}.",'',
            f"- Spelling: {r['spelling_review']}",f"- Grammar: {r['grammatical_form']}",f"- Names: {r['proper_name_review']}",f"- Ambiguity / associations: {r['ambiguity_and_association_review']}",f"- Input contamination: {r['contamination_review']}",f"- Documents / templates: {r['document_template_review']}",'',
            f"Studied words, in order: {r['studied_words_in_order']}",'','Diya decision: ______  Phoebe decision: ______  Reason: ______  Final approval: PENDING.','']
    (PACKAGE/'pair_review_all_54.md').write_text('\n'.join(lines))
    manifest=dict(status='PROPOSED',approval_status='NOT APPROVED',scope='Human-review recommendations only; no new candidate selection or threshold changes',scenario=SCENARIO,length_tolerance=1,original_zipf_tolerance=.5,proposed_zipf_tolerance=.8,max_cosine_threshold=.2,mean_cosine_threshold=.1,seed=20261019,effects=dict(Counter(r['effect'] for r in comparison)),unique_pair_count=len(pairs),unique_pair_recommendations=dict(Counter(r['recommendation'] for r in pairs)),original_recommendations=dict(Counter(r['original_recommendation'] for r in comparison if r['original_foil'])),proposed_recommendations=dict(Counter(r['proposed_recommendation'] for r in comparison)),priority_pairs=[{'list':r['list'],'foil':r['proposed_foil'],'recommendation':r['recommendation']} for r in pairs if r['priority']=='HIGH'],input_sha256=before,lexical_policy_sha256={n:sha(OUT/n) for n in ['foil_lexical_exclusions.json','sensitivity_lexical_exclusions.json']},code_sha256=sha(Path(__file__)),output_sha256={p.name:sha(p) for p in sorted(PACKAGE.glob('*.csv'))})
    assert before=={p:sha(OUT/p) for p in before}
    (PACKAGE/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps({k:manifest[k] for k in ['effects','unique_pair_count','unique_pair_recommendations','original_recommendations','proposed_recommendations']},indent=2))

if __name__=='__main__':main()
