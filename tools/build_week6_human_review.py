"""Create a pending human-review worksheet; never edit scientific assignments."""
import csv
from tools.propose_week6_foils import OUT

# Assistant desk-review hypotheses based on the visible words, not validated
# judgments by Diya/Phoebe and not replacements for their independent reviews.
NOTES={
'Anger':('FORM','Adverb newly; consider whether its grammatical form makes it a distinctive probe.'),
'Beautiful':('NONE IDENTIFIED','No specific connection identified in desk review; insurance has multiple coverage senses.'),
'Bitter':('AMBIGUITY','Meters can be measuring devices or units, or the verb meters; review sense and spelling familiarity.'),
'Black':('AMBIGUITY','Trust can be belief, a verb, or a financial entity; review intended common sense.'),
'Bread':('FORM','Reply can be a noun or verb; no specific list association identified.'),
'Butterfly':('FORM','Obtaining is an inflected verb; lexical/grammatical distinctiveness needs review.'),
'Cabbage':('POSSIBLE ASSOCIATION','Motions can refer to bowel movements; cabbage/food/soup/smell may evoke digestion. This is a possible contextual link, not a validated association.'),
'Car':('SENSITIVITY / AMBIGUITY','God is religious vocabulary and normally capitalized in some senses; check acceptability and proper-name policy.'),
'Carpet':('FORM','Cancel is a verb; no specific list association identified.'),
'Chair':('POSSIBLE ASSOCIATION','Honor can occur in ceremonial seating or a seat of honor; seat is a studied word.'),
'Cold':('POSSIBLE PHRASE / AMBIGUITY','Text can be a noun or verb; review possible cold-texting phrase and whether it evokes the lure.'),
'Command':('POSSIBLE ASSOCIATION','Ancient army/soldier/general is a coherent historical topic; those military words occur in this list.'),
'Cottage':('FORM','Betting is a gerund and gambling term; review acceptability and grammatical distinctiveness.'),
'Cup':('AMBIGUITY / ORTHOGRAPHY','Led is the past tense of lead, but may be read as LED, the lighting abbreviation; cup also studies lid. Review near-spelling and pronunciation cue.'),
'Doctor':('AMBIGUITY','Finish can be a noun or verb; assess whether finishing treatment suggests cure, a studied word.'),
'Flag':('AMBIGUITY','Rent can mean payment, a verb, or a tear; review common intended sense.'),
'Foot':('POSSIBLE ASSOCIATION','Drug is medical/substance vocabulary; consider foot pain or treatment associations. This is a broad possible link, not a demonstrated association.'),
'Fruit':('AMBIGUITY','Shift is a noun/verb with several senses; no specific list connection identified.'),
'Girl':('AMBIGUITY','East is a direction but also a proper geographic descriptor; decide consistency with the names policy.'),
'High':('FORM','Thank is a verb usually addressed to someone; check whether the probe is grammatically distinctive.'),
'Justice':('POSSIBLE PHRASE','Species can occur in species justice or animal-rights contexts; right is studied. This may be an indirect topic link rather than ordinary association.'),
'King':('AMBIGUITY','Cool has temperature and evaluative senses; review meaning and any evaluative link to royal status.'),
'Lamp':('FORM','Fled is an inflected verb; no specific list association identified.'),
'Lion':('FORM / ORTHOGRAPHY','Vary is a verb; consider confusion with very. No specific list association identified.'),
'Mountain':('POSSIBLE CULTURAL ASSOCIATION','Religion may evoke sacred mountains or pilgrimage; check this cultural association rather than relying on the static vector.'),
'Music':('FORM','Needs can be a plural noun or verb; review grammar and ambiguity.'),
'Mutton':('FAMILIARITY / POSSIBLE ASSOCIATION','Sepsis is a medical term; check familiarity and potential food/infection links with meat/eat. No established link is claimed.'),
'Needle':('NONE IDENTIFIED','Sequel is a conventional word; no specific list connection identified in desk review.'),
'Pen':('DIRECT ASSOCIATION TO REVIEW','A jay is a bird; quill is studied and refers to a feather. Jay is also a personal name, requiring a names-policy decision.'),
'River':('FORM','Shall is a modal auxiliary, unlike the concrete lure; review function-word distinctiveness.'),
'Rough':('DIRECT ASSOCIATION TO REVIEW','Filed can mean smoothed with a file; smooth, sandpaper, boards and sand are studied. The alternate document-filing sense can hide this relation.'),
'Shirt':('AMBIGUITY','False is an adjective with several senses; no specific list connection identified.'),
'Sleep':('ORTHOGRAPHY / AMBIGUITY','Photo is a familiar shortened form of photograph; decide whether shortened forms are allowed.'),
'Slow':('AMBIGUITY','Hall is an ordinary room/building word and also a surname; no specific list connection identified.'),
'Smell':('MORPHOLOGICAL ASSOCIATION','Faced derives from face; nose and nostril are studied facial anatomy, despite the different grammatical sense.'),
'Smoke':('AMBIGUITY','Drama includes theater and conflict senses; no specific relation identified, but check smoking-stage/cultural associations yourself.'),
'Soft':('AMBIGUITY','Loan is a noun/verb and may evoke the phrase soft loan; review whether that phrase cues the lure.'),
'Spider':('DIRECT ASSOCIATION TO REVIEW','Jumped can evoke jumping spiders or a fright response; fright and creepy are studied.'),
'Stove':('ORTHOGRAPHY / POSSIBLE ASSOCIATION','Ebook also appears as e-book; review spelling familiarity and whether cookbook associations make it unsuitable.'),
'Sweet':('POSSIBLE EVALUATIVE ASSOCIATION','Grand, good and nice overlap as positive evaluations; good and nice are studied.'),
'Swift':('POSSIBLE NAME ASSOCIATION','Bacon can be a food or surname; author, Jonathan and Gulliver occur in the list. Review possible literary-name association.'),
'Thief':('NONE IDENTIFIED','Choir has unusual letter-to-sound correspondence but conventional spelling; check familiarity, not spelling correction.'),
'Trash':('AMBIGUITY','Comic can mean humorous, a performer, or a publication; inspect these senses against the list.'),
'Trouble':('NONE IDENTIFIED','Edition is conventional; no specific association identified in desk review.'),
'Whiskey':('FORM / MORPHOLOGY','Jointly is an adverb; consider whether the stem joint suggests another substance-related meaning, without treating that inference as established.'),
'Whistle':('NONE IDENTIFIED','Terrace has building/landform senses; no specific association identified in desk review.'),
'Window':('FORM','Skills is a plural noun; no specific association identified.'),
'Wish':('DIRECT ASSOCIATION TO REVIEW','Cent is a monetary unit and money is studied; also review the potential homophone scent/sent.')}


