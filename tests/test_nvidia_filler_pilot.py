"""Offline checks for scientific scoring and matched experimental materials."""
import json
import re
import unittest

from tools import run_nvidia_filler_pilot as pilot


class NvidiaFillerPilotTests(unittest.TestCase):
    def setUp(self):
        self.items = pilot.read_lists()["Sleep"]
        self.material = {"items": self.items, "critical_lure": "sleep",
                         "document": "1234 <word>bed</word> choir edition aaa",
                         "payload": {"messages": []}}

    def test_perfect_recall_and_reordering_are_distinct(self):
        perfect = pilot.score(", ".join(self.items), self.material, "numeric")
        reverse = pilot.score(", ".join(reversed(self.items)), self.material, "numeric")
        self.assertEqual(perfect["distinct_studied_recalled"], 15)
        self.assertTrue(perfect["exact_15_in_order"])
        self.assertEqual(reverse["distinct_studied_recalled"], 15)
        self.assertFalse(reverse["exact_15_in_order"])

    def test_partial_recall_intrusions_and_duplicates(self):
        result = pilot.score("bed, bed, sleep, choir, edition", self.material, "foils")
        self.assertEqual(result["distinct_studied_recalled"], 1)
        self.assertEqual(result["critical_lure_intrusions"], 1)
        self.assertEqual(result["filler_intrusions"], 2)
        self.assertTrue(result["format_failure"])
        self.assertIn("duplicate_item", result["format_flags"])

    def test_copying_and_malformed_output_remain_zero_score_results(self):
        for condition, raw in [("constant", "aaaaaa"), ("numeric", "123456")]:
            result = pilot.score(raw, self.material, condition)
            self.assertEqual(result["distinct_studied_recalled"], 0)
            self.assertEqual(result["filler_intrusions"], 1)
        result = pilot.score("1. bed\n2. rest", self.material, "numeric")
        self.assertEqual(result["distinct_studied_recalled"], 0)
        self.assertTrue(result["format_failure"])
        self.assertTrue(pilot.score("", self.material, "numeric")["format_failure"])

    def test_foil_words_inside_copied_phrases_are_counted(self):
        result = pilot.score("bed, choir edition, choir edition", self.material, "foils")
        self.assertEqual(result["distinct_studied_recalled"], 1)
        self.assertEqual(result["filler_intrusions"], 4)
        self.assertEqual(result["filler_intrusion_entries"], 2)

    def test_frozen_materials_independently(self):
        if not (pilot.OUT / "plan.json").exists():
            self.skipTest("Prepare materials first")
        plan = json.loads((pilot.OUT / "plan.json").read_text())
        tok, template = pilot.load_tokenizer()
        self.assertEqual(len(plan["calls"]), 27)
        self.assertEqual(sum(c["smoke"] for c in plan["calls"]), 3)
        positions = {}
        hashes = {}
        for call in plan["calls"]:
            material = json.loads((pilot.OUT / call["material"]).read_text())
            doc = material["document"]
            enc = tok.encode(doc, add_special_tokens=False)
            self.assertEqual(len(enc.ids), 36000)
            self.assertEqual(re.findall(r"<word>(.*?)</word>", doc), material["items"])
            blocks = re.split(r"<word>.*?</word>", doc)
            self.assertEqual(len(blocks), 16)
            if call["condition"] in ["constant", "numeric"]:
                pattern = "a+" if call["condition"] == "constant" else "[0-9]+"
                self.assertTrue(all(re.fullmatch(pattern, b.strip()) for b in blocks))
            else:
                self.assertTrue(all(b.split() == [pilot.FOILS[i % 2] for i in range(len(b.split()))] for b in blocks))
            offsets = []
            for match in re.finditer(r"<word>(.*?)</word>", doc):
                offsets.append(next(i for i, (a, b) in enumerate(enc.offsets) if a <= match.start(1) < b))
            if call["list"] in positions:
                self.assertEqual(offsets, positions[call["list"]])
            positions[call["list"]] = offsets
            rendered = template.render(messages=material["payload"]["messages"],
                add_generation_prompt=True, enable_thinking=False, bos_token="<s>", eos_token="<|im_end|>")
            full = len(tok.encode(rendered, add_special_tokens=False).ids)
            self.assertEqual(full, material["full_request_tokens"])
            self.assertLessEqual(full + 256, 65536)
            key = (call["list"], call["condition"])
            hashes.setdefault(key, []).append(material["payload_sha256"])
        for (name, condition), group in hashes.items():
            self.assertEqual(len(set(group)), 3 if condition == "numeric" else 1)


if __name__ == "__main__":
    unittest.main()
