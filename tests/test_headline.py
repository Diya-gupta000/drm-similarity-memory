"""Week 13 source tracing, plot data, corruption detection and clean regeneration."""
import ast
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from similarity.common import ROOT
from tools import build_headline_figure as headline
from run_all import run_headline

OUTPUTS = ('results/headline_comparison.csv', 'results/headline_qc.csv',
           'results/headline_audit.json', 'results/README.md', 'figs/headline_comparison.png')


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def protected_hashes():
    return {str(p.relative_to(ROOT)): digest(p)
            for directory in ['data', 'models', 'similarity', 'eval', 'experiments',
                              'results/recall_cv', 'results/recognition_cv']
            for p in (ROOT / directory).rglob('*') if p.is_file() and '__pycache__' not in p.parts}


@pytest.fixture(scope='module')
def generated(tmp_path_factory):
    root = tmp_path_factory.mktemp('headline')
    headline.build(root)
    return root


def test_ten_rows_all_spaces_support_and_exact_sources(generated):
    table = headline.read(generated / OUTPUTS[0])
    assert len(table) == 10
    assert not table.duplicated(['behavior', 'space']).any()
    assert (table.n_lists == 51).all()
    for behavior in headline.BEHAVIORS:
        subset = table[table.behavior == behavior]
        assert subset.space.tolist() == list(headline.ORDER)
        sources = {name: headline.read(ROOT / 'results' / (behavior + '_cv') / name).set_index('space')
                   for name in ['metrics.csv', 'bootstrap_intervals.csv']}
        for row in subset.to_dict('records'):
            for q, (filename, column) in headline.MAPPING.items():
                assert row[q] == sources[filename].loc[row['space'], column]
    qc = headline.read(generated / 'results/headline_qc.csv')
    assert len(qc) == 100 and qc['match'].all()
    np.testing.assert_array_equal(qc.source_value, qc.headline_value)


@pytest.mark.parametrize('behavior,space,rmse,lower,upper', [
    ('recall', 'bas', '0.152068', '0.128217', '0.175464'),
    ('recall', 'lsa', '0.198166', '0.166672', '0.230055'),
    ('recall', 'glove', '0.191298', '0.165213', '0.215108'),
    ('recall', 'transformer', '0.192746', '0.164716', '0.218759'),
    ('recall', 'phonological', '0.191270', '0.165972', '0.214506'),
    ('recognition', 'bas', '0.111430', '0.094292', '0.127641'),
    ('recognition', 'lsa', '0.121583', '0.103731', '0.138624'),
    ('recognition', 'glove', '0.117179', '0.098060', '0.135184'),
    ('recognition', 'transformer', '0.111217', '0.091922', '0.131171'),
    ('recognition', 'phonological', '0.121743', '0.102947', '0.140788'),
])
def test_finalized_expected_values(generated, behavior, space, rmse, lower, upper):
    table = headline.read(generated / OUTPUTS[0]).set_index(['behavior', 'space'])
    row = table.loc[(behavior, space)]
    assert tuple(f'{row[k]:.6f}' for k in ['rmse', 'rmse_ci_lower', 'rmse_ci_upper']) == (rmse, lower, upper)


def test_plot_artists_receive_serialized_source_data(monkeypatch, tmp_path, generated):
    from matplotlib.axes import Axes
    original = Axes.errorbar
    seen = []
    def checked(self, x, y, *args, **kwargs):
        seen.append((np.array(y), np.array(kwargs['yerr'])))
        return original(self, x, y, *args, **kwargs)
    monkeypatch.setattr(Axes, 'errorbar', checked)
    table = headline.read(generated / OUTPUTS[0])
    headline.plot(table, tmp_path / 'plot.png')
    assert len(seen) == 2
    for (points, errors), behavior in zip(seen, headline.BEHAVIORS):
        t = table[table.behavior == behavior]
        np.testing.assert_array_equal(points, t.rmse)
        np.testing.assert_array_equal(errors, np.vstack([t.rmse-t.rmse_ci_lower, t.rmse_ci_upper-t.rmse]))
    assert digest(tmp_path / 'plot.png') == digest(generated / OUTPUTS[-1])


@pytest.mark.parametrize('filename,column,message', [
    ('metrics.csv', 'rmse', 'Held-out metrics'),
    ('bootstrap_intervals.csv', 'ci_lower', 'Bootstrap intervals'),
    ('fold_predictions.csv', 'predicted_false_recognition', 'Training-only fold'),
    ('list_scores.csv', 'bas', 'Frozen cubic'),
])
def test_deep_trace_rejects_self_consistent_hash_but_corrupt_results(tmp_path, filename, column, message):
    copied = tmp_path / 'recognition'
    shutil.copytree(ROOT / 'results/recognition_cv', copied)
    frame = headline.read(copied / filename)
    frame.loc[0, column] += .01
    (copied / filename).write_bytes(headline.csv_bytes(frame))
    meta = json.loads((copied / 'provenance.json').read_text())
    meta['output_hashes'][filename] = digest(copied / filename)
    (copied / 'provenance.json').write_text(json.dumps(meta))
    with pytest.raises(ValueError, match=message):
        headline.build(tmp_path / 'out', directories={
            'recall': ROOT / 'results/recall_cv', 'recognition': copied})


