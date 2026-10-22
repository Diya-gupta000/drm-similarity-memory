"""Decision-gate tests use invented records; actual approval files stay blank."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from week6_approval import (new_records,record_decision,select_foil,review_errors,
    target_digest,emit_approved,sha,DEFAULT_RECORDS,HANDOFF,SOURCE,REVIEWERS,POLICIES)


def fixture():
    # Pure invented two-item gate exercise. No real DRM words, scores or decisions.
    rows=[{'DRM list':'PracticeOne','Critical lure':'pagoda','Recommended intended POS':'noun','Proposed foil':'gazelle','Review recommendation':'ACCEPT'},
          {'DRM list':'PracticeTwo','Critical lure':'sprocket','Recommended intended POS':'noun','Proposed foil':'turnip','Review recommendation':'NEEDS JOINT DECISION'}]
    context={'source_sha256':'INVENTED-PRACTICE-FIXTURE-NOT-ASI','rows':rows,'expected_count':2,
        'policies':{'practice_policy':'Invented test policy; not a scientific decision.'}}
    return context,new_records(context)


def dummy_screen(row,word):return {'fixture_only':True,'word':word}


def approve_fixture(context,records):
    for who in REVIEWERS:
        for key in context['policies']:record_decision(records,'policy',key,who,'approve','Invented unit fixture only',context)
        for name in records['assignments']:record_decision(records,'assignment',name,who,'approve','Invented unit fixture only',context)


class ApprovalHandoffTests(unittest.TestCase):
    def test_blank_fields_never_count_as_approval(self):
        context,records=fixture()
        errors,_=review_errors(records,context,dummy_screen)
        self.assertEqual(len([e for e in errors if e.startswith('Pending/rejected/deferred')]),6)

    def test_one_reviewer_cannot_approve_for_the_other(self):
        context,records=fixture()
        for scope,mapping in [('policy',records['policies']),('assignment',records['assignments'])]:
            for key in mapping:record_decision(records,scope,key,'Phoebe','approve','Invented fixture',context)
        errors,_=review_errors(records,context,dummy_screen)
        self.assertTrue(any('/Diya' in e for e in errors))

    def test_joint_fixture_can_pass_without_emitting_any_manifest(self):
        context,records=fixture();approve_fixture(context,records)
        errors,scores=review_errors(records,context,dummy_screen)
        self.assertEqual(errors,[])
        self.assertEqual(len(scores),2)
        # Deliberately do not call the export function on a passing state.

    def test_reject_reason_required_and_deferral_blocks(self):
        context,records=fixture()
        with self.assertRaises(ValueError):record_decision(records,'assignment','PracticeOne','Phoebe','reject',' ',context)
        record_decision(records,'assignment','PracticeOne','Phoebe','reject','Invented reason',context)
        record_decision(records,'assignment','PracticeTwo','Diya','defer','',context)
        errors,_=review_errors(records,context,dummy_screen)
        self.assertTrue(errors)
        self.assertEqual(records['assignments']['PracticeOne']['original_recommendation'],'ACCEPT')

    def test_modified_selection_needs_reason_and_reapproval(self):
        context,records=fixture()
        # Reserved selector-key branch exercised with wholly invented source data.
        row=context['rows'][0];row['DRM list']='Long';row['Critical lure']='lengthy';row['Proposed foil']='';row['Recommended intended POS']='adj'
        records=new_records(context)
        with self.assertRaises(ValueError):record_decision(records,'assignment','Long','Phoebe','approve','',context)
        with self.assertRaises(ValueError):select_foil(records,'Long','okay',' ')
        select_foil(records,'Long','okay','Invented fixture selection reason')
        with self.assertRaises(ValueError):record_decision(records,'assignment','Long','Phoebe','approve','',context)
        record_decision(records,'assignment','Long','Phoebe','approve','Invented fixture explanation',context)
        old=records['assignments']['Long']['Phoebe']['target_digest']
        select_foil(records,'Long','','Invented fixture withdrawal')
        self.assertNotEqual(old,target_digest(records,'assignment','Long',context))
        self.assertEqual(records['assignments']['Long']['Phoebe']['decision'],'approve') # retained, now stale
        errors,_=review_errors(records,context,dummy_screen)
        self.assertTrue(any('Stale' in e for e in errors))

    def test_unreviewed_candidate_and_source_recommendation_tampering_block(self):
        context,records=fixture()
        with self.assertRaises(ValueError):select_foil(records,'PracticeOne','newcandidate','Invented reason')
        approve_fixture(context,records)
        records['assignments']['PracticeOne']['original_recommendation']='REJECT'
        errors,_=review_errors(records,context,dummy_screen)
        self.assertTrue(any('Original recommendation' in e for e in errors))

    def test_duplicate_foils_and_scientific_screen_failure_block(self):
        context,records=fixture()
        context['rows'][1]['Proposed foil']='gazelle';records=new_records(context)
        approve_fixture(context,records)
        errors,_=review_errors(records,context,dummy_screen)
        self.assertTrue(any('not globally unique' in e for e in errors))
        def fail(row,word):raise ValueError('Invented threshold failure')
        errors,_=review_errors(records,context,fail)
        self.assertTrue(any('Screening failed' in e for e in errors))

    def test_ambiguous_accept_question_and_stale_policy_are_not_approvals(self):
        context,records=fixture();approve_fixture(context,records)
        records['assignments']['PracticeTwo']['Diya']['decision']='accept?'
        errors,_=review_errors(records,context,dummy_screen)
        self.assertTrue(any('Invalid decision' in e for e in errors))
        context['policies']['practice_policy']='Changed invented policy'
        errors,_=review_errors(records,context,dummy_screen)
        self.assertTrue(any('Stale' in e for e in errors))

    def test_schedule_requires_real_evidence_and_two_bound_attestations(self):
        context,records=fixture()
        context['policies']['schedule_verified']='Invented practice schedule comparison'
        records=new_records(context)
        with self.assertRaises(ValueError):record_decision(records,'policy','schedule_verified','Phoebe','approve','Invented reason',context)
        with tempfile.TemporaryDirectory() as folder:
            files={}
            for name in ['schedule','research_plan','transformer_specification']:
                p=Path(folder)/name;p.write_text('INVENTED PRACTICE FILE '+name)
                files[name]={'path':str(p),'sha256':sha(p)}
            records['schedule_evidence']={**files,'comparison_note':'Invented comparison only','version_label':'PRACTICE-ONLY'}
            approve_fixture(context,records)
            errors,_=review_errors(records,context,dummy_screen)
            self.assertEqual(errors,[])
            Path(files['schedule']['path']).write_text('Changed invented schedule')
            errors,_=review_errors(records,context,dummy_screen)
            self.assertTrue(any('changed or missing' in e for e in errors))
            self.assertTrue(any('Stale' in e for e in errors))

    def test_blocked_gate_never_creates_an_export(self):
        _,records=fixture()
        with tempfile.TemporaryDirectory() as folder:
            out=Path(folder)/'never_emitted.json'
            with self.assertRaises(ValueError):emit_approved(records,{'ready':False},out)
            self.assertFalse(out.exists())

    def test_actual_records_remain_completely_blank(self):
        records=json.loads(DEFAULT_RECORDS.read_text())
        self.assertEqual(records['history'],[])
        self.assertIsNone(records['schedule_evidence'])
        self.assertEqual(len(records['assignments']),51)
        self.assertEqual(len(records['policies']),18)
        self.assertEqual(set(records['policies']),set(POLICIES))
        for section in ['policies','assignments']:
            for row in records[section].values():
                for who in REVIEWERS:self.assertEqual(row[who],{'decision':'','reason':'','target_digest':''})
        self.assertEqual(records['assignments']['Long']['selected_foil'],'')

    def test_meeting_checklist_has_51_rows_and_conditional_long(self):
        text=(HANDOFF/'week6_final_approval_for_phoebe_diya.md').read_text()
        table=text.split('## All 51 assignments',1)[1]
        entries=[line for line in table.splitlines() if line.startswith('| ') and not line.startswith('| List /')]
        self.assertEqual(len(entries),51)
        self.assertTrue(all(line.endswith('|  |  |') for line in entries))
        self.assertIn('conditional okay',text)
        self.assertIn('NOT APPROVED, NOT FROZEN',text)
        for name in ['Window / window','King / king','Music / music']:self.assertIn(name,text)

    def test_week7_handoff_uses_verified_tokenizer_evidence(self):
        text=(HANDOFF/'week7_technical_handoff.md').read_text()
        for value in ['7ae557604adf67be50417f59c2c2f167def9a775','32,768','512','2,048','4,096','9,180','24 documents','72 complete chat prompts','not final decoding','response runner','parser','target','decoding']:
            self.assertIn(value,text)

    def test_saved_readiness_is_expected_block_and_no_approved_manifest(self):
        report=json.loads((HANDOFF/'readiness_check.json').read_text())
        self.assertFalse(report['ready'])
        self.assertEqual(report['assigned_foils'],50)
        self.assertEqual(len(report['scores']),50)
        self.assertTrue(any('schedule' in e.lower() for e in report['issues']))
        self.assertFalse((HANDOFF/'approved_foil_manifest.json').exists())


if __name__=='__main__':unittest.main()
