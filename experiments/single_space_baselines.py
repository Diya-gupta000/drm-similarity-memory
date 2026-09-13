"""Regenerate descriptive/in-sample calibrated single-space baselines."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import importlib.metadata
import numpy as np
import pandas as pd
from similarity import LSASpace, GloVeSpace, BareTransformerSpace, PhonologicalSpace
from similarity.published_bas import PublishedBASSpace
from similarity.common import ROOT, normalize_word
from tools.correlate_similarity_spaces import load_pairs, load_spaces, score_pairs, ORDER
from models.global_matching import summed_activation, fit_calibration
from eval.metrics import evaluate


def complete_support(table):
    return table.groupby('list', sort=True)[list(ORDER)].agg(lambda x: len(x)==15 and x.notna().all())


def run(output=ROOT/'results/single_space_baselines'):
    subprocess.run([str(ROOT/'.venv/bin/python'), str(ROOT/'tools/verify_checksums.py'), str(ROOT/'data/v1.0/SHA256SUMS')], check=True)
    spaces=dict(zip(ORDER, (PublishedBASSpace(), LSASpace(), GloVeSpace(), BareTransformerSpace(), PhonologicalSpace())))
    table=score_pairs(load_pairs(), spaces)
    support=complete_support(table)
    common=support.all(axis=1)
    outcomes=pd.read_csv(ROOT/'data/v1.0/appendix_b.csv',usecols=['critical_item','false_recall','false_recognition']).set_index('critical_item')
    outcomes.index=outcomes.index.map(normalize_word)
    records=[]; metrics=[]; exclusions=[]
    for name in ORDER:
        for row in table[table[name].isna()].itertuples(index=False):
            exclusions.append(dict(space=name,list=row.list,position=row.position,word=row.study_word,critical_lure=row.critical_lure,reason='unavailable similarity in frozen representation'))
    for kind in ['primary_common','secondary_space_specific']:
        for name in ORDER:
            eligible=common if kind=='primary_common' else support[name]
            activations={key:summed_activation(group[name].to_numpy()) for key,group in table.groupby('list',sort=True) if support.loc[key,name]}
            lists=sorted(eligible[eligible].index)
            x=np.array([activations[key] for key in lists])
            for outcome in ['false_recall','false_recognition']:
                y=np.array([outcomes.loc[normalize_word(key),outcome] for key in lists])
                fit=fit_calibration(x,y); prediction=fit.predict(x)
                metrics.append(dict(support_type=kind,space=name,space_name=spaces[name].name,outcome=outcome,expected_lists=len(support),n_lists=len(lists),excluded_lists=';'.join(sorted(eligible[~eligible].index)),interpretation='descriptive/in-sample calibrated baseline',**evaluate(y,prediction,x),intercept=fit.intercept,slope=fit.slope,out_of_range_count=int(((prediction<0)|(prediction>1)).sum())))
                for key in support.index:
                    included=bool(eligible.loc[key]); activation=activations.get(key)
                    observed=float(outcomes.loc[normalize_word(key),outcome])
                    pred=float(fit.predict(activation)) if included else None
                    missing_spaces=[s for s in ORDER if not support.loc[key,s]]
                    records.append(dict(support_type=kind,space=name,outcome=outcome,list=key,included=included,available_pairs=int(table.loc[table['list']==key,name].notna().sum()),activation=activation,observed=observed,prediction=pred,residual=pred-observed if included else None,out_of_range=(pred<0 or pred>1) if included else None,exclusion_reason='' if included else 'incomplete required space(s): '+','.join(missing_spaces if kind=='primary_common' else [name])))
    output=Path(output); output.mkdir(parents=True,exist_ok=True)
    frame=pd.DataFrame(metrics)
    for kind in ['primary_common','secondary_space_specific']:
        frame[frame.support_type==kind].to_csv(output/f'{kind}_metrics.csv',index=False,float_format='%.17g',na_rep='NA')
    pd.DataFrame(records).to_csv(output/'list_predictions.csv',index=False,float_format='%.17g',na_rep='NA')
    pd.DataFrame(exclusions).to_csv(output/'missing_pairs.csv',index=False)
    table.to_csv(output/'pair_similarities.csv',index=False,float_format='%.17g',na_rep='NA')
    paths=set()
    for directory in ['models','similarity','eval','experiments','tools']:
        paths.update((ROOT/directory).glob('*.py'))
    for directory in ['data/v1.0','data/lsa','data/embeddings','data/transformer']:
        paths.update(p for p in (ROOT/directory).iterdir() if p.is_file())
    paths.update([ROOT/'data/phonemes.csv',ROOT/'docs/project_plan.md',ROOT/'requirements.txt'])
    provenance=dict(code_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),code_identity='commit plus recorded working-file hashes',command='.venv/bin/python -m experiments.single_space_baselines',activation='sum of exactly 15 native similarities',calibration='least squares; intercept free; slope >= 0; constant activation => slope 0; no clipping; separate outcome/support fits',interpretation='descriptive/in-sample calibrated baseline',primary_lists=sorted(common[common].index),complete_counts={k:int(v) for k,v in support.sum().items()},bas_source='data/v1.0/appendix_a.csv:bas; studied word -> lure',transformer='bare; settings in hashed data/transformer/metadata.json',residual='prediction minus observed',hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)},packages={p:importlib.metadata.version(p) for p in ['numpy','scipy','pandas']})
    (output/'provenance.json').write_text(json.dumps(provenance,indent=2,sort_keys=True)+'\n')
    return frame


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,default=ROOT/'results/single_space_baselines')
    print(run(parser.parse_args().output_dir).to_string(index=False))
