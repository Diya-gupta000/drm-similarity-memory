"""Independently callable similarity representations for the DRM project."""

from similarity.association import BASSpace, USFBASSpace
from similarity.common import CoverageReport, SimilaritySpace, UnscorablePairError
from similarity.lsa import LSASpace, TasaLSASpace
from similarity.phonological import PhonemeEditDistanceSpace, PhonologicalSpace
from similarity.static_embeddings import GloVeSpace, GloveSpace, StaticEmbeddingSpace
from similarity.transformer_embeddings import (
    BareTransformerSpace,
    CarrierTransformerSpace,
    TransformerEmbeddingSpace,
    TransformerSpace,
)

__all__ = [
    "BASSpace",
    "BareTransformerSpace",
    "CarrierTransformerSpace",
    "CoverageReport",
    "LSASpace",
    "PhonologicalSpace",
    "PhonemeEditDistanceSpace",
    "GloVeSpace",
    "GloveSpace",
    "SimilaritySpace",
    "TasaLSASpace",
    "TransformerEmbeddingSpace",
    "TransformerSpace",
    "StaticEmbeddingSpace",
    "USFBASSpace",
    "UnscorablePairError",
]
