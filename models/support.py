"""Outcome-independent common support for the SPEC's five frozen spaces."""

import numpy as np
import pandas as pd

from similarity import LSASpace, GloVeSpace, BareTransformerSpace, PhonologicalSpace
from similarity.common import ROOT, DEFAULT_APPENDIX_A, DEFAULT_APPENDIX_B
from similarity.published_bas import PublishedBASSpace
from tools.correlate_similarity_spaces import ORDER, load_pairs, score_pairs

# Runtime scientific inputs are explicit; no raw resources or results are loaded.
SUPPORT_INPUT_PATHS = (
    DEFAULT_APPENDIX_A,
    DEFAULT_APPENDIX_B,
    ROOT / "data/lsa/required_vectors.npz",
    ROOT / "data/embeddings/required_vectors.npz",
    ROOT / "data/embeddings/metadata.json",
    ROOT / "data/transformer/required_vectors.npz",
    ROOT / "data/transformer/metadata.json",
    ROOT / "data/phonemes.csv",
)


def load_support_spaces():
    return dict(zip(ORDER, (
        PublishedBASSpace(SUPPORT_INPUT_PATHS[0]),
        LSASpace(SUPPORT_INPUT_PATHS[2]),
        GloVeSpace(SUPPORT_INPUT_PATHS[3], metadata_path=SUPPORT_INPUT_PATHS[4]),
        BareTransformerSpace(SUPPORT_INPUT_PATHS[5], metadata_path=SUPPORT_INPUT_PATHS[6]),
        PhonologicalSpace(SUPPORT_INPUT_PATHS[7]),
    )))


def complete_list_support(table):
    """Require positions 1–15 and all finite pair scores in every space."""
    if table.duplicated(["list", "position"]).any():
        raise ValueError("Duplicate list-position pair")
    for _, group in table.groupby("list", sort=True):
        if len(group) != 15 or set(group["position"]) != set(range(1, 16)):
            raise ValueError("Each list must have positions 1 through 15")
    scores = table.loc[:, list(ORDER)]
    if np.isinf(scores.to_numpy(dtype=float)).any():
        raise ValueError("Infinite similarity is invalid, not missing")
    return table.groupby("list", sort=True)[list(ORDER)].agg(
        lambda values: len(values) == 15 and values.notna().all()
    )


def compute_primary_support():
    """Return canonical sorted list membership and reasons, without outcomes."""
    pairs = load_pairs(SUPPORT_INPUT_PATHS[0], SUPPORT_INPUT_PATHS[1])
    table = score_pairs(pairs, load_support_spaces())
    complete = complete_list_support(table)
    common = complete.all(axis=1)
    return pd.DataFrame({
        "list": complete.index,
        "included": common.to_numpy(),
        "exclusion_reason": [
            "" if common.loc[key] else "incomplete required space(s): " + ",".join(
                name for name in ORDER if not complete.loc[key, name]
            )
            for key in complete.index
        ],
    })


def primary_list_set():
    """The canonical included list set for subsequent model comparisons."""
    support = compute_primary_support()
    return frozenset(support.loc[support["included"], "list"])
