"""Noun-only proposals; read actual PDF decisions, never infer human approval.

Run with bundled Python (numpy, pdfplumber); no model is loaded or called.
CSV publication is performed separately by build_week6_noun_revision.mjs.
"""
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import shutil
import zipfile

import numpy as np
import pdfplumber

ROOT = Path(__file__).resolve().parents[1]
Q = ROOT / 'data/qc/week6_2026-10-19'
DEST = Q / 'noun_only_2026-10-21'
PDF = Path('/Users/phoebesong/Downloads/ASI_Week6_Review_Decisions - ASI_Week6_Review_Decisions.pdf')
CSV = PDF.with_name('ASI_Week6_Review_Decisions.csv')
WN = ROOT / 'data/embeddings/.cache/week6-wordnet/wordnet.zip'
SEED = 20261019


def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for chunk in iter(lambda: f.read(1048576), b''):
            h.update(chunk)
    return h.hexdigest()


def write(name, obj):
    (DEST / name).write_text(json.dumps(obj, indent=2, ensure_ascii=False) + '\n')


def csv_rows(path):
    with Path(path).open(newline='') as stream:
        return list(csv.DictReader(stream))


def decisions_from_pdf(path):
    """Use content-stream order to separate overflowing Reason text from decisions.

    Only text anchored at the two approval-column origins is considered. Other
    columns (especially Recommendation/Reason) never feed decision extraction.
    Origins are verified from the actual PDF's column headers, not guessed text.
    """
    result = {}
    with pdfplumber.open(path) as doc:
        for page_no, page in enumerate(doc.pages, 1):
            table = page.find_tables()[0]
            records = table.extract()
            words = page.extract_words(use_text_flow=True)
            headers = [w for w in words if w['text'] == 'Final']
            assert len(headers) == 2
            origins = [w['x0'] for w in headers]
            for cells, geometry in zip(records[1:], table.rows[1:]):
                name, lure, foil = cells[:3]
                y0, y1 = geometry.bbox[1], geometry.bbox[3]
                values = []
                for x in origins:
                    anchored = [w for w in words if abs(w['x0'] - x) < .1
                                and y0 <= w['top'] < y1]
                    assert len(anchored) <= 1, (name, anchored)
                    values.append(anchored[0]['text'] if anchored else '')
                assert name not in result
                result[name] = dict(list=name, lure=lure, reviewed_foil=foil,
                                    phoebe=values[0], diya=values[1], pdf_page=page_no)
    assert len(result) == 51
    return result


def wordnet():
    z = zipfile.ZipFile(WN)
    indices, definitions = {}, {}
    for pos in ['noun', 'verb', 'adj', 'adv']:
        indices[pos] = {}
        for line in z.read('wordnet/index.' + pos).decode().splitlines():
            if not line or line.startswith(' '):
                continue
            t = line.split()
            count = int(t[2])
            indices[pos][t[0]] = t[-count:]
        data = {}
        for line in z.read('wordnet/data.' + pos).decode().splitlines():
            if line and not line.startswith(' '):
                prefix, _, gloss = line.partition(' | ')
                data[prefix.split()[0]] = gloss
        definitions[pos] = data
    exceptions = dict(line.split(maxsplit=1) for line in z.read('wordnet/noun.exc').decode().splitlines())
    return indices, definitions, exceptions


# Explicit desk judgments, not automatic POS-frequency estimates. All noun senses
# are checked against WordNet and supplemented for contemporary lexicalizations.
GRAMMAR_FAIL = {'meters', 'cancel', 'betting', 'artists', 'funny', 'vary', 'skills'}
BASE = {'meters': 'meter', 'artists': 'artist', 'skills': 'skill', 'betting': 'bet'}
PRIMARY = {
    'trust':'noun/verb', 'reply':'noun/verb', 'cancel':'verb', 'text':'noun/verb',
    'betting':'gerund/activity noun; participial adjective', 'tax':'noun/verb',
    'finish':'verb/noun', 'rent':'noun/verb', 'drug':'noun/verb', 'shift':'verb/noun',
    'east':'noun/adjective/adverb', 'funny':'adjective', 'cool':'adjective/verb; established mass noun',
    'vary':'verb', 'fuel':'noun/verb', 'motor':'noun/adjective/verb', 'coast':'noun/verb',
    'clerk':'noun/verb', 'comic':'adjective/noun', 'terrace':'noun/verb', 'blog':'noun/verb',
}
SHORT = {'app': 'application (also appetizer)', 'ebook': 'electronic book; e-book alias',
         'blog': 'weblog', 'photo': 'photograph', 'exam': 'examination'}
