"""Deterministic continuous-filler documents for transformer preparation."""

import random
import string

from tools.alphanumeric_documents import exact_prefix
from tools.document_contamination import assemble


ALPHABET = string.ascii_letters + string.digits


def _random_text(rng, characters):
    return "".join(rng.choice(ALPHABET) for _ in range(characters + 128))


def document_factory(words, condition, target_tokens, tokenizer):
    """Place 15 ordered items between deterministic continuous filler blocks.

    Placement remains a technical candidate pending protocol approval. Only
    the trailing filler is trimmed; studied words are never trimmed.
    """
    if len(words) != 15 or len(set(words)) != 15:
        raise ValueError("Exactly 15 distinct study items required")
    if condition not in ("full_list", "zero_word"):
        raise ValueError("Unknown condition")
    if target_tokens not in (512, 2048, 4096):
        raise ValueError("Unsupported document length")
    word_budget = (
        len(tokenizer.encode("\n".join(words), add_special_tokens=False))
        if condition == "full_list"
        else 0
    )
    gap_tokens = max(1, (target_tokens - word_budget - 64) // 16)

    def factory(seed):
        rng = random.Random(seed)
        parts = []
        for position, word in enumerate(words, 1):
            filler = exact_prefix(
                _random_text(rng, gap_tokens * 12 + 128),
                gap_tokens,
                tokenizer,
            )
            parts.append({"text": filler + "\n"})
            if condition == "full_list":
                parts.extend(
                    [{"text": word, "position": position}, {"text": "\n"}]
                )
        prefix, spans = assemble(parts)
        tail = _random_text(rng, target_tokens * 12 + 256)
        minimum = spans[-1]["end"] + 1 if spans else len(prefix)
        document = exact_prefix(
            prefix + tail,
            target_tokens,
            tokenizer,
            minimum_end=minimum,
        )
        return {"document": document, "study_spans": spans}

    return factory
