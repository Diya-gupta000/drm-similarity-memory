"""Rebuild the proposed extension and verify manifest integrity and saved evidence."""
import json
from tempfile import TemporaryDirectory
from pathlib import Path

from audit_nvidia import history
from build_extension import HERE, read_csv, write_results

FILES = (
    "51_list_audit.csv", "critical_lure_foil_audit.csv", "proposed_12_lists.csv",
    "extension_manifest.csv", "selection_checks.json", "nvidia_experiment_audit.csv",
)


def validate():
    with TemporaryDirectory(prefix="asi-extension-") as directory:
        out = Path(directory)
        write_results(out)
        history(out)
        for name in FILES:
            assert (out / name).read_bytes() == (HERE / name).read_bytes(), name
        from PIL import Image, ImageChops
        with Image.open(out / "selection_scatterplot.png") as rebuilt:
            with Image.open(HERE / "selection_scatterplot.png") as saved:
                assert saved.size == rebuilt.size
                assert ImageChops.difference(saved.convert("RGB"), rebuilt.convert("RGB")).getbbox() is None

        audit = {r["list"]: r for r in read_csv(out / "51_list_audit.csv")}
        foils = {r["list"]: r for r in read_csv(out / "critical_lure_foil_audit.csv")}
        assert len(audit) == len(foils) == 51 and audit.keys() == foils.keys()
        manifest = read_csv(out / "extension_manifest.csv")
        selected = {r["list_id"] for r in manifest}
        assert len(manifest) == len(selected) == 12
        cells = set()
        for row in manifest:
            name = row["list_id"]
            source = audit[name]
            words = [row[f"studied_{pos:02}"] for pos in range(1, 16)]
            assert words == json.loads(source["studied_words_in_order"])
            assert len({*map(str.casefold, words), row["critical_lure"], row["approved_unrelated_foil"]}) == 17
            assert row["approved_unrelated_foil"] == foils[name]["foil"]
            assert foils[name]["foil_status"] == "VERIFIED"
            assert source["source_status"] == "MATCHES PUBLISHED VALUES"
            assert source["nvidia_status"] != "TESTED"
            assert row["replacement_candidate"] not in selected
            alternate = audit[row["replacement_candidate"]]
            assert alternate["source_status"] == "MATCHES PUBLISHED VALUES" and alternate["nvidia_status"] != "TESTED"
            assert foils[alternate["list"]]["foil_status"] == "VERIFIED"
            cells.add((source["bas_category"], source["recognition_category"]))
        assert len(cells) == 9
    print("Verified 51 audit rows, 12 manifest rows, nine cells, and seven reproduced artifacts.")


if __name__ == "__main__":
    validate()
