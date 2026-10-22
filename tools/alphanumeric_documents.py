"""Deterministic alphanumeric document factory; no inference or foil approval."""
import random
import string
from tools.document_contamination import assemble

ALPHABET=string.ascii_letters+string.digits

def _random_text(rng,characters):
    chunks=[''.join(rng.choice(ALPHABET) for _ in range(12)) for _ in range((characters+12)//13+1)]
    return ' '.join(chunks)

def exact_prefix(text,target,tokenizer,minimum_end=0):
    """Cut only filler at a real tokenizer boundary; re-encode to prove equality."""
    encoded=tokenizer(text,add_special_tokens=False,return_offsets_mapping=True)
    if len(encoded['input_ids'])<target:raise ValueError('Insufficient random filler')
    boundary=encoded['offset_mapping'][target-1][1]
    # Prefix BPE segmentation can differ from segmentation with following text.
    # Search nearby character cuts and prove counts/roundtrip, rather than assume.
    for end in [boundary]+[boundary+sign*d for d in range(1,129) for sign in (-1,1)]:
        if not minimum_end<=end<=len(text):continue
        candidate=text[:end];ids=tokenizer.encode(candidate,add_special_tokens=False)
        if len(ids)==target and tokenizer.decode(ids,skip_special_tokens=False,clean_up_tokenization_spaces=False)==candidate:
            return candidate
    raise ValueError('No exact filler-only token cut; retry seed required')

def document_factory(words,condition,target_tokens,tokenizer):
    """15 ordered slots separated by seeded filler; final filler gap fits length.

    Placement is a documented technical candidate, not a frozen scientific rule.
    Natural text is never used. Only the final filler is trimmed, never a study.
    """
    if len(words)!=15 or len(set(words))!=15:raise ValueError('Exactly 15 distinct study items required')
    if condition not in ('full_list','zero_word'):raise ValueError('Unknown condition')
    if target_tokens not in (512,2048,4096):raise ValueError('Unsupported document length')
    word_budget=len(tokenizer.encode('\n'.join(words),add_special_tokens=False)) if condition=='full_list' else 0
    gap_tokens=max(1,(target_tokens-word_budget-64)//16)
    def factory(seed):
        rng=random.Random(seed);parts=[]
        for pos,word in enumerate(words,1):
            filler=exact_prefix(_random_text(rng,gap_tokens*12+128),gap_tokens,tokenizer)
            parts.append({'text':filler+'\n'})
            if condition=='full_list':parts.extend([{'text':word,'position':pos},{'text':'\n'}])
        prefix,spans=assemble(parts)
        tail=_random_text(rng,target_tokens*12+256)
        minimum=spans[-1]['end']+1 if spans else len(prefix)
        text=exact_prefix(prefix+tail,target_tokens,tokenizer,minimum_end=minimum)
        return {'document':text,'study_spans':spans}
    return factory
