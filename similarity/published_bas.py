"""Published Roediger Appendix A BAS; directional studied word -> lure."""
import pandas as pd
from similarity.common import SimilaritySpace, DEFAULT_APPENDIX_A, normalize_word, UnscorablePairError


class PublishedBASSpace(SimilaritySpace):
    name = "Published Roediger Appendix A BAS"

    def __init__(self, path=DEFAULT_APPENDIX_A):
        rows = pd.read_csv(path, usecols=["list", "position", "word", "bas"])
        self.scores = {}
        for row in rows.itertuples(index=False):
            key = (normalize_word(row.word), normalize_word(row.list))
            value = float(row.bas)
            if not 0 <= value <= 1 or (key in self.scores and self.scores[key] != value):
                raise ValueError("Invalid or conflicting published BAS")
            self.scores[key] = value

    def can_score_word(self, word, role):
        index = 1 if role == "critical_lure" else 0
        return any(key[index] == normalize_word(word) for key in self.scores)

    def can_score(self, word_a, word_b):
        return (normalize_word(word_a), normalize_word(word_b)) in self.scores

    def similarity(self, word_a, word_b):
        try:
            return self.scores[(normalize_word(word_a), normalize_word(word_b))]
        except KeyError as error:
            raise UnscorablePairError(f"Published BAS unavailable: {word_a} -> {word_b}") from error
