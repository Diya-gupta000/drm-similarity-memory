# Source provenance

Unless otherwise noted, files listed here were downloaded on **2026-08-16**
and preserved under their original filenames without cleaning,
transformation, merging, column renaming, analysis, or modeling.

## DistilBERT transformer embeddings (Space 4)

- **Resource:** `distilbert/distilbert-base-uncased`
- **Provider:** Hugging Face model repository; pretrained DistilBERT model
- **Exact revision:** `12040accade4e8a0f71eabdb258fecc2e7e948be`
- **Project role:** Frozen transformer-derived representational geometry for
  Space 4, not a source of false-memory outcomes or a behavioral LLM test
- **Generation software:** `transformers==4.57.6`, `torch==2.8.0`
- **Local handling:** The pinned model weights remain outside Git under ignored
  `data/transformer/.cache/`. Install `requirements-transformer.txt` and run
  `.venv/bin/python -m tools.cache_transformer_embeddings` to regenerate the
  compact project cache.
- **Committed artifact:** `data/transformer/required_vectors.npz` contains only
  the sorted 779-word project vocabulary and separate bare and carrier float32
  matrices of shape `(779, 768)`. Its SHA-256 is
  `85f451acddc935b4a81a42d2cfb75bad7ffc66e922f1a6dd869c6349f5e48be1`.
- **Representations:** The isolated bare word is the prespecified primary
  representation. Target tokens from the single fixed neutral carrier
  `The word is {target}.` form the prespecified robustness representation.
- **Extraction and similarity:** Final-hidden-layer vectors are retained for
  target tokens only. Multiple target subtokens are pooled by an equal
  arithmetic mean. Cosine similarity is computed after L2 normalization.
- **Selection boundary:** Model, layer, and pooling are fixed reproducible
  implementation choices made independently of false-recall and
  false-recognition outcomes; they are not claimed to be uniquely
  scientifically privileged.

## CMU Pronouncing Dictionary

- **Resource:** Carnegie Mellon University Pronouncing Dictionary (CMUdict)
- **Pinned release:** Python `cmudict` package 1.1.1 (the package does not
  expose a separate upstream dictionary release identifier)
- **Package URL:** https://pypi.org/project/cmudict/1.1.1/
- **Upstream URL:** http://www.speech.cs.cmu.edu/cgi-bin/cmudict
- **Source-code/distribution URL:** https://github.com/prosegrinder/python-cmudict
- **Access date:** 2026-09-06
- **Notation:** ARPAbet phoneme sequences with 0/1/2 lexical-stress digits
- **Dictionary artifact SHA-256:**
  `81917843c7f44ce2b094ac63873c2c7a4cf802040792c455ba3ca406891c3d22`
- **License:** GPL-3.0-or-later for the Python wrapper. The bundled dictionary
  README says research and commercial use are unrestricted with an
  acknowledgment request; its bundled license permits source and binary
  redistribution with notice and disclaimer retention.
- **Local handling:** `cmudict==1.1.1` is pinned in `requirements.txt`.
  `tools/build_phonemes.py` looks up the 779 unique frozen DRM forms using only
  case-folding and whitespace normalization. It stores CMUdict's first-listed
  pronunciation as a proposed primary, retains all variants, and also derives
  a stress-free primary by removing only terminal ARPAbet stress digits. No
  pronunciation is guessed for missing entries.

## GloVe 6B static word embeddings

- **Resource:** GloVe 6B, 300-dimensional vectors
- **Provider:** Stanford NLP Group
- **Original project page:** https://nlp.stanford.edu/projects/glove/
- **Exact download URL:** https://nlp.stanford.edu/data/glove.6B.zip
- **Acquisition date:** 2026-08-23
- **Archive filename:** `glove.6B.zip`
- **Selected member/release:** `glove.6B.300d.txt` (`glove.6B.300d`)
- **Archive SHA-256 observed after download:**
  `617afb2fe6cbd085c235baf7a465b96f4112bd7f7ccb2b2cbd649fed9cbcf2fb`