def main():
    rows=[]
    for r in csv.DictReader((OUT/'inventory_and_proposed_foils.csv').open()):
        if not r['proposed_foil']:continue
        flag,note=NOTES[r['list']]
        rows.append(dict(list=r['list'],critical_lure=r['critical_lure'],proposed_foil=r['proposed_foil'],lure_length=r['lure_length'],foil_length=r['foil_length'],lure_zipf=r['lure_frequency'],foil_zipf=r['foil_frequency'],signed_frequency_difference=round(float(r['foil_frequency'])-float(r['lure_frequency']),6),absolute_frequency_difference=r['zipf_gap'],max_cosine=r['max_cosine'],mean_cosine=r['mean_cosine'],closest_vector_reference=r['closest_reference'],desk_review_flag=flag,desk_review_note=note,studied_words_in_order=r['studied_words_in_order'],status='PROPOSED',approval_status='NOT APPROVED',diya_decision='',phoebe_decision='',review_reason='',final_decision='PENDING'))
    with (OUT/'human_review_48.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    md=['# Pending human review: 48 existing foil proposals','',
        'All rows are **PROPOSED — NOT APPROVED**. Notes are assistant desk-review hypotheses, not judgments by either researcher. A numerical pass does not certify unrelatedness. The CSV includes all 15 studied words, both frequencies, signed differences and separate decision fields. No candidate assignment has been changed.','',
        '| List / lure | Proposed foil | Letters (lure / foil) | Absolute Zipf gap | Maximum cosine | Mean cosine | Flag and review note |',
        '| --- | --- | --- | ---: | ---: | ---: | --- |']
    for r in rows:
        md.append(f"| {r['critical_lure']} | {r['proposed_foil']} | {r['lure_length']} / {r['foil_length']} | {float(r['absolute_frequency_difference']):.2f} | {float(r['max_cosine']):.4f} | {float(r['mean_cosine']):.4f} | **{r['desk_review_flag']}**: {r['desk_review_note']} |")
    (OUT/'human_review_48.md').write_text('\n'.join(md)+'\n')

if __name__=='__main__':main()
