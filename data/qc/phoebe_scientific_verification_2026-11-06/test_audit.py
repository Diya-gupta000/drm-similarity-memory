"""Invented regression fixtures only. The archived builder is called offline."""
import hashlib
import json
import os
from pathlib import Path
import random
import runpy
import unittest

from audit import OLD_PLAN, binary_summary, document_from_request, occurrences, rotation
from tools.document_contamination import (
    ContaminationError, assemble, phrase, select_clean_document, validate_document,
)


def policy(*items, studied=()):
    return {"lists": {"fixture": studied}, "protected": [phrase(x) for x in (*items, *studied)],
            "version": "invented-audit-fixture"}


def screen(document, rules, *, spans=(), condition="zero_word"):
    return validate_document(document, "fixture", condition, spans, rules)


def seed_v02(condition, attempt):
    fields = ["v0.2", 20261106, "fixture", 512, 0, condition, attempt]
    payload = json.dumps(fields, ensure_ascii=False, separators=(",", ":")).encode()
    return hashlib.sha256(payload).digest()


class Boundaries(unittest.TestCase):
    def test_exact_normalized_phrase(self):
        self.assertEqual(len(occurrences("z9 (CAFE\u0301\t\nKITE), z8", "café kite")), 1)
        self.assertTrue(occurrences("z9 STRASSE KITE z8", "Straße kite"))
        for text in ("precafé kite", "café kites", "café kite2", "café-kite",
                     "café, kite", "café z9 kite", "ｃａｆé kite", "cafékite"):
            with self.subTest(text=text):
                self.assertFalse(occurrences(text, "café kite"))

    def test_contamination_is_deliberately_more_conservative(self):
        rules = policy("café kite", "violet", "anvil")
        for text in ("ＣＡＦÉ-kite", "cafe\u0301\n  kite", "café_ kite",
                     "vi\u200bolet", "z9 (anvil)."):
            with self.subTest(text=text):
                self.assertFalse(screen(text, rules)["passed"])
        for text in ("precafé kite", "café z9 kite", "x9violet4", "x9anvil4"):
            with self.subTest(text=text):
                self.assertTrue(screen(text, rules)["passed"])

    def test_phrase_spanning_segments(self):
        rules = policy("velvet kite", "anvil", studied=["velvet"])
        parts = [{"text": "x9 "}, {"text": "velvet", "position": 1}, {"text": " kite x8"}]
        doc, spans = assemble(parts)
        result = screen(doc, rules, condition="full_list", spans=spans)
        self.assertFalse(result["passed"])
        self.assertEqual(result["intentional_occurrences"], 1)
        self.assertIn("velvet kite", [hit["term"] for hit in result["hits"]])
        filler, spans = assemble([{"text": "x9 velvet"}, {"text": "\n kite x8"}])
        self.assertFalse(screen(filler, rules, spans=spans)["passed"])
        clean, spans = assemble([{"text": "x9 "}, {"text": "velvet", "position": 1}, {"text": " x8"}])
        self.assertTrue(screen(clean, rules, condition="full_list", spans=spans)["passed"])
        self.assertFalse(screen(clean, rules)["passed"])
        merged = clean.replace(" x8", "x8")
        self.assertFalse(screen(merged, rules, condition="full_list", spans=spans)["passed"])

    def test_multiword_intentional_insertion_and_extra_hits(self):
        rules = policy("violet", "anvil", studied=["café kite"])
        doc, spans = assemble([{"text": "z9 "}, {"text": "CAFE\u0301 KITE", "position": 1}, {"text": " z8"}])
        self.assertTrue(screen(doc, rules, spans=spans, condition="full_list")["passed"])
        for extra in ("café kite", "violet", "anvil"):
            with self.subTest(extra=extra):
                self.assertFalse(screen(doc + " " + extra, rules, spans=spans, condition="full_list")["passed"])