- **Selected member SHA-256:**
  `91125602f730fea7ca768736c6f442e668b49db095682bf2aad375db061c21ed`
- **Description:** Fixed, context-independent 300-dimensional vectors trained
  on Wikipedia 2014 and Gigaword 5 (6 billion tokens; 400,000-token uncased
  vocabulary, as described by the provider).
- **Local handling:** The full archive and selected member remain in ignored
  `data/embeddings/.cache/` storage. `data/embeddings/required_vectors.npz`
  contains only the Appendix A/B vocabulary vectors, with extraction,
  normalization, coverage, and committed-artifact checksums recorded in
  `data/embeddings/README.md` and `data/embeddings/metadata.json`.
- **Checksum limitation:** Stanford does not publish an authoritative digest
  beside the archive. The recorded locally observed digest is enforced for
  later or independently supplied copies and is not publisher-issued.
- **Selection rule:** This is the single primary static space because it is a
  fixed, widely used pretrained distributional baseline with the same 300d
  scale as the LSA comparison. Selection was independent of
  false-recall and false-recognition outcome performance. Outcome values are
  not used for vocabulary construction, normalization, vector preparation,
  similarity scoring, or coverage decisions; complete source-data validation
  remains an independent step.

## TASA pretrained LSA space

- **Resource:** TASA English LSA space, 300 dimensions
- **Provider:** Fritz Günther
- **Documentation:** https://sites.google.com/site/fritzgntr/software-resources/semantic_spaces
- **Direct public artifact:** https://drive.google.com/file/d/1PjSy9qyy7Sh3T9higCPqtgnG0_ffiuBC/view
- **Acquisition date:** 2026-08-28
- **Original filename:** `TASA.rda`
- **Bytes:** 181,183,013
- **SHA-256:** `010fffbbfd435c840d556083b06bef56df459631214fe30de711b21584e5d0ed`
- **Description:** Public pretrained English LSA matrix with 300 dimensions,
  built from 37,651 TASA documents and containing 92,393 word vectors.
- **Provider warning:** Calculations in this space do not necessarily match
  the historical LSA website because different construction parameters were
  used.
- **Citation:** Günther, F., Dudschig, C., & Kaup, B. (2015). LSAfun—An R
  package for computations based on Latent Semantic Analysis. *Behavior
  Research Methods, 47*, 930–944. https://doi.org/10.3758/s13428-014-0529-0
- **Local handling:** The original remains under ignored
  `data/lsa/.cache/TASA.rda`. `data/lsa/required_vectors.npz` is a DRM-only
  subset with coverage and metadata; no fitting or vector modification beyond
  float32 storage was performed.
- **Classification:** Actual pretrained LSA. The predetermined “LSA-family
  stand-in” fallback was not used.

## Roediger et al. (2001)

- **Source title:** Factors that determine false recall: A multiple regression
  analysis
- **Authors:** Henry L. Roediger III, Jason M. Watson, Kathleen B. McDermott,
  and David A. Gallo
- **Publication/year:** *Psychonomic Bulletin & Review* (2001), 8(3), 385-407
- **DOI:** https://doi.org/10.3758/BF03196177
- **Local verification date:** 2026-08-19
- **Acquisition note:** The project owner established the local PDF as the
  authoritative data-entry source. The exact acquisition date, original
  filename, and download URL were not supplied, so they are not inferred here.
  The local file's title, authors, journal, year, volume, issue, and printed
  page range agree with the DOI record. Appendix A is on PDF pages 15-21
  (printed journal pages 399-405), and Appendix B is on PDF page 22 (printed
  journal page 406).

| Local repository path | Bytes | SHA-256 | Type | Brief description |
| --- | ---: | --- | --- | --- |
| `references/roediger_2001/Roediger_et_al_2001.pdf` | 263,090 | `6dbf668da0c6f9582ba982c03914554aa2502894ac008a0213727e48027532f2` | Authoritative source paper | Complete 23-page article containing the published Appendix A list-level word/BAS/FAS tables and Appendix B 55-list data matrix. |

