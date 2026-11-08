import json
import re
import unittest

from tools import run_nvidia_length_sweep as sweep
from tools import run_nvidia_filler_pilot as pilot


class LengthSweepTests(unittest.TestCase):
    def test_nonmonotonic_drop_is_not_reported_as_persistent(self):
        rows = []
        for length, value in zip(sweep.ALL_LENGTHS, [15, 14, 15, 13, 14]):
            for name in pilot.LISTS:
                for repeat in [1, 2, 3]:
                    rows.append({"context_length":length,"condition":"constant","list":name,"repeat_id":repeat,
                        "raw_response":str(value),"score":{"distinct_studied_recalled":value,
                        "exact_15_in_order":value==15,"critical_lure_intrusions":0,"filler_intrusions":0,"format_failure":False}})
        summaries, details, drops = sweep.analyze(rows)
        first = drops[0]
        self.assertEqual(first["first_adjacent_mean_drop_interval"], [16000,32000])
        self.assertEqual(first["later_below_16k_baseline"], {36000:False,48000:True,60000:True})
        self.assertEqual(first["first_drop_list_deltas"], {name:-1 for name in pilot.LISTS})

    def test_complete_manifest_and_nested_numeric_gap_streams(self):
        plan = json.loads((sweep.OUT / "plan.json").read_text())
        self.assertEqual(len(plan["calls"]),144)
        self.assertEqual(plan["construction_exclusions"],[])
        self.assertEqual(plan["concurrency"]["max_in_flight"],1)
        for length in sweep.LENGTHS:
            self.assertEqual(sum(c["context_length"]==length for c in plan["calls"]),36)
        for name in pilot.LISTS:
            for seed in [1,2,3]:
                docs = []
                for length in sweep.LENGTHS:
                    m=json.loads((sweep.OUT / f"materials/{length}-{name.lower()}-numeric-{seed}.json").read_text())
                    docs.append([g.strip() for g in re.split(r"<word>.*?</word>",m["document"])])
                for short,long in zip(docs,docs[1:]):
                    self.assertTrue(all(b.startswith(a) for a,b in zip(short,long)))

    def test_all_assembled_counts_positions_and_source_hashes(self):
        sweep.verify()


if __name__ == "__main__":
    unittest.main()
