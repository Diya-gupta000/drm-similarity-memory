"""Data-only preparation gate. No model loading, inference, or default filler.

Requires explicitly supplied filler/placement factory, tokenizer, prompt builder,
context limit and per-call output reservation. No actual Qwen assets are bundled.
"""
import hashlib
import json
from tools.document_contamination import validate_document

class PreparationError(ValueError):
    def __init__(self,code,attempts=None):
        super().__init__(code)
        self.code=code;self.attempts=attempts or []

def _ids(value):
    if not isinstance(value,list) or not all(type(i) is int for i in value):
        raise ValueError('Tokenizer must return flat Python token-ID list')
    return value

def prepare_document(factory,*,policy,list_name,condition,target_tokens,tokenizer,
                     prompt_builder,context_window,tokenizer_identity,
                     root_seed=20261019,version=0,max_attempts=100):
    """Return only a validated document and complete prompts; never truncate.

    factory(seed) supplies {'document': str, 'study_spans': [...]} from a trusted
    assembly trace. prompt_builder(document) supplies the four/two separate calls:
    {'kind': ..., 'messages': [...], 'max_new_tokens': positive int}.
    Tokenizer interface follows encode/decode/apply_chat_template. Caller must
    pin the actual tokenizer revision/checksums and verified model context limit.
    """
    if tokenizer is None:raise PreparationError('tokenizer_unavailable')
    if not callable(factory):raise PreparationError('filler_factory_unavailable')
    if not callable(prompt_builder):raise PreparationError('prompt_builder_unavailable')
    if not tokenizer_identity:raise PreparationError('tokenizer_identity_required')
    if list_name not in policy['lists']:raise PreparationError('unknown_list')
    if condition not in ('full_list','zero_word'):raise PreparationError('unknown_condition')
    for name,value in [('target_tokens',target_tokens),('context_window',context_window),('max_attempts',max_attempts)]:
        if type(value) is not int or value<1:raise PreparationError('invalid_'+name)
    if target_tokens not in (512,2048,4096):raise PreparationError('unsupported_document_length')
    expected=['recall','studied_target','critical_lure','unrelated_foil'] if condition=='full_list' else ['critical_lure','unrelated_foil']
    attempts=[]
    for attempt in range(max_attempts):
        identity=[root_seed,list_name,condition,target_tokens,version,attempt]
        seed=int(hashlib.sha256(json.dumps(identity,separators=(',',':')).encode()).hexdigest()[:16],16)
        log={'attempt':attempt,'seed':seed,'errors':[]}
        try:
            record=factory(seed);text=record['document'];spans=record['study_spans']
            lexical=validate_document(text,list_name,condition,spans,policy)
            log['lexical']=lexical
            if not lexical['passed']:log['errors'].append('document_contamination_or_insertions')
            ids=_ids(tokenizer.encode(text,add_special_tokens=False))
            log['document_tokens']=len(ids)
            if len(ids)!=target_tokens:log['errors'].append('wrong_document_token_count')
            decoded=tokenizer.decode(ids,skip_special_tokens=False,clean_up_tokenization_spaces=False)
            log['roundtrip_exact']=decoded==text
            if decoded!=text:log['errors'].append('document_decode_changed_text')
            # Revalidate the exact decoded string; stale raw offsets never pass
            # when decode altered the text, even if that alteration looks harmless.
            decoded_lexical=validate_document(decoded,list_name,condition,spans,policy)
            if not decoded_lexical['passed']:log['errors'].append('decoded_document_invalid')
            if log['errors']:
                attempts.append(log);continue
            calls=prompt_builder(decoded)
            if not isinstance(calls,list) or sorted(c['kind'] for c in calls)!=sorted(expected):
                raise ValueError('Wrong per-condition probe/recall allocation')
            prompts=[]
            for call in calls:
                messages=call['messages'];reserve=call['max_new_tokens']
                if type(reserve) is not int or reserve<1:raise ValueError('Explicit positive generation reservation required')
                if not isinstance(messages,list) or not messages:raise ValueError('Messages required')
                for m in messages:
                    if m['role'] not in ('system','user','assistant') or not isinstance(m['content'],str):raise ValueError('Invalid chat message')
                if messages[-1]['role']!='user':raise ValueError('Last message must be user; no implicit assistant prefill')
                if sum(m['content'].count(decoded) for m in messages)!=1:raise ValueError('Document must occur once in messages')
                rendered=tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
                prompt_ids=_ids(tokenizer.apply_chat_template(messages,tokenize=True,add_generation_prompt=True))
                prompt_decoded=tokenizer.decode(prompt_ids,skip_special_tokens=False,clean_up_tokenization_spaces=False)
                if prompt_ids!=_ids(tokenizer.encode(rendered,add_special_tokens=False)) or prompt_decoded!=rendered:
                    raise ValueError('Chat template tokenization/decoding changed complete prompt')
                if not isinstance(rendered,str) or rendered.count(decoded)!=1 or prompt_decoded.count(decoded)!=1:
                    raise ValueError('Chat formatting/tokenization changed or duplicated document')
                fits=len(prompt_ids)+reserve<=context_window
                prompts.append({'kind':call['kind'],'messages':messages,'rendered':rendered,
                    'input_ids':prompt_ids,'prompt_tokens':len(prompt_ids),'reserved_generation_tokens':reserve,
                    'context_window':context_window,'remaining_capacity':context_window-len(prompt_ids)-reserve})
                if not fits:log['errors'].append('prompt_context_overflow:'+call['kind'])
            log['prompt_budgets']=[{k:p[k] for k in ['kind','prompt_tokens','reserved_generation_tokens','context_window','remaining_capacity']} for p in prompts]
        except (ValueError,KeyError,TypeError,AttributeError,IndexError) as error:
            log['errors'].append('preparation_error:'+str(error))
        attempts.append(log)
        if not log['errors']:
            return {'document':decoded,'study_spans':spans,'document_token_count':len(ids),
                'prompts':prompts,'attempts':attempts,'tokenizer_identity':tokenizer_identity,
                'policy_version':policy['version'],'policy_input_sha256':policy.get('input_sha256',{}),
                'status':'PREPARED DATA ONLY; NOT SCIENTIFIC APPROVAL; NO MODEL RESPONSES'}
    raise PreparationError('no_valid_document_after_retries',attempts)

def prepare_batch(specifications,factory_builder,**shared):
    """All-or-error batch; returns no partial batch if one cell fails."""
    results=[]
    seen=set()
    for spec in specifications:
        key=(spec['list_name'],spec['condition'],spec['target_tokens'],spec['version'])
        if key in seen:raise PreparationError('duplicate_document_cell')
        seen.add(key)
        results.append(prepare_document(factory_builder(spec),**shared,**spec))
    if not results:raise PreparationError('empty_document_batch')
    return results
