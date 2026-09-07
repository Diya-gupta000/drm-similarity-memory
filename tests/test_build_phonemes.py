"""Tests for deterministic CMUdict phoneme preparation."""

import csv
import hashlib
import tempfile
import unittest
from pathlib import Path

from tools.build_phonemes import (
    build_report,
    build_rows,
    preserve_human_fields,
    select_spotcheck,
    strip_stress,
    write_csv,
)


ROOT = Path(__file__).parents[1]
APPENDIX_A = ROOT / "data/v1.0/appendix_a.csv"
APPENDIX_B = ROOT / "data/v1.0/appendix_b.csv"
FROZEN_HASHES = {
    APPENDIX_A: "baeed8b26f64f0cfbd52610f783aae703b3fa65364c089bfa2cf28d09f58cea1",
    APPENDIX_B: "24573e8c448404ee85304a2a83ae861b2ee1b4bb51dc23c6dd6b67a712463f36",
}


class BuildPhonemesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.rows = build_rows(APPENDIX_A, APPENDIX_B)

    def test_one_row_per_unique_frozen_word(self) -> None:
        words = [row["word"] for row in self.rows]
        self.assertEqual(len(words), 779)
        self.assertEqual(len(words), len(set(words)))
        source_words = set()
        for path, column in ((APPENDIX_A, "word"), (APPENDIX_B, "critical_item")):
            with path.open(newline="", encoding="utf-8") as stream:
                source_words.update(row[column] for row in csv.DictReader(stream))
        self.assertEqual(set(words), source_words)

    def test_scoreable_rows_and_missing_rows_are_explicit(self) -> None:
        for row in self.rows:
            if row["status"] == "missing":
                self.assertEqual(row["pronunciation"], "")
                self.assertEqual(row["num_dictionary_pronunciations"], "0")
            else:
                self.assertTrue(row["pronunciation"])
                self.assertGreater(int(row["num_dictionary_pronunciations"]), 0)

    def test_stress_stripping_preserves_phoneme_identity(self) -> None:
        self.assertEqual(strip_stress("S L IY1 P"), "S L IY P")
        self.assertEqual(strip_stress("W AH0 N D ER0"), "W AH N D ER")

    def test_alternate_pronunciations_are_retained(self) -> None:
        multiple = [row for row in self.rows if int(row["num_dictionary_pronunciations"]) > 1]
        self.assertTrue(multiple)
        for row in multiple:
            variants = row["pronunciation_variants"].split(" | ")
            self.assertEqual(len(variants), int(row["num_dictionary_pronunciations"]))
            self.assertEqual(row["pronunciation"], variants[0])

    def test_outputs_and_spotcheck_are_deterministic(self) -> None:
        self.assertEqual(self.rows, build_rows(APPENDIX_A, APPENDIX_B))
        first = select_spotcheck(self.rows)
        second = select_spotcheck(self.rows)
        self.assertEqual(first, second)
        self.assertEqual(len(first), 30)
        self.assertEqual(len({row["word"] for row in first}), 30)
        for row in first:
            for field in ("human_reference", "human_verified_pronunciation", "match", "notes"):
                self.assertEqual(row[field], "")
        with tempfile.TemporaryDirectory() as temporary:
            one = Path(temporary) / "one.csv"
            two = Path(temporary) / "two.csv"
            write_csv(one, self.rows)
            write_csv(two, build_rows(APPENDIX_A, APPENDIX_B))
            self.assertEqual(one.read_bytes(), two.read_bytes())

    def test_report_marks_human_verification_pending(self) -> None:
        report = build_report(self.rows)
        self.assertIn("Automated preparation complete. Human verification pending.", report)

    def test_existing_reference_fields_are_preserved(self) -> None:
        generated = select_spotcheck(self.rows)
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "spotcheck.csv"
            existing = [dict(row) for row in generated]
            for row in existing:
                row.update(
                    human_reference="reference",
                    human_verified_pronunciation="transcription",
                    match="yes",
                    notes="preserve exactly",
                )
            write_csv(path, existing)
            preserved = preserve_human_fields(generated, path)
        for row in preserved:
            self.assertEqual(
                [row[field] for field in ("human_reference", "human_verified_pronunciation", "match", "notes")],
                ["reference", "transcription", "yes", "preserve exactly"],
            )

    def test_recorded_ai_assisted_check_is_complete(self) -> None:
        path = ROOT / "data/qc/phoneme_spotcheck.csv"
        with path.open(newline="", encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 30)
        self.assertEqual({row["match"] for row in rows}, {"yes", "no"})
        for row in rows:
            self.assertTrue(row["human_reference"])
            self.assertTrue(row["human_verified_pronunciation"])
            self.assertTrue(row["match"])
            if row["match"] == "no":
                self.assertTrue(row["notes"])

    def test_frozen_inputs_unchanged(self) -> None:
        for path, expected in FROZEN_HASHES.items():
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected)


if __name__ == "__main__":
    unittest.main()