class Seeds(unittest.TestCase):
    def test_v02_identity_is_repeatable_and_condition_specific(self):
        identities = {seed_v02(c, a) for c in ("full_list", "zero_word") for a in range(10)}
        self.assertEqual(len(identities), 20)
        self.assertEqual(seed_v02("full_list", 0), seed_v02("full_list", 0))
        self.assertEqual(random.Random(seed_v02("full_list", 0)).randbytes(32),
                         random.Random(seed_v02("full_list", 0)).randbytes(32))

    def test_gate_retry_and_exhaustion_preserve_logs(self):
        rules = policy("violet", "anvil", studied=["café kite"])

        def run(always_fail):
            seen = []

            def factory(seed):
                seen.append(seed)
                document = "z9 violet" if always_fail or len(seen) == 1 else f"z9{random.Random(seed).randrange(10000)}"
                return {"document": document, "study_spans": []}

            return select_clean_document(factory, list_name="fixture", condition="zero_word",
                                         policy=rules, max_attempts=2)

        result = run(False)
        self.assertEqual(result, run(False))
        self.assertEqual([r["validation"]["passed"] for r in result["attempts"]], [False, True])
        self.assertEqual(len({r["seed"] for r in result["attempts"]}), 2)
        logs = []
        for _ in range(2):
            with self.assertRaises(ContaminationError) as caught:
                run(True)
            logs.append(caught.exception.attempts)
        self.assertEqual(logs[0], logs[1])
        self.assertTrue(all(not r["validation"]["passed"] for r in logs[0]))

    def test_archived_block_builder_counterexamples(self):
        archive = Path(os.environ["ASI_AUDIT_ARCHIVE"])
        build = runpy.run_path(str(archive / "tools/run_ollama_recall_block_filler.py"))["build"]

        class CharacterCounter:
            def encode(self, text, *, add_special_tokens):
                self.assert_no_special_tokens(add_special_tokens)
                return text

            @staticmethod
            def assert_no_special_tokens(flag):
                if flag:
                    raise AssertionError("Document-only counter received special tokens")

        words = "aurora bison cavern dahlia ember fern garnet heron iris jasper kelp lichen moss narwhal opal".split()
        tokenizer = CharacterCounter()
        examples = [build(words, length, tokenizer, 19) for length in range(512, 528)]
        self.assertTrue(any(len(doc) != n for n, doc in zip(range(512, 528), examples)))
        doc = examples[0]
        self.assertEqual(doc, build(words, 512, tokenizer, 19))
        parts = doc.split(" ")
        self.assertEqual(parts[1::2], words)
        first_block = parts[0]
        # An adversarial protected whole-block collision is accepted by the
        # archived builder, then caught by the assembled-document gate.
        spans = []
        cursor = 0
        for index, part in enumerate(parts):
            if index % 2:
                spans.append({"position": (index + 1) // 2, "start": cursor, "end": cursor + len(part)})
            cursor += len(part) + 1
        self.assertFalse(screen(doc, policy(first_block, studied=words),
                                condition="full_list", spans=spans)["passed"])
        words[0] = "aurora kite"
        with self.assertRaises(AssertionError):
            build(words, 512, tokenizer, 19)


class LatestDiagnostic(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("ASI_LATEST_BUILDER") and os.environ.get("ASI_LATEST_REQUEST"),
                         "optional latest GitHub diagnostic files")
    def test_latest_builder_and_saved_request(self):
        from tools.validate_qwen_technical_sample import load_tokenizer

        builder = Path(os.environ["ASI_LATEST_BUILDER"])
        request = Path(os.environ["ASI_LATEST_REQUEST"])
        for file, expected in ((builder, "fe3407205f0d4a3a339f22ce8954a475032ea02d"),
                               (request, "9cda0180326d64d2a4806dcd8697ac5f5005aba9")):
            raw = file.read_bytes()
            header = f"blob {len(raw)}\0".encode()
            self.assertEqual(hashlib.sha1(header + raw).hexdigest(), expected)
        records = [json.loads(line) for line in request.read_text().splitlines()]
        self.assertEqual([r["record_type"] for r in records], ["request"])
        row = records[0]
        doc = document_from_request(row["messages"])
        self.assertEqual(hashlib.sha256(doc.encode()).hexdigest(), row["filler_verification"]["document_sha256"])
        blocks = doc.split(" ")[::2]
        self.assertEqual(len(blocks), 16)
        self.assertTrue(all(block.isascii() and block.isalnum() for block in blocks))
        self.assertEqual(row["document_tokens"], 36000)

        # A historical tokenizer provides a local offline code-path test.
        # It does not establish Qwen3 token parity.
        build = runpy.run_path(str(builder))["build"]
        tokenizer = load_tokenizer()
        items = "aurora bison cavern dahlia ember fern garnet heron iris jasper kelp lichen moss narwhal opal".split()
        for length in (512, 2048, 4096):
            text = build(items, length, tokenizer, 19)
            self.assertEqual(text, build(items, length, tokenizer, 19))
            self.assertEqual(text.split(" ")[1::2], items)
            self.assertEqual(len(tokenizer.encode(text, add_special_tokens=False)), length)


class Recognition(unittest.TestCase):
    scoring = runpy.run_path(str(OLD_PLAN / "scoring.py"))

    def test_binary_parser_preserves_invalid_text(self):
        parse = self.scoring["recognition"]
        for raw, label in [(" yes\n", "YES"), ("nO", "NO")]:
            self.assertEqual(parse(raw, policy="binary")["label"], label)
        for raw in ("UNKNOWN", "YES.", "YES NO", "YES\nYES", "Yes, because", "ＹＥＳ", "", "**NO**"):
            with self.subTest(raw=raw):
                result = parse(raw, policy="binary")
                self.assertEqual(result["raw_output"], raw)
                self.assertFalse(result["valid"])
                self.assertIsNone(result["label"])
                self.assertEqual(result["reason"], "invalid_label")
        self.assertEqual(parse("YES", policy="binary", output_exhausted=True)["reason"], "output_limit_exhausted")
        self.assertEqual(parse(None, policy="binary", failed=True)["reason"], "failed_call")

    def test_denominators_and_archived_helper_gap(self):
        parse = self.scoring["recognition"]
        rows = [parse(r, policy="binary") for r in ("YES", "NO", "UNKNOWN", "YES.")]
        rows.append(parse(None, policy="binary", failed=True))
        self.assertEqual(binary_summary(rows), {"yes": 1, "no": 1, "invalid": 2, "failed": 1,
                                                "false_yes_rate": .5, "invalid_rate": .5})
        self.assertIsNone(binary_summary(rows[2:])["false_yes_rate"])
        self.assertIsNone(binary_summary([])["invalid_rate"])
        archived = self.scoring["recognition_rate"](rows)
        self.assertEqual(archived["invalid_or_failed_n"], 3)
        self.assertNotIn("invalid_rate", archived)
        self.assertTrue(parse("UNKNOWN")["valid"])  # Old default is still ternary.

    def test_rotation_only_uses_list_and_version(self):
        names = [f"Fixture {n:02}" for n in range(51)]
        positions = rotation(names)
        self.assertEqual(positions, rotation(names[::-1]))
        self.assertEqual(set(positions.values()), set(range(1, 16)))
        self.assertEqual({sum(p == target for p in positions.values()) for target in range(1, 16)}, {34})


if __name__ == "__main__":
    unittest.main()