SPECIAL = {
    'cancel': 'WordNet has a rare musical-notation noun sense; it does not establish an ordinary everyday noun reading. Ordinarily a verb; replace.',
    'vary': 'Verb only in WordNet; replace.',
    'betting': 'Gerund/activity form, not a base singular noun; replace without an approved exception.',
    'funny': 'Predominantly adjective; rare singular joke noun/funnies sense is insufficient; replace.',
    'cool': 'Common mass noun for composure/coolness (keep one\'s cool), but adjective dominates many contexts; King of Cool nickname is an indirect royalty link. PRIORITY MANUAL REVIEW; not a clean semantic approval.',
    'east': 'Common direction noun; also adjective/adverb and capitalized geographic/name uses. Review standalone direction reading.',
    'reply': 'Common response noun; exclude unintended reply in task instructions and complete prompts.',
    'shift': 'Common work-period/change noun and verb; review intended noun interpretation.',
    'finish': 'Common surface/end noun and verb; grammatical eligibility does not override reviewer rejection.',
    'species': 'Invariant singular/plural noun; singular a species is ordinary. Reviewer rejection still requires replacement.',
    'axis': 'Singular noun, plural axes; not a plural despite final s. Technical sense and capitalized wartime Axis require review.',
    'stylus': 'Singular noun; ordinary dictionary entry but technical familiarity varies.',
    'meters': 'Plural meter; also inflected verb. Replace with base noun under new policy.',
    'artists': 'Plural artist; replace with base noun under new policy.',
    'skills': 'Plural skill; PDF actually reviewed skill (singular), so do not transfer its decision silently.',
    'comic': 'Common comedian/comic-book noun and adjective; review weak possible trash-comic criticism.',
}

