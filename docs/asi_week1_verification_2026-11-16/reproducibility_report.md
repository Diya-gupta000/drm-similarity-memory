# Offline and live reproducibility

**Offline VERIFIED with the archived inputs named below.** Existing material bytes were regenerated from the frozen gap lengths, filler rules, seeds and ordered list entries. Tokenizers recounted documents and rendered prompts. The original scoring and figure scripts ran on scratch copies of the saved responses. The [execution receipt](evidence/replay_receipt.txt) records the counts. This verifies replay of the frozen design and replies. It does not recover model weights or rerun the hosted experiment.

**Clean-checkout portability PARTIAL.** The short recall inputs reside in the pinned Git object. The recognition, long-stage, derived results and one binary scorer required for verification are local and untracked in the inspected checkout. Given those exact files, the workflow ran without credentials, additional private inputs, or undocumented manual scoring. A clone alone lacks the local inputs. The scratch copy explicitly included the scorer and the approved foil manifest. The existing 128K/extended instructions assume the local evidence is already present.

**Live UNAVAILABLE.** No live requests were made or required. The recorded model IDs, request settings and usage do not establish the NVIDIA backend build, deployed tokenizer or runtime details. New outputs could vary even with the same request.

## Experiment status

VERIFIED means the listed archived inputs, scores and figures were replayed. PARTIAL describes an incomplete portable package or specific evidence component. FAILED means a comparison disagreed. UNAVAILABLE means the required evidence is absent or the event could not be replayed from an archive. A saved infrastructure failure can itself be reproduced as a failure record.

| Experiment | Offline with named inputs | Evidence from the executed run |
| --- | --- | --- |
| Lightning 36K a/digits/foil pilot | VERIFIED | Recounted all 27 document/prompt pairs and replies, regenerated `per_run.csv` and the report. The foil screen reran for the six archived foil/list pairs. No standalone pilot figure was archived. |
| Lightning 36K @ pilot | VERIFIED | Recounted all nine new replies and reran the comparison with reused a replies. Matched `per_run.csv`. No standalone pilot figure was archived. |
| Lightning 16K–60K recall sweep | VERIFIED | Replayed all 180 canonical replies and 90 distinct study documents, including foil-word filler. Saved CSVs matched byte-for-byte, PNG matched pixel-for-pixel, and all 175 SVG paths matched. |
| Lightning 16K–60K recognition | VERIFIED | 75 material replays, 225 distinct rendered payloads, 405 raw labels and prompt-usage matches. Reproduced tables and two figures. The separate Anger analysis independently rebuilt five summary tables. |
| Nano Omni 16K–60K recognition | VERIFIED for recorded run | 75 material replays, 225 rendered payloads, 404 valid replies with matching prompt usage and one logged terminal timeout. The missing response is UNAVAILABLE. Reproduced the seven CSVs and two figures. |
| Lightning 128K | VERIFIED | 27 study slots and 108 payloads replayed. All 108 scoreable or valid replies, both figures and all four CSVs matched. |
| Lightning 256K | VERIFIED | 27 slots and 108 payloads replayed. All 108 scoreable or valid replies, tables and six-panel figure matched. |
| Lightning 384K | VERIFIED | 27 slots and 108 payloads replayed. All 108 scoreable or valid replies, tables and six-panel figure matched. The attempt ledger preserves both recovered timeouts. |
| Lightning 512K | VERIFIED | 27 slots and 108 payloads replayed. All 108 scoreable or valid replies, tables and eight-panel figure matched. |
| Lightning 768K | VERIFIED | 27 slots and 108 payloads replayed. All 108 scoreable or valid replies, tables and eight-panel figure matched. |
| Pooled and paired derivatives | VERIFIED | Pooled long tables and four figures matched. Nano/Lightning pairing reproduced 405 slots, 404 valid pairs and 24 disagreements. The primary digits-only analysis reproduced its four CSVs, two PNGs and both PDF rasters. |
| Published human model comparisons | VERIFIED in prior audit | Existing [human verification](../phoebe_asi_results_audit_2026-11-13/human_analysis_verification.md) records the scratch rerun and its source limitations. This session reused that evidence. |

The [CSV manifest](evidence/table_comparison.csv) has 61 byte-identical comparisons. The [PNG manifest](evidence/figure_comparison.csv) has 17 pixel-identical comparisons. The 256K and 384K archived figures have six panels. The current renderer produces eight; the comparison script restores the older panel selection and height in memory and renders them from the reproduced tables. The two PDF comparisons use 100-dpi raster output. Exact bytes are unnecessary for formats that embed export metadata. The archived `smoke_scores.csv` is an intermediate convenience export; the same nine bodies were independently checked in the 405-slot cohort.