## University of South Florida Free Association Norms

- **Source title:** University of South Florida Free Association Norms,
  Appendix A: Cue-Target Pairs
- **Authors:** Douglas L. Nelson, Cathy L. McEvoy, and Thomas A. Schreiber
- **Publication/year:** *The University of South Florida word association,
  rhyme, and word fragment norms* (1998)
- **Canonical project URL:** https://w3.usf.edu/FreeAssociation/
- **Canonical Appendix A URL:** https://w3.usf.edu/FreeAssociation/AppendixA/
- **Acquisition note:** No mirror was used. The canonical USF server's HTTPS
  certificate did not validate in the download environment, but the same
  authoritative `w3.usf.edu` server made the original files available over
  HTTP. The exact official HTTP file URLs used are recorded below.

| Original filename | Local repository path | Exact download URL | Download date | Bytes | SHA-256 | Type | Brief description |
| --- | --- | --- | --- | ---: | --- | --- | --- |
| `Cue_Target_Pairs.A-B` | `data/raw/usf_free_association/Cue_Target_Pairs.A-B` | http://w3.usf.edu/FreeAssociation/AppendixA/Cue_Target_Pairs.A-B | 2026-08-16 | 1,209,794 | `8054e6d4f804b35ddc0c21ae76455ab07d3b8b0d2378dbe1242f0f20d1ea0655` | Raw data | Original comma-delimited Appendix A cue-target records for cues beginning A-B. |
| `Cue_Target_Pairs.C` | `data/raw/usf_free_association/Cue_Target_Pairs.C` | http://w3.usf.edu/FreeAssociation/AppendixA/Cue_Target_Pairs.C | 2026-08-16 | 1,087,020 | `443c30bd97b339ddc743e29dc922397716e4486295f089468d50726de3df5de0` | Raw data | Original comma-delimited Appendix A cue-target records for cues beginning C. |
| `Cue_Target_Pairs.D-F` | `data/raw/usf_free_association/Cue_Target_Pairs.D-F` | http://w3.usf.edu/FreeAssociation/AppendixA/Cue_Target_Pairs.D-F | 2026-08-16 | 1,491,469 | `fbeced5dcc487b673f618296c1d48efdd52a260e384f97a9757dc430dccc338c` | Raw data | Original comma-delimited Appendix A cue-target records for cues beginning D-F. |
| `Cue_Target_Pairs.G-K` | `data/raw/usf_free_association/Cue_Target_Pairs.G-K` | http://w3.usf.edu/FreeAssociation/AppendixA/Cue_Target_Pairs.G-K | 2026-08-16 | 1,200,876 | `7a956a7db5a61ad55dcb28c3f576f1174a3c9d253617f09a2c24021e73a5d9c3` | Raw data | Original comma-delimited Appendix A cue-target records for cues beginning G-K. |
| `Cue_Target_Pairs.L-O` | `data/raw/usf_free_association/Cue_Target_Pairs.L-O` | http://w3.usf.edu/FreeAssociation/AppendixA/Cue_Target_Pairs.L-O | 2026-08-16 | 1,323,493 | `3aabf55bc66b9bf510d04655effd261fa2420a6431677853169044b99f3135b1` | Raw data | Original comma-delimited Appendix A cue-target records for cues beginning L-O. |
| `Cue_Target_Pairs.P-R` | `data/raw/usf_free_association/Cue_Target_Pairs.P-R` | http://w3.usf.edu/FreeAssociation/AppendixA/Cue_Target_Pairs.P-R | 2026-08-16 | 1,421,166 | `2253c07c1c23e8e6d6c3f48a24007c7e63833e907f2292816879b4af08849dcd` | Raw data | Original comma-delimited Appendix A cue-target records for cues beginning P-R. |
| `Cue_Target_Pairs.S` | `data/raw/usf_free_association/Cue_Target_Pairs.S` | http://w3.usf.edu/FreeAssociation/AppendixA/Cue_Target_Pairs.S | 2026-08-16 | 1,313,193 | `6602d847dc99693ef598279c8da73649f11db491da2ec9db3c206d376bda232e` | Raw data | Original comma-delimited Appendix A cue-target records for cues beginning S. |
| `Cue_Target_Pairs.T-Z` | `data/raw/usf_free_association/Cue_Target_Pairs.T-Z` | http://w3.usf.edu/FreeAssociation/AppendixA/Cue_Target_Pairs.T-Z | 2026-08-16 | 1,248,559 | `39d492c5cb63cb2347987c58a9a328619870f649d97796a34b25bf214a191264` | Raw data | Original comma-delimited Appendix A cue-target records for cues beginning T-Z. |