def test_wrong_recognition_criterion_rejected(tmp_path):
    copied = tmp_path / 'recognition'
    shutil.copytree(ROOT / 'results/recognition_cv', copied)
    meta = json.loads((copied / 'provenance.json').read_text())
    meta['criterion'] = 'false_recognition_2001'
    (copied / 'provenance.json').write_text(json.dumps(meta))
    with pytest.raises(ValueError, match='CD_Raw'):
        headline.build(tmp_path / 'out', directories={
            'recall': ROOT / 'results/recall_cv', 'recognition': copied})


def test_no_embedded_result_constants():
    # Source-derived floating outcome values must not occur as code constants.
    values = set()
    for b in headline.BEHAVIORS:
        for name, columns in [('metrics.csv', ['rmse','mae','pearson_r','spearman_rho']),
                              ('bootstrap_intervals.csv', ['ci_lower','ci_upper'])]:
            frame = headline.read(ROOT / 'results' / (b+'_cv') / name)
            for column in columns:
                values.update(float(v) for v in frame[column] if abs(v) not in (0, 1))
    for path in [ROOT/'tools/build_headline_figure.py', ROOT/'run_all.py']:
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                assert node.value not in values


def test_narrative_numeric_rounding_and_caveats(generated):
    text = (generated / 'results/README.md').read_text()
    table = headline.read(generated / OUTPUTS[0]).set_index(['behavior','space'])
    paragraph = text.split('## Reusable results paragraph\n\n')[1].split('\n\n')[0]
    for key in [('recall','bas'), ('recognition','transformer'), ('recognition','bas')]:
        for column in ['rmse','rmse_ci_lower','rmse_ci_upper']:
            assert f'{table.loc[key,column]:.4f}' in paragraph
    assert 'interval included zero' in paragraph and 'different study criteria' in paragraph
    assert '50/51' in text and '51/51' in text and '9/10' in text
    assert 'not run' in text and 'CD_Raw' in text


def test_run_all_recomputes_and_is_deterministic(tmp_path, generated):
    before = protected_hashes()
    work = tmp_path / 'work'; (work/'recognition_cv').mkdir(parents=True)
    (work/'recognition_cv/metrics.csv').write_text('corrupt stale output\n')
    run_headline(tmp_path/'out', work)
    first = {name: digest(tmp_path/'out'/name) for name in OUTPUTS}
    run_headline(tmp_path/'out', work)
    assert first == {name: digest(tmp_path/'out'/name) for name in OUTPUTS}
    for name in OUTPUTS:
        assert (tmp_path/'out'/name).read_bytes() == (generated/name).read_bytes(), name
    assert before == protected_hashes()


def test_clean_checkout_run_all_exact(tmp_path, generated):
    before = protected_hashes()
    checkout = tmp_path/'clean'
    subprocess.run(['git','clone','--shared','--quiet',str(ROOT),str(checkout)],check=True,capture_output=True)
    # Overlay the precise uncommitted presentation code. Scientific inputs stay
    # at HEAD, and no generated headline files are copied into this checkout.
    for name in ['tools/build_headline_figure.py','run_all.py','.gitignore']:
        shutil.copy2(ROOT/name, checkout/name)
    (checkout/'.venv').symlink_to(ROOT/'.venv', target_is_directory=True)
    # Remove derived headline files in the isolated clone so the test also
    # works after this presentation milestone is committed.
    for name in OUTPUTS:
        (checkout/name).unlink(missing_ok=True)
    assert not (checkout/'figs/headline_comparison.png').exists()
    for unused in range(2):
        result = subprocess.run([str(checkout/'.venv/bin/python'),'run_all.py','--headline-only'],cwd=checkout,
                                capture_output=True,text=True,timeout=120)
        assert result.returncode == 0, result.stdout + result.stderr
        for name in OUTPUTS:
            assert (checkout/name).read_bytes() == (generated/name).read_bytes(), name
    for behavior in headline.BEHAVIORS:
        for name in headline.SCIENTIFIC_FILES:
            assert (checkout/'.week13-derived'/(behavior+'_cv')/name).read_bytes() == (
                ROOT/'results'/(behavior+'_cv')/name).read_bytes()
    assert before == protected_hashes()
