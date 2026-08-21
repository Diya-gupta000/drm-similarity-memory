"""Tests for the Appendix A BAS cross-check against raw USF norms."""

import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from tools.bas_crosscheck import (
    BasCrosscheckError,
    UsfPair,
    compare_bas,
    investigate_missing_pairs,
    load_usf_pairs,
    normalize_term,
    render_report,
)


class BasCrosscheckTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp_directory.name)

    def tearDown(self) -> None:
        self.temp_directory.cleanup()

    def make_pair(
        self, cue: str, target: str, raw: str, line: int = 4
    ) -> UsfPair:
        return UsfPair(
            cue=cue,
            target=target,
            fsg_raw=raw,
            fsg=Decimal(raw),
            source_file=Path("Cue_Target_Pairs.S"),
            source_line=line,
        )

    def test_normalize_term_ignores_case_and_outer_repeated_spaces(self) -> None:
        self.assertEqual(normalize_term("  United   States "), "united states")

    def test_load_usf_pairs_reads_html_wrapped_csv_and_fsg(self) -> None:
        raw = self.directory / "Cue_Target_Pairs.S"
        raw.write_text(
            "<HTML>\n<BODY>\n<PRE>\n"
            "CUE, TARGET, NORMED?, #G, #P, FSG, BSG, MSG, OSG\n"
            "TIRED, SLEEP, YES, 100, 49, .479, .123, .0100, .0200\n"
            "</PRE>\n</BODY>\n</HTML>\n",
            encoding="latin-1",
        )

        pairs = load_usf_pairs(self.directory)

        pair = pairs[("tired", "sleep")]
        self.assertEqual(pair.fsg, Decimal(".479"))
        self.assertEqual(pair.fsg_raw, ".479")
        self.assertEqual(pair.group_size_raw, "100")
        self.assertEqual(pair.produced_raw, "49")
        self.assertEqual(pair.bsg_raw, ".123")
        self.assertEqual(pair.msg_raw, ".0100")
        self.assertEqual(pair.osg_raw, ".0200")

    def test_correct_direction_uses_study_word_as_cue_and_lure_as_target(self) -> None:
        rows = [
            {"list": "Sleep", "position": "1", "word": "tired", "bas": ".479"}
        ]
        pairs = {
            ("tired", "sleep"): self.make_pair("TIRED", "SLEEP", ".479"),
            ("sleep", "tired"): self.make_pair("SLEEP", "TIRED", ".999"),
        }

        comparisons = compare_bas(rows, pairs, ["Sleep"])

        self.assertEqual(comparisons[0].status, "exact_match")
        self.assertEqual(comparisons[0].usf_pair.fsg, Decimal(".479"))

    def test_comparison_separates_exact_rounding_discrepant_and_missing(self) -> None:
        rows = [
            {"list": "Test", "position": "1", "word": "one", "bas": ".123"},
            {"list": "Test", "position": "2", "word": "two", "bas": ".124"},
            {"list": "Test", "position": "3", "word": "three", "bas": ".500"},
            {"list": "Test", "position": "4", "word": "four", "bas": ".000"},
        ]
        pairs = {
            ("one", "test"): self.make_pair("ONE", "TEST", ".123"),
            ("two", "test"): self.make_pair("TWO", "TEST", ".1236"),
            ("three", "test"): self.make_pair("THREE", "TEST", ".450"),
        }

        comparisons = compare_bas(rows, pairs, ["Test"])

        self.assertEqual(
            [row.status for row in comparisons],
            ["exact_match", "rounding_match", "discrepancy", "missing_pair"],
        )
        self.assertEqual(comparisons[2].difference, Decimal("-.050"))
        self.assertIsNone(comparisons[3].difference)

    def test_duplicate_raw_pair_is_rejected(self) -> None:
        for suffix in ("A-B", "S"):
            raw = self.directory / f"Cue_Target_Pairs.{suffix}"
            raw.write_text(
                "CUE, TARGET, NORMED?, #G, #P, FSG, BSG\n"
                "WORD, LURE, YES, 100, 50, .500, .100\n",
                encoding="latin-1",
            )

        with self.assertRaisesRegex(BasCrosscheckError, "duplicate normalized"):
            load_usf_pairs(self.directory)

    def test_report_documents_direction_and_all_outcome_sections(self) -> None:
        rows = [
            {"list": "Test", "position": "1", "word": "one", "bas": ".123"},
            {"list": "Test", "position": "2", "word": "two", "bas": ".124"},
            {"list": "Test", "position": "3", "word": "three", "bas": ".500"},
            {"list": "Test", "position": "4", "word": "four", "bas": ".000"},
        ]
        pairs = {
            ("one", "test"): self.make_pair("ONE", "TEST", ".123"),
            ("two", "test"): self.make_pair("TWO", "TEST", ".1236"),
            ("three", "test"): self.make_pair("THREE", "TEST", ".450"),
        }
        comparisons = compare_bas(rows, pairs, ["Test"])

        report = render_report(
            comparisons,
            ["Test"],
            Path("data/raw/usf_free_association"),
            Path("data/verified/appendix_a.csv"),
            pairs,
        )

        self.assertIn("study word = USF `CUE`", report)
        self.assertIn("critical lure/list name = USF `TARGET`", report)
        self.assertIn("The USF `BSG` column is not used", report)
        self.assertIn("## Discrepancies", report)
        self.assertIn("## Rounding-only differences", report)
        self.assertIn("## Missing raw cue-target pairs", report)
        self.assertIn("does not establish a zero association", report)
        self.assertIn("| Test | 3 | three | Test | .500 | .450 | -0.050 |", report)

    def test_missing_investigation_does_not_substitute_variant_or_reverse(self) -> None:
        rows = [
            {"list": "Anger", "position": "1", "word": "mad", "bas": ".393"},
            {"list": "Doctor", "position": "1", "word": "ill", "bas": ".000"},
        ]
        pairs = {
            ("mad", "angry"): self.make_pair("MAD", "ANGRY", ".393"),
            ("anger", "mad"): self.make_pair("ANGER", "MAD", ".412"),
            ("doctor", "ill"): self.make_pair("DOCTOR", "ILL", ".010"),
        }

        comparisons = compare_bas(rows, pairs, ["Anger", "Doctor"])
        investigations = investigate_missing_pairs(comparisons, pairs)

        self.assertEqual([row.status for row in comparisons], ["missing_pair", "missing_pair"])
        self.assertEqual([item.classification for item in investigations], ["D", "E"])
        self.assertEqual(investigations[0].variant_pairs[0].target, "ANGRY")
        self.assertEqual(investigations[1].reverse_pair.fsg, Decimal(".010"))


if __name__ == "__main__":
    unittest.main()
