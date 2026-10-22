"""Verify supplied advice, preserved evidence, proposals and exported review tables."""
import csv
import json
import re
from collections import Counter
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

import numpy as np

from tools.propose_week6_foils import OUT, ROOT, sha, normalize

DEST=OUT/'independent_review'


def xlsx_rows(path,sheet_name):
    ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with zipfile.ZipFile(path) as z:
        shared=[]
        if 'xl/sharedStrings.xml' in z.namelist():
            shared=[''.join(t.text or '' for t in si.findall('.//s:t',ns)) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('s:si',ns)]
        workbook=ET.fromstring(z.read('xl/workbook.xml'))
        sheet=next(s for s in workbook.findall('s:sheets/s:sheet',ns) if s.attrib['name']==sheet_name)
        rid=sheet.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']
        rels=ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
        target=next(r.attrib['Target'] for r in rels if r.attrib['Id']==rid)
        location=target.lstrip('/') if target.startswith('/') else 'xl/'+target
        rows=[]
        for row in ET.fromstring(z.read(location)).findall('s:sheetData/s:row',ns):
            values={}
            for c in row.findall('s:c',ns):
                col=0
                for letter in re.match('[A-Z]+',c.attrib['r']).group():col=col*26+ord(letter)-64
                v=c.find('s:v',ns);kind=c.attrib.get('t')
                if kind=='inlineStr':value=''.join(t.text or '' for t in c.findall('.//s:t',ns))
                elif v is None:value=None
                elif kind=='s':value=shared[int(v.text)]
                elif kind=='b':value=v.text=='1'
                elif kind=='str':value=v.text
                else:value=float(v.text)
                values[col-1]=value
            if values:rows.append([values.get(i) for i in range(max(values)+1)])
        return rows


def test_independent_source_counts_mapping_and_explanations_preserved():
    summary=json.loads((DEST/'independent_review_summary.json').read_text())
    source=json.loads((DEST/'source_rows.json').read_text())
    assert len(source)==51 and summary['matched_rows']==51
    assert Counter(r['Independent review recommendation'] for r in source)=={'ACCEPT':21,'REJECT':18,'NEEDS REVIEW':12}
    assert not summary['field_discrepancies']
    assert summary['substantive_disagreements']==16
    copied=ROOT/summary['source_file']
    assert sha(copied)==summary['source_sha256']
    matrix=xlsx_rows(copied,'51 Foil Reviews')
    decoded=[dict(zip(matrix[0],row+[None]*(len(matrix[0])-len(row)))) for row in matrix[1:]]
    assert decoded==source
    assert all(r['Final human decision'] is None and r['Final human decision reason'] is None for r in source)
    baseline={r['DRM list']:r for r in csv.DictReader((OUT/'final_human_review/approval_worksheet/approval_51_zipf080.csv').open())}
    for r in source:
        b=baseline[r['DRM list']]
        for key in ['Critical lure','Proposed foil','All 15 studied words (published order)']:assert r[key]==b[key]
        for key in ['Maximum cosine similarity','Mean cosine similarity','Frequency difference (Zipf, absolute)']:assert r[key]==float(b[key])


def test_replacements_scores_exclusions_and_joint_uniqueness():
    data=json.loads((DEST/'review_payload.json').read_text())
    cache=np.load(DEST/'replacement_vectors.npz',allow_pickle=False)
    vectors=dict(zip(cache['tokens'],cache['vectors']))
    rows={r['DRM list']:r for r in data['updated_inventory']}
    assert data['summary']['suggested_replacements']==16
    assert data['summary']['unresolved_rejections']==['Long','Man']
    next_foils=[r['Proposed next foil'] for r in rows.values() if r['Proposed next foil']]
    assert len(next_foils)==len(set(next_foils))==49
    assert len(data['replacement_options'])==46
    reserved={r['Original proposed foil'] for r in rows.values()}
    lexical=set()
    for filename in ['foil_lexical_exclusions.json','sensitivity_lexical_exclusions.json']:
        lexical.update(json.loads((OUT/filename).read_text())['excluded'])
    forbidden=set()
    for file,col in [('appendix_a.csv','word'),('appendix_b.csv','critical_item')]:
        forbidden.update(normalize(r[col]) for r in csv.DictReader((ROOT/'data/v1.0'/file).open()))
    for r in data['replacement_options']:
        w=r['candidate'];row=rows[r['list']]
        assert w not in reserved and w not in forbidden
        assert w not in lexical
        assert r['approval_status']=='NOT APPROVED'
        assert r['length_gap']<=1 and r['zipf_gap']<=.8
        refs=[row['Critical lure']]+[normalize(x) for x in row['All 15 studied words (published order)'].split(' | ')]
        values=np.array([vectors[w]@vectors[ref] for ref in refs])
        assert values.max()<=.2 and values.mean()<=.1
        assert np.isclose(values.max(),r['max_cosine'],atol=1e-12)
        assert np.isclose(values.mean(),r['mean_cosine'],atol=1e-12)
        assert np.allclose(values,[x['cosine'] for x in r['all_16_cosines']],atol=1e-12)
        assert r['desk_reason'] and r['desk_concerns']
    for r in rows.values():
        assert r['Final approval status']=='NOT APPROVED'
        assert r['My decision']==r['My explanation']==''
        if r['Independent recommendation']!='REJECT':assert r['Proposed next foil']==r['Original proposed foil']


def test_exported_tables_preserve_advice_and_pending_decisions():
    matrix=xlsx_rows(DEST/'updated_51_foil_review.xlsx','51-list review')
    assert len(matrix)==52
    exported={row[0]:dict(zip(matrix[0],row)) for row in matrix[1:]}
    data=json.loads((DEST/'review_payload.json').read_text())
    for r in data['updated_inventory']:
        actual=exported[r['DRM list']]
        for key in ['Critical lure','Original proposed foil','Independent recommendation','Independent reason','All 15 studied words (published order)']:assert actual[key]==r[key]
        for key in ['Original maximum cosine','Original mean cosine','Original Zipf difference']:assert actual[key]==r[key]
        assert actual['Final approval status']=='NOT APPROVED'
        assert actual['My decision'] in {None,''} and actual['My explanation'] in {None,''}
    assert len(xlsx_rows(DEST/'updated_51_foil_review.xlsx','Replacement options'))==47
    assert len(xlsx_rows(DEST/'updated_51_foil_review.xlsx','Disagreements'))==17
    assert len(xlsx_rows(DEST/'updated_51_foil_review.xlsx','Independent source'))==52
    with (DEST/'updated_51_foil_review.csv').open() as f:assert len(list(csv.DictReader(f)))==51


def test_reproducibility_and_original_inputs_remain_unchanged():
    record=json.loads((DEST/'reproducibility.json').read_text())
    assert record['all_scientific_artifacts_match']
    assert record['first_run']==record['second_run']
    for file,digest in record['second_run'].items():assert sha(DEST/file)==digest
    summary=json.loads((DEST/'independent_review_summary.json').read_text())
    for file,digest in summary['input_sha256'].items():assert sha(OUT/file)==digest
    for file,digest in summary['policy_sha256'].items():assert sha(OUT/file)==digest