# Curated small shortlist after inspecting the complete numerical pools and all
# studied items. A shortlist is qualitative advice, not a new numerical cutoff.
SHORTLISTS = {
    'Bitter': ['wallet', 'backup', 'census'],
    'Carpet': ['census', 'gospel', 'patent'],
    'Cold': ['plot', 'goal', 'exam'],
    'Cottage': ['admiral', 'honesty', 'lottery'],
    'Doctor': ['engine', 'guitar', 'hockey'],
    'Foot': ['visa', 'mode'],
    'Health': ['chapter', 'castle', 'circuit'],
    'High': ['agent', 'adult', 'award'],
    'Justice': ['storage', 'formula', 'stadium'],
    'Lion': ['mall', 'exam', 'poem'],
    'Long': [],
    'Music': ['labor', 'enemy', 'chief'],
    'Mutton': ['suffix', 'stanza', 'schism'],
    'Sleep': ['mayor', 'index', 'panel'],
    'Slow': ['hero', 'vice', 'soul'],
    'Smoke': ['prize', 'chart', 'grant'],
    'Window': ['salary', 'profit', 'factor'],
}
PREFERRED = {name: words[0] for name, words in SHORTLISTS.items() if words}
ALT_CONCERNS = {
    'Bitter': {'wallet':'Ordinary singular money-container noun; no salient taste/list link.',
               'backup':'Established compound noun, also adjective; context may read as computing.',
               'census':'Ordinary population-count noun; reserved for Carpet in the proposal.'},
    'Carpet': {'census':'Ordinary base noun; no salient link to rugs/floor/color/magic.',
               'gospel':'Religion/music noun; weak religion-magic thematic link merits review.',
               'patent':'Common noun/verb/adjective; inventions could include carpets; manual review.'},
    'Cold': {'plot':'Common narrative/land/conspiracy noun and verb; no salient cold-list phrase found.',
             'goal':'Common noun; indirect ice-hockey goal association warrants review.',
             'exam':'Common lexicalized shortening; requires shortening-policy decision.'},
    'Cottage': {'admiral':'Common naval-rank noun, also names/brands when capitalized; no salient list link.',
                'honesty':'Established abstract mass noun; plant name honesty could weakly link vines/roses.',
                'lottery':'Ordinary noun; houses are sometimes lottery prizes, weak indirect link.'},
    'Doctor': {'engine':'Ordinary machinery noun; no salient clinical/list relationship identified.',
               'guitar':'Common instrument noun; music therapy is a possible broad health link.',
               'hockey':'Common sport noun; injuries/doctors give a broad indirect link.'},
    'Foot': {'visa':'Common travel-permit noun; capitalized Visa brand and travel/walking link require review.',
             'mode':'Common manner/state noun; boot mode is an established computing phrase involving studied boot. DO NOT PREFER.'},
    'Health': {'castle':'Common building noun/verb; wealth and strong are studied, giving wealth/fortification associations. DO NOT PREFER.',
               'chapter':'Ordinary publication/organization noun; health-book chapters or organization chapters are generic connections, not a specific studied-item association.',
               'circuit':'Common technical noun; circuit training connects health/vigor. DO NOT PREFER.'},
    'High': {'agent':'Common occupation/substance noun; no salient height/list phrase identified; broad chemical/intoxication reading merits review.',
             'adult':'Common noun/adjective; tall adults and grown-up are indirect list links.',
             'award':'Common noun/verb; high award/elevated honors gives a weaker collocational link.'},
    'Justice': {'storage':'Ordinary mass noun; generic administrative records link only, not a specific justice/list relation.',
                'formula':'Common noun; formulas for justice/fairness are possible abstract links.',
                'stadium':'Common location noun; studied courts can mean sports courts; indirect sports-venue link.'},
    'Lion': {'mall':'Common shopping-location noun; no salient feline/circus/list link identified.',
             'exam':'Ordinary noun shortening; requires shortening-policy decision.',
             'poem':'Common noun; animal poems are generic, but indirect animal-literature link warrants review.'},
    'Music': {'labor':'Established work/effort mass noun and verb (US spelling); work songs are a broad indirect connection, no salient synonym/phrase with this list identified.',
              'enemy':'Ordinary noun, but Public Enemy is a familiar musical group; studied band makes this a potentially misleading association. DO NOT PREFER.',
              'chief':'Common noun/adjective; chief conductor/leader is an indirect orchestra link. DO NOT PREFER.'},
    'Mutton': {'suffix':'Ordinary linguistic unit noun, also verb; no salient food/sheep/list link found; familiarity varies.',
               'stanza':'Common verse-unit noun; lamb/sheep nursery rhymes provide an indirect link.',
               'schism':'Established noun; relatively abstract/unfamiliar, no salient food link.'},
    'Sleep': {'mayor':'Ordinary public-office noun; no salient sleep/list link found.',
              'index':'Common noun/verb; sleep index is a technical collocation. DO NOT PREFER.',
              'panel':'Common noun/verb; no salient sleep association found; generic clinical panel possible.'},
    'Slow': {'hero':'Common person noun; slow hero is generic narrative wording, not a strong conventional phrase.',
             'vice':'Common noun; sloth as a vice is an indirect lethargic/sluggish link. DO NOT PREFER.',
             'soul':'Common noun; slow soul music is an indirect familiar combination. DO NOT PREFER.'},
    'Smoke': {'prize':'Common award noun/verb; no salient smoke/list relation found.',
              'chart':'Common noun/verb; medical smoking/lung charts are a broad indirect link.',
              'grant':'Common funding noun/verb; Grant is also a frequent name, but common noun use is established.'},
    'Window': {'salary':'Common compensation noun; no salient architecture/Windows/list link found.',
               'profit':'Common noun/verb; window of profit/opportunity is a broad figurative link.',
               'factor':'Common noun/verb; window/screen factor can occur in technical contexts.'},
}