## Replay the archived NVIDIA work

Use Python 3.12, `tokenizers==0.22.2`, `Jinja2==3.1.6`, `requests==2.34.2`, and `matplotlib==3.10.8` with NumPy and Pillow. Use Git to read the pinned object and optionally Poppler to compare PDF raster output. Install these packages in a temporary environment. The pinned tokenizer files are archived and require no download. The package installation used PyPI. Experimental data handling was offline. 

Run the following from the repository root with the chosen Python on PATH. Keep the original project read-only during replay. The analysis entry points write inside their own experiment directories, which is why the commands use copies.

```sh
repo=$(pwd)
week1="$repo/docs/asi_week1_verification_2026-11-16"
scratch=$(mktemp -d)
pin=044ef889586cafca1e090e1c9dbf3180972ced27
git archive "$pin" output/nvidia_filler_pilot_2026-11-07 \
  output/nvidia_at_filler_2026-11-08 output/nvidia_length_sweep_2026-11-08 \
  tools data/v1.0 tests/test_nvidia_length_sweep.py \
  experiments/qwen_smoke_config.json \
  data/qc/week6_2026-10-19/final_release_2026-10-21/approved_foil_manifest.json \
  data/qc/week6_2026-10-19/proposed_foil_vectors.npz \
  data/embeddings/required_vectors.npz | tar -xf - -C "$scratch"

mkdir -p "$scratch/results" "$scratch/docs" "$scratch/evidence"
cp -R "$repo"/results/nvidia_* "$scratch/results/"
cp -R "$repo/docs/phoebe_asi_results_audit_2026-11-13" "$scratch/docs/"
mkdir -p "$scratch/docs/qwen3_candidate_2026-11-07"
cp "$repo/docs/qwen3_candidate_2026-11-07/protocol.md" \
  "$scratch/docs/qwen3_candidate_2026-11-07/"
scorer=data/qc/week8_qwen3_preparation_2026-10-31/scoring.py
mkdir -p "$scratch/$(dirname "$scorer")"
cp "$repo/$scorer" "$scratch/$scorer"
ln -s "$repo/.git" "$scratch/.git"

cd "$scratch"
export PYTHONPATH="$scratch${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1
export MPLCONFIGDIR="$scratch/matplotlib-cache"
python "$week1/verify_recall.py" "$scratch" "$scratch/evidence"
python docs/phoebe_asi_results_audit_2026-11-13/evidence/verify_tokens.py "$scratch"

python tools/run_nvidia_filler_pilot.py report
python tools/run_nvidia_at_filler.py report
python tools/run_nvidia_length_sweep.py report
python tools/run_nvidia_length_sweep.py plot
python results/nvidia_128k_matched_recall_recognition/analyze.py "$scratch" --plot
for length in 256000 384000 512000 768000; do
  mv "results/nvidia_extended_context_2026_11/$length/length_comparison.png" \
    "$scratch/${length}-original.png"
done
python results/nvidia_extended_context_2026_11/analyze_stress.py "$scratch"
python results/nvidia_tagged_recognition/analyze_full.py \
  output/nvidia_length_sweep_2026-11-08/summary.json
python results/nvidia_tagged_recognition/audit_anger/audit.py
python results/nvidia_nano_omni_recognition/analyze.py
python results/nvidia_recognition_paired_analysis/analyze.py
python results/nvidia_lightning_digits_only/analyze.py
python "$week1/compare_replay.py" "$repo" "$scratch" "$scratch/evidence"
```

For the two 36K pilots and short sweep, the independent script verifies the exact document and request from the original events, then compares each successful API body's usage and score. For 128K–768K and short recognition, the original token verifier validates frozen files and reproduces material bytes and token offsets, including all four prompts for each of the 27 matched slots at each long length. Recognition scores are computed from the saved bodies by the experiment analyzers. We also reran the prior audit’s `audit()` function using the frozen Appendix A lists for both short recognition collections and all five long stages. It checked 405 Lightning short, 404 Nano short and 540 long raw bodies against the archived model IDs, usage, scores and attempt records. The output and code are [indexed alongside their sources](experiment_inventory.md).

The pilot's screening check can be rerun with `screen_foils(read_lists())` from the archived `tools.run_nvidia_filler_pilot` module and compared with `output/nvidia_filler_pilot_2026-11-07/foil_screening.json`. NumPy reproduced all saved cosines, means and maxima within (10^{-7}). The human-selected approved foil list is a frozen design input. No new foil selection is required. For vector figures, compare the `d` attributes of the short sweep SVG paths and run `pdftoppm -r 100 -singlefile -png` on each original and replayed digits PDF, then compare corresponding PNGs.