## Chang et al. (2025)

- **Source title:** How gist and association affect false memory: False
  recognition and gist rating norms
- **Authors:** Minyu Chang, C. J. Brainerd, Daniel M. Bialer, and Xinya Liu
- **Publication/year:** *Behavior Research Methods* (2025), DOI
  https://doi.org/10.3758/s13428-025-02681-8
- **Canonical project/data URL:** https://osf.io/qs3fx/
- **Acquisition note:** The complete OSF storage tree was listed before file
  selection. All four files in `List-Level Data and Analyses` and both files in
  `Trial-Level-Data` were downloaded, preserving the complete six-file public
  project needed to reproduce the published list-level and trial-level data.

| Original filename | Local repository path | Exact download URL | Download date | Bytes | SHA-256 | Type | Brief description |
| --- | --- | --- | --- | ---: | --- | --- | --- |
| `55 DRM list-Supplementary Material-08-16-24.xlsx` | `data/raw/chang_2025/55 DRM list-Supplementary Material-08-16-24.xlsx` | https://osf.io/download/eq8cp/ | 2026-08-16 | 29,792 | `d731000c39ca53b6733f02965576e41b489321c59297c8bf664c38c8a6fd6361` | Raw data | Supplementary list-level data and norms for the 55 DRM lists. |
| `55DRM_Data_Analysis.R` | `data/raw/chang_2025/55DRM_Data_Analysis.R` | https://osf.io/download/v9ag7/ | 2026-08-16 | 15,822 | `24a1f6a4137e6cac27978f9afbe3c43bd5a0ee37296aef93d9607976a41b9151` | Metadata/materials | Authors' R analysis code accompanying the 55-list data. |
| `Calculation of DSM_SSim for 55 DRM lists.ipynb` | `data/raw/chang_2025/Calculation of DSM_SSim for 55 DRM lists.ipynb` | https://osf.io/download/rvcbt/ | 2026-08-16 | 2,910 | `fa16b123e5ae36f45acc8ae742c180d2e047002b3755e94372f87c1a22a04e1b` | Metadata/materials | Authors' notebook for the published distributional semantic-similarity calculation. |
| `RoedigerEtAl_2001.xlsx` | `data/raw/chang_2025/RoedigerEtAl_2001.xlsx` | https://osf.io/download/bgvus/ | 2026-08-16 | 26,745 | `ef38b9f3de611f585cb1b898a649d770c3109cb4535c1a74bf872eb7267f4ad1` | Raw data | List-level Roediger et al. (2001) data included with the Chang project. |
| `Study1_Recognition_Trial_Level_Data.xlsx` | `data/raw/chang_2025/Study1_Recognition_Trial_Level_Data.xlsx` | https://osf.io/download/frqp4/ | 2026-08-16 | 158,613 | `cac7a096c2fc555011ab08bffb5a7616724869b435ee4c7765cf8a69bd31cf44` | Raw data | Study 1 trial-level recognition data. |
| `Study2_Gist_Norm_Trial_Level_Data.xlsx` | `data/raw/chang_2025/Study2_Gist_Norm_Trial_Level_Data.xlsx` | https://osf.io/download/a3bhk/ | 2026-08-16 | 37,610 | `cb9421e627c2a2d7b2c1693eef45683f7922e1c47f590e0fb5740ceccd559ff5` | Raw data | Study 2 trial-level gist-rating norm data. |