def protected_words():
    # Same conservative variants documented in the original screening workflow.
    forbidden = {r['word'].casefold() for r in csv_rows(ROOT/'data/v1.0/appendix_a.csv')}
    forbidden.update(r['critical_item'].casefold() for r in csv_rows(ROOT/'data/v1.0/appendix_b.csv'))
    forbidden.update(w for phrase in list(forbidden) for w in phrase.split())
    variants = set(forbidden)
    for w in forbidden:
        variants.update([w+'s', w+'es'])
        if w.endswith('y'):
            variants.add(w[:-1]+'ies')
    lexical = json.loads((Q/'foil_lexical_exclusions.json').read_text())
    variants.update(lexical['excluded'])
    for singular, forms in lexical['irregular_variants'].items():
        if singular in forbidden:
            variants.update(forms)
    variants.update(json.loads((Q/'sensitivity_lexical_exclusions.json').read_text())['excluded'])
    return variants


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    # Byte-for-byte evidence copies; originals and existing copies are never edited.
    evidence_dir = DEST/'source_approvals'
    evidence_dir.mkdir(exist_ok=True)
    for original in [PDF,CSV]:
        saved = evidence_dir/original.name
        if saved.exists():
            assert sha(saved) == sha(original), 'Approval source changed: '+str(original)
        else:
            shutil.copyfile(original,saved)
    originals = csv_rows(Q/'provisional_51_2026-10-20/foil_manifest_51.csv')
    source = decisions_from_pdf(PDF)
    csv_source = {r['List']: r for r in csv_rows(CSV)}
    assert len(originals) == len(csv_source) == 51
    indices, definitions, exceptions = wordnet()
    forbidden = protected_words()
    pool = json.load(gzip.open(Q/'policy_comparison_2026-10-20/numerical_candidates_100.json.gz', 'rt'))
    base_pool = dict(json.loads((Q/'foil_candidate_pool.json').read_text()))
    extra = set(json.loads((Q/'sensitivity_lexical_exclusions.json').read_text())['excluded'])
    all_scores = {name:{s['candidate']:s for s in candidates} for name,candidates in pool.items()}
    cache = np.load(Q/'final_resolution_2026-10-20/vectors.npz', allow_pickle=False)
    vectors = dict(zip(cache['tokens'], cache['vectors']))
    audit, proposed, scores, alternatives = [], [], {}, []
    counts = dict(original_noun_eligible=0, grammar_replacement=0, reviewer_rejected_lists=0,
                  reviewer_rejected_exact_current_pairs=0, reviewer_version_mismatch=0,
                  replacement_needed=0, replacements_found=0, unresolved=0, retained=0,
                  jointly_accepted_original_pairs=0, joint_accept_noun_conflicts=0)
    used = set()
    for r in originals:
        name, lure, old = r['DRM list'], r['Critical lure'], r['Proposed foil']
        review = source[name]
        assert review['lure'] == lure
        assert csv_source[name]['Critical lure'] == lure
        assert csv_source[name]['All 15 studied words'] == r['All 15 studied words']
        assert csv_source[name]['Proposed foil'] == old
        mismatch = review['reviewed_foil'] != old
        assert not mismatch or (name,review['reviewed_foil'],old) == ('Window','skill','skills')
        rejected = any(review[k].strip().casefold() == 'reject' for k in ['phoebe','diya'])
        joint = all(review[k].strip().casefold() == 'accept' for k in ['phoebe','diya'])
        eligible = old not in GRAMMAR_FAIL
        replace = not eligible or rejected
        counts['original_noun_eligible'] += eligible
        counts['grammar_replacement'] += not eligible
        counts['reviewer_rejected_lists'] += rejected
        counts['reviewer_rejected_exact_current_pairs'] += rejected and not mismatch
        counts['reviewer_version_mismatch'] += mismatch
        counts['jointly_accepted_original_pairs'] += joint and not mismatch
        counts['joint_accept_noun_conflicts'] += joint and not eligible and not mismatch
        counts['replacement_needed'] += replace
        selected = PREFERRED.get(name,'') if replace else old
        assert not replace or name in SHORTLISTS
        assert not selected or selected not in used
        if selected:
            used.add(selected)
        counts['replacements_found'] += bool(replace and selected)
        counts['unresolved'] += not bool(selected)
        counts['retained'] += not replace
        base = BASE.get(old,old)
        number = ('plural' if old in {'meters','artists','skills'} else 'gerund' if old=='betting'
                  else 'invariant singular/plural' if old=='species' else 'mass noun' if old in {'insurance','cool','fuel','logic','storage'}
                  else 'singular/base (mass readings possible)' if eligible else 'not an eligible ordinary noun')
        concerns = SPECIAL.get(old,'Ordinary established noun; review all common senses and any incidental names/brands.')
        if old in SHORT:
            concerns += ' Lexicalized shortening: '+SHORT[old]+'; explicit shortening-policy review.'
        if mismatch:
            concerns += ' SOURCE VERSION MISMATCH: PDF decisions concern skill, not latest skills; resolve with reviewers.'
        a = {'DRM list':name,'Critical lure':lure,'All 15 studied words':r['All 15 studied words'],
             'Original proposed foil':old,'PDF reviewed foil':review['reviewed_foil'],
             'Original Phoebe decision':review['phoebe'],'Original Diya decision':review['diya'],
             'Decision source':f'Actual PDF page {review["pdf_page"]}; source CSV final fields are blank',
             'Verified foil part of speech':PRIMARY.get(old,'noun'),'Ordinary standalone noun':'Yes' if eligible else 'No under base-form policy',
             'Singular/plural status':number,'Dictionary lemma':base,
             'WordNet parts of speech':'; '.join(p for p in indices if base in indices[p]),
             'Dictionary source':'Princeton WordNet 3.0 via NLTK; Cambridge supplement for modern shortenings and common usages',
             'Dictionary URL':'https://dictionary.cambridge.org/dictionary/english/'+base,
             'Multiple common grammatical uses':'Yes' if old in PRIMARY and '/' in PRIMARY[old] else 'No salient second common use identified',
             'Form/name/ambiguity concerns':concerns,'Grammatical replacement needed':'No' if eligible else 'Yes',
             'Reviewer rejection':'Yes; PDF foil version differs' if rejected and mismatch else 'Yes' if rejected else 'No explicit rejection',
             'Original joint acceptance':'Yes' if joint and not mismatch else 'No',
             'Joint-acceptance noun-policy conflict':'Yes' if joint and not eligible and not mismatch else 'No',
             'Original length gap':r['Word-length difference'],'Original Zipf gap':r['Zipf frequency difference'],
             'Original maximum cosine':r['Maximum GloVe cosine'],'Original mean cosine':r['Mean GloVe cosine']}
        audit.append(a)
        reason = 'Grammatical form' if not eligible else ''
        if rejected:
            reason += ('; ' if reason else '') + ('Reviewer rejection on PDF singular version; reconcile' if mismatch else 'Reviewer rejection')
        stats = all_scores[name].get(selected) if selected else None
        if stats:
            assert selected in base_pool and selected not in extra
            assert selected not in forbidden
            assert (selected in indices['noun'] or selected in {'app','ebook'})
            assert selected not in GRAMMAR_FAIL
            refs = [lure] + [s.casefold() for s in r['All 15 studied words'].split(' | ')]
            missing = [s for s in [selected]+refs if s not in vectors]
            assert not missing, missing
            cosines = np.array([vectors[selected] @ vectors[s] for s in refs])
            assert abs(float(cosines.max())-stats['max_cosine']) < 1e-12
            assert abs(float(cosines.mean())-stats['mean_cosine']) < 1e-12
            assert stats['length_gap'] <= 1 and stats['zipf_gap'] <= 1
            assert cosines.max() <= .2 and cosines.mean() <= .1
            scores[name] = dict(stats,all_16_cosines=[dict(reference=s,cosine=float(v)) for s,v in zip(refs,cosines)])
        proposed.append({
            'DRM list':name,'Critical lure':lure,'All 15 studied words':r['All 15 studied words'],
            'Original proposed foil':old,'PDF reviewed foil':review['reviewed_foil'],
            'Original Phoebe decision':review['phoebe'],'Original Diya decision':review['diya'],
            'Verified foil part of speech':a['Verified foil part of speech'],'Singular/plural status':number,
            'Replacement needed?':'Yes' if replace else 'No','Replacement reason':reason,
            'Proposed noun replacement':selected if replace else '',
            'Proposed foil':selected,'Candidate origin':'REPLACEMENT PROPOSAL' if replace and selected else 'UNRESOLVED' if not selected else 'EXISTING PROPOSAL',
            'Proposed POS': '; '.join(p for p in indices if selected in indices[p]) if selected in indices['noun'] else 'noun (Cambridge)' if selected else '',
            'Proposed number':'mass/base' if selected in {'insurance','cool','logic','storage'} else 'singular/base' if selected else '',
            'Word-length gap':stats['length_gap'] if stats else '',
            'Zipf frequency gap':stats['zipf_gap'] if stats else '',
            'Lure Zipf':stats['lure_zipf'] if stats else '',
            'Foil Zipf':stats['candidate_zipf'] if stats else '',
            'Maximum GloVe cosine':stats['max_cosine'] if stats else '',
            'Mean GloVe cosine':stats['mean_cosine'] if stats else '',
            'Lexical/semantic concerns': (ALT_CONCERNS.get(name,{}).get(selected,concerns) + (' Established noun plus other dictionary POS; human noun-reading review required.' if selected and any(selected in indices[p] for p in ['verb','adj','adv']) else '')) if selected else 'No defensible replacement identified under unchanged rules. See exhaustive Long review.',
            'Final approval status':'PROPOSED, NOT APPROVED, NOT FROZEN' if selected else 'UNRESOLVED; NOT APPROVED',
            'New Phoebe approval':'','New Phoebe notes':'','New Diya approval':'','New Diya notes':''})
        for candidate in SHORTLISTS.get(name,[]):
            s = all_scores[name][candidate]
            assert candidate in indices['noun'], candidate
            assert candidate not in forbidden
            alternatives.append(dict(list=name,**s,selected=candidate==selected,
                concern=ALT_CONCERNS[name][candidate],status='PROPOSED; NOT APPROVED',
                rank_seed_sha256=hashlib.sha256(f'{SEED}|{name}|{candidate}'.encode()).hexdigest()))
    write('reviewer_decisions.json',source)
    write('pos_audit_data.json',audit)
    write('noun_manifest_data.json',proposed)
    write('selected_screening.json',scores)
    write('replacement_alternatives.json',alternatives)
    write('wordnet_original_senses.json',{r['Original proposed foil']:dict(lookup_lemma=BASE.get(r['Original proposed foil'],r['Original proposed foil']),exact_form_POS=[p for p in indices if r['Original proposed foil'] in indices[p]],lemma_senses={pos:[definitions[pos][o] for o in indices[pos].get(BASE.get(r['Original proposed foil'],r['Original proposed foil']),[])] for pos in indices}) for r in audit})
    counts['unique_proposals'] = len(used)
    write('summary.json',counts)
    hashes = {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p):sha(p) for p in [PDF,CSV,WN,Q/'provisional_51_2026-10-20/foil_manifest_51.csv',Q/'policy_comparison_2026-10-20/numerical_candidates_100.json.gz',Q/'final_resolution_2026-10-20/vectors.npz',Q/'foil_candidate_pool.json',Q/'foil_lexical_exclusions.json',Q/'sensitivity_lexical_exclusions.json',ROOT/'data/v1.0/appendix_a.csv',ROOT/'data/v1.0/appendix_b.csv']}
    write('provenance.json',dict(source_sha256=hashes,seed=SEED,
        wordnet_version='Princeton WordNet 3.0',wordnet_distribution='NLTK nltk_data wordnet.zip',
        frequency_source='Existing wordfreq 3.1.1 English large top-50000 pool, Zipf >=3; see prior resource_acquisition.json',
        embedding_source='Existing Stanford GloVe 6B 300d float64 normalized cache; prior resource SHA-256 91125602f730fea7ca768736c6f442e668b49db095682bf2aad375db061c21ed',
        download_url='https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/wordnet.zip',
        upstream_documentation='https://wordnet.princeton.edu/documentation/wnpkgs7wn',
        resource_note='Princeton full/database archives timed out; downloaded NLTK distribution once. ZIP README identifies WordNet 3.0. No duplicate wordfreq/GloVe downloads.',
        source_discrepancy='CSV has no final decisions; PDF is authoritative for final decision text. PDF Window foil is skill; latest manifest/CSV use skills.',
        ignored_columns=['Recommendation','Reason'],
        selection='Preserve noun-eligible unrejected current proposals; explicit preferred desk-reviewed noun shortlist for replacements, seed-hash available for ties. Shortlists and choices are qualitative proposals, not optimized proof of unrelatedness.',
        limitations='WordNet sense presence does not establish commonness or primary POS. Primary/common-use labels are documented desk judgments. Historical sense counts are not modern POS frequencies. GloVe and desk review cannot prove absence of all indirect associations.'))
    guard_paths = [p for folder in ['data/v1.0','results'] for p in (ROOT/folder).rglob('*') if p.is_file()]
    guard_paths += [PDF, CSV, Q/'approval_and_integration_2026-10-20/scientific_approval_sheet.md', Q/'provisional_51_2026-10-20/foil_manifest_51.csv']
    baseline = DEST/'preservation_baseline.json'
    if not baseline.exists():
        write('preservation_baseline.json',{str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p):sha(p) for p in sorted(guard_paths)})
    for name,digest in json.loads(baseline.read_text()).items():
        assert sha(Path(name) if Path(name).is_absolute() else ROOT/name) == digest, name
    for original in [PDF,CSV]:
        assert sha(evidence_dir/original.name) == sha(original)
    write('noun_candidate_counts.json',{n:dict(numerical_100=len(cs),wordnet_exact_noun=sum(c['candidate'] in indices['noun'] for c in cs)) for n,cs in pool.items()})
    write('long_all_numerical_candidates.json',pool['Long'])
    print(json.dumps(counts,indent=2))


if __name__ == '__main__':
    main()
