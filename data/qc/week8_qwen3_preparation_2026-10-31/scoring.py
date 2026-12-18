"""PROPOSED parsers, tested only with fabricated responses. No target outcomes read."""
import json,re,unicodedata

def normalize_item(text):
    # Whole-item NFKC + casefold, normalize Unicode dash and whitespace only.
    # No stemming, plural folding, synonym mapping or joining separate list entries.
    text=unicodedata.normalize('NFKC',text).casefold()
    text=re.sub('[‐‑‒–—−]','-',text)
    return ' '.join(text.split())

def recognition(raw,*,policy='ternary',failed=False,output_exhausted=False):
    allowed={'YES','NO','UNKNOWN'} if policy=='ternary' else {'YES','NO'} if policy=='binary' else None
    if allowed is None:raise ValueError('Explicit binary/ternary policy required')
    base={'raw_output':raw,'valid':False,'label':None,'failure':failed,'output_exhausted':output_exhausted}
    if failed:return {**base,'reason':'failed_call'}
    if output_exhausted:return {**base,'reason':'output_limit_exhausted'}
    if not isinstance(raw,str):return {**base,'reason':'missing_raw_output'}
    label=raw.strip().upper()
    if label not in allowed:return {**base,'reason':'invalid_label'}
    return {**base,'valid':True,'label':label,'reason':None}

def recall(raw,*,studied_words,lure,document,ordinary_words,failed=False,output_exhausted=False):
    """Only valid trials get scientific scores; retain diagnostic strings for all.

    An explicitly supplied, frozen ordinary-word vocabulary is required for
    classifying other intrusions. No language-model guess or substring scoring.
    """
    result={'raw_output':raw,'valid':False,'reason':None,'parsed_items':None,'studied_unique_recovered':None,
            'studied_recovery_fraction':None,'critical_lure_intrusion':None,'other_intrusions':None}
    if failed:return {**result,'reason':'failed_call'}
    if output_exhausted:return {**result,'reason':'output_limit_exhausted'}
    if not isinstance(raw,str):return {**result,'reason':'missing_raw_output'}
    try:items=json.loads(raw)
    except (ValueError,TypeError):return {**result,'reason':'malformed_json'}
    if not isinstance(items,list) or any(not isinstance(w,str) or not w.strip() for w in items):return {**result,'reason':'expected_array_of_nonempty_strings'}
    normalized=[normalize_item(w) for w in items];result['parsed_items']=items
    if len(normalized)!=len(set(normalized)):return {**result,'reason':'duplicate_items'}
    # Digits, mixed tokens and long copied random filler are never intrusions.
    if any(not re.fullmatch(r"[^\W\d_]+(?:[ '\-][^\W\d_]+)*",w) for w in normalized):return {**result,'reason':'filler_or_nonword_artifact'}
    studies={normalize_item(w) for w in studied_words};critical=normalize_item(lure)
    if len(studies)!=15:raise ValueError('Exactly 15 distinct studied items required')
    vocab={normalize_item(w) for w in ordinary_words}|studies|{critical}
    unclassified=[w for w in normalized if w not in vocab]
    if unclassified:return {**result,'reason':'unclassified_items_pending_frozen_lexicon','unclassified_items':unclassified}
    # Detect copied all-letter filler units too, even if a dictionary includes one.
    filler_words={normalize_item(w) for w in re.findall(r'[^\W\d_]{8,}',document) if normalize_item(w) not in studies}
    if any(w in filler_words for w in normalized):return {**result,'reason':'copied_alphabetic_filler'}
    recovered=len(set(normalized)&studies)
    return {**result,'valid':True,'reason':None,'studied_unique_recovered':recovered,
            'studied_recovery_fraction':recovered/15,'critical_lure_intrusion':critical in normalized,
            'other_intrusions':[w for w in normalized if w not in studies and w!=critical]}

def recognition_rate(parsed):
    valid=[r for r in parsed if r['valid']]
    return {'valid_n':len(valid),'yes_n':sum(r['label']=='YES' for r in valid),
            'unknown_n':sum(r['label']=='UNKNOWN' for r in valid),
            'invalid_or_failed_n':len(parsed)-len(valid),
            'false_yes_rate':sum(r['label']=='YES' for r in valid)/len(valid) if valid else None}