For `data/criterion/chang_2025.csv`, the authoritative input is specifically
the `data` sheet of `55 DRM list-Supplementary Material-08-16-24.xlsx`. The
criterion CSV copies `set`, `list`, `CD_Raw`, `CD_BiasCorrected`, and `MGS`;
the field mapping and five source studied-word discrepancies are documented in
`data/criterion/README.md`. The trial-level workbooks were not used to replace
or recompute the published list-level values.

## Stadler et al. (1999)

- **Source title:** Norms for word lists that create false memories
- **Authors:** Michael A. Stadler, Henry L. Roediger III, and Kathleen B.
  McDermott
- **Publication/year:** *Memory & Cognition* (1999), 27(3), 494-500
- **DOI:** https://doi.org/10.3758/BF03211543
- **Preferred public copy attempted:**
  https://psychnet.wustl.edu/memory/wp-content/uploads/2018/04/Stadler-et-al-1999_MemCog.pdf
- **Acquisition note:** On 2026-08-28, the preferred author-lab host timed out
  over both HTTPS and HTTP. The paper was therefore downloaded from the
  authoritative Springer DOI PDF endpoint. The seven-page PDF was rendered and
  Tables 1A, 1B, 2A, and 2B were visually checked for completeness and
  legibility before transcription. No graph or secondary source was used.

| Original filename | Local repository path | Exact download URL | Download date | Bytes | SHA-256 | Type | Brief description |
| --- | --- | --- | --- | ---: | --- | --- | --- |
| `Stadler-et-al-1999_MemCog.pdf` | `data/raw/stadler_1999/Stadler-et-al-1999_MemCog.pdf` | https://link.springer.com/content/pdf/10.3758/BF03211543.pdf | 2026-08-28 | 879,698 | `0600f47c659690bd9f095e26044bcd065b7564bae597df08ea57d539ac0fc287` | Authoritative source paper | Complete seven-page publisher PDF; Tables 1A/1B contain recall norms and Tables 2A/2B contain recognition norms for all 36 lists. |

`data/criterion/stadler_1999.csv` transcribes every list-level numerical entry
from those four tables. Printed whole-number percentages were divided by 100
as an explicit schema-format conversion. All 36 false-recall,
false-recognition, and veridical-recall values also match the overlapping
published values already transcribed from Roediger et al. (2001).

## Ham & Jenkins (2023)

- **Source title:** A Computational Model of Lexical False Memory Based on
  Semantic Distance from Word Embeddings
- **Authors:** Huang Ham and Adrianna C. Jenkins
- **Publication/year:** *Proceedings of the 45th Annual Meeting of the
  Cognitive Science Society* (2023)
- **Canonical project/code URL:** https://osf.io/5jubw/
- **Acquisition note:** The complete OSF storage tree was listed before file
  selection. `CogSci2023.ipynb` is the only source-code file at the project
  root and was preserved as reference code. The `modeling_outputs/` folder
  contains generated posterior/model-output CSV and NetCDF files, and `plots/`
  contains generated PNG figures; those non-code outputs were not downloaded.
  No code or model logic was copied into this project's implementation.

| Original filename | Local repository path | Exact download URL | Download date | Bytes | SHA-256 | Type | Brief description |
| --- | --- | --- | --- | ---: | --- | --- | --- |
| `CogSci2023.ipynb` | `references/ham_jenkins_2023/CogSci2023.ipynb` | https://osf.io/download/bt4hc/ | 2026-08-16 | 1,004,128 | `3b3d7619a8a348b2d48e40c7399deffd38150c23dec9cbc550ee13885c28ed73` | Reference code | Original Ham and Jenkins computational-model notebook, retained unchanged for reference only. |
