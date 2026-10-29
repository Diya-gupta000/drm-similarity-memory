"""Read-only proposal snapshot -> blank two-reviewer Markdown approval sheet."""
import csv
from pathlib import Path
from tools.propose_week6_foils import ROOT,OUT,sha

D=OUT/'approval_and_integration_2026-10-20'
SOURCE=OUT/'provisional_51_2026-10-20/foil_manifest_51.csv'
DECISIONS=[
 ('Frequency tolerance','Uniform absolute Zipf gap ≤1.00 using wordfreq 3.1.1 English large. Proposed after feasibility failures, not a priori; up to tenfold mismatch, observed maximum 0.99.'),
 ('Word length','Absolute length gap ≤1 letter, counting the lowercase alphabetic spellings.'),
 ('Maximum similarity','GloVe 6B 300d maximum cosine ≤0.20 over the lure and all 15 studied words.'),
 ('Mean similarity','GloVe 6B 300d mean cosine ≤0.10 over the same 16 references, keeping negative cosines.'),
 ('Lexical exclusions','Approve/revise foil_lexical_exclusions.json and sensitivity_lexical_exclusions.json; exclude all original 55 lists’ studied entries, lures, phrase components and documented plural/irregular variants. Reject salient names, conversational forms and meaningful associations; allow ordinary plural nouns/base verbs/lexicalized activity nouns only as explicitly reviewed.'),
 ('Conventional shortenings','PROPOSED allowance for conventional dictionary nouns such as app and blog, and ebook/e-book. Does not admit arbitrary acronyms or colloquial responses. Review Long–app, Wish–blog and Stove–ebook individually.'),
 ('Selection and assignments','Seed 20261019; retain the other 48 reviewed assignments and provisionally use Long–app, Man–cent, Slow–hall. Approve each of the 51 rows below separately; all scores and recommendations remain advice.'),
 ('Document matching','Proposed whole-token Unicode/case normalization, global study/lure/foil exclusions, conservative variants and ebook aliases; only trusted exact intended study spans are exempt. Final tokenization, complete prompts and output-capacity checks must pass before any model call.'),
 ('Protocol and remaining settings','51 lists × 2 conditions × 3 lengths (512/2048/4096) × 10 filler versions; full-list 1 recall + 3 recognition and zero-word 2 recognition = 9,180 calls. Still decide filler/placement, target rotation, tokenizer/model revision, context limit and per-call generation reservations; separate revised schedule unavailable.')]

def paired():
    return ['- [ ] Phoebe approves. Notes: ______________________________',
            '- [ ] Diya approves. Notes: ______________________________','']

def main():
    D.mkdir(exist_ok=True);rows=list(csv.DictReader(SOURCE.open()))
    lines=['# ASI Week 6 — joint scientific approval sheet','',
      '**ALL ITEMS PROPOSED — NOTHING APPROVED OR FROZEN.**',
      'Leave a checkbox blank unless that reviewer approves; use notes for rejection, changes or deferral. No checkbox is preselected. Each reviewer has separate notes for every decision and assignment.',
      '',f'Source manifest SHA256: `{sha(SOURCE)}`.',
      'Source: [complete manifest](../provisional_51_2026-10-20/foil_manifest_51.csv); it contains the exact 15 studied words for each list. Displayed cosine scores are rounded to six decimals; full precision remains in the source.',
      '', '## Scientific decisions','']
    for index,(label,explanation) in enumerate(DECISIONS,1):
        lines.extend([f'### D{index}. {label}',explanation,'']+paired())
    lines.extend(['## All 51 proposed foil assignments','',
      'L = absolute letter gap; Z = absolute Zipf gap; max/mean = GloVe cosine across all 16 references. Every row passes the proposed numerical screen; approval remains blank.',''])
    for index,r in enumerate(rows,1):
        lines.extend([f"### F{index:02}. {r['DRM list']} — foil **{r['Proposed foil']}**",
            f"Critical lure: **{r['Critical lure']}**. L={r['Word-length difference']}; Z={float(r['Zipf frequency difference']):.2f}; max={float(r['Maximum GloVe cosine']):.6f}; mean={float(r['Mean GloVe cosine']):.6f}.",
            'Review concern: '+r['Lexical review flags'],'']+paired())
    text='\n'.join(lines)+'\n';path=D/'scientific_approval_sheet.md'
    if path.exists() and path.read_text()!=text:raise ValueError('Preserving existing approval sheet: review edits or source changed; create an explicit new version')
    path.write_text(text)
    print('Prepared 9 scientific decisions + 51 assignments; 120 blank reviewer checkboxes and notes.')

if __name__=='__main__':main()
