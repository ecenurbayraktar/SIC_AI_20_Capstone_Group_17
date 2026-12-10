"""Regression tests for dataset integrity and split isolation."""

from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.dataset.pipeline import (
    DATASET_NAME, LEGACY_PATH, QualityError, freeze_splits, ingest, json_text,
    legacy_history, make_profiles, merge_batches, revise_drafts,
)
from scripts.dataset.quality import audit, load_json, load_memories


SAMPLES = {
    "train": ("Seminerde müşteriye sunduğum bütçe tablosunun son satırında eski fiyatı görünce düzelttim.", "CAREER"),
    "validation": ("Resim defterimdeki deniz fenerini suluboyayla renklendirip kuruması için rafa bıraktım.", "HOBBY"),
    "test": ("Bahçede yağmurdan sonra üstü suyla dolan kovayı eğip taşların arasına tek başıma döktüm.", "OTHER"),
}


def memory(identifier, text, labels):
    return {"memory_id": identifier, "profile_id": "profile_" + identifier, "memory_text": text,
            "labels": labels, "approval_status": "approved", "sensitive": False,
            "source_id": "source_" + identifier, "is_synthetic": True}


class DatasetPipelineTests(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)

    def write(self, name, payload):
        path = self.root / name
        path.write_bytes(json_text(payload).encode("utf-8"))
        return path

    def batch(self, name, split, sample=None, family=None):
        registry = make_profiles(1, name, split, [family or f"{name}_outline"], 7)
        profile = registry["profiles"][0]["profile_id"]
        text, label = sample or SAMPLES[split]
        draft = {"draft_id": name, "profile_id": profile, "scenario_id": f"{name}_event",
                 "memory_text": text, "labels": [label]}
        return self.write(f"{name}_draft.json", {"drafts": [draft]}), self.write(f"{name}_profiles.json", registry)

    def ingest_batch(self, name, split, **options):
        notes, profiles = self.batch(name, split, **options)
        target = self.root / name
        ingest(notes, [profiles], target, batch_id=name, seed=42,
               method="test fixture", reviews={}, threshold=0.5)
        return target

    def test_deterministic_profiles_and_category_neutral_ingestion(self):
        args = (3, "seeded", "train", ["family_a", "family_b"], 13)
        self.assertEqual(make_profiles(*args), make_profiles(*args))
        registry = make_profiles(2, "order", "train", ["order_outline"], 4)
        profile_file = self.write("order_profiles.json", registry)
        profiles = registry["profiles"]
        drafts = [
            {"draft_id": name, "profile_id": profiles[index]["profile_id"], "scenario_id": name,
             "memory_text": SAMPLES[name][0], "labels": [SAMPLES[name][1]]}
            for index, name in enumerate(("train", "validation"))
        ]
        hashes = []
        for version, notes in enumerate((drafts, list(reversed(drafts)))):
            input_path = self.write(f"notes{version}.json", {"drafts": notes})
            result = ingest(input_path, [profile_file], self.root / f"ordered{version}",
                            batch_id="order", seed=22, method="test fixture",
                            reviews={}, threshold=0.5)
            hashes.append(result["dataset_hashes"])
        self.assertEqual(*hashes)

    def test_validation_catches_exclusive_labels_invalid_types_and_private_patterns(self):
        row = memory("bad", SAMPLES["train"][0] + " Orada x@example.com yazıyordu.", ["OTHER", "FOOD"])
        row["sensitive"] = 0
        report = audit([row])
        findings = " ".join(reasons for item in report["issues"] for reasons in item["reasons"])
        self.assertIn("sensitive must be bool", findings)
        self.assertIn("OTHER must be the only label", findings)
        self.assertIn("possible email", findings)

    def test_equal_and_close_texts_require_different_handling(self):
        original = memory("a", SAMPLES["train"][0], ["CAREER"])
        renamed = memory("b", original["memory_text"].replace("Seminerde", "  seminerde  "), ["CAREER"])
        exact = audit([original, renamed])
        self.assertTrue(any(item.get("field") == "normalized_text" for item in exact["issues"]))
        similar = memory("c", original["memory_text"].replace("eski fiyatı", "yanlış tarihi"), ["CAREER"])
        unreviewed = audit([original], references=[similar])
        self.assertEqual(unreviewed["unresolved_candidates"], 1)
        reviews = {("a", "c"): {"reason": "Different document errors.",
                                  "text_sha256": unreviewed["near_duplicate_candidates"][0]["text_sha256"]}}
        with_review = audit([original], references=[similar], reviewed_pairs=reviews)
        self.assertEqual(with_review["unresolved_candidates"], 0)
        self.assertEqual(with_review["near_duplicate_candidates"][0]["review"]["decision"], "distinct_events")
        changed = dict(similar, memory_text=similar["memory_text"].replace("son satırında", "ilk satırında"))
        self.assertEqual(audit([original], references=[changed], reviewed_pairs=reviews)["unresolved_candidates"], 1)

    def test_frozen_historical_holdout_and_fresh_test(self):
        baseline_hash = sha256(LEGACY_PATH.read_bytes()).hexdigest()
        legacy, historic_profiles, _ = legacy_history()
        batches = [self.ingest_batch(name, name) for name in SAMPLES]
        release, frozen = self.root / "release", self.root / "frozen"
        manifest = merge_batches(batches, release, include_legacy=True, reviews={}, threshold=0.5)
        splits = freeze_splits(release, frozen, reviews={}, threshold=0.5)
        original_test = {record["memory_id"] for record in legacy if historic_profiles[record["profile_id"]] == "test"}
        released = load_memories(release / DATASET_NAME)
        self.assertEqual(len(released), len(legacy) - len(original_test) + len(SAMPLES))
        self.assertFalse(original_test & {row["memory_id"] for row in released})
        test_rows = load_memories(frozen / "test.json")
        self.assertEqual(len(test_rows), 1)
        self.assertNotIn(test_rows[0]["profile_id"], historic_profiles)
        self.assertEqual(splits["release_dataset_sha256"], manifest["dataset_hashes"][DATASET_NAME])
        self.assertEqual(sha256((frozen / "test.json").read_bytes()).hexdigest(), splits["dataset_hashes"]["test.json"])
        self.assertEqual(sha256(LEGACY_PATH.read_bytes()).hexdigest(), baseline_hash)
        with self.assertRaises(FileExistsError):
            freeze_splits(release, frozen, reviews={}, threshold=0.5)

    def test_rejects_repeated_scenario_families_across_partitions(self):
        training = self.ingest_batch("train", "train", family="shared_outline")
        test = self.ingest_batch("test", "test", family="shared_outline")
        with self.assertRaisesRegex(ValueError, "Scenario family crosses splits"):
            merge_batches([training, test], self.root / "release", include_legacy=False, reviews={}, threshold=0.5)

    def test_rejects_exact_copy_of_historical_test_note(self):
        legacy, historical, _ = legacy_history()
        old_test = next(row for row in legacy if historical[row["profile_id"]] == "test")
        notes, profiles = self.batch("copy", "train", (old_test["memory_text"], old_test["labels"][0]))
        destination = self.root / "rejected"
        with self.assertRaises(QualityError) as failure:
            ingest(notes, [profiles], destination, batch_id="copy", seed=1,
                   method="test fixture", reviews={}, threshold=0.5)
        self.assertFalse(destination.exists())
        self.assertTrue(any(item.get("field") == "normalized_text" for item in failure.exception.report["issues"]))

    def test_revision_log_changes_only_logged_text_and_keeps_line_endings(self):
        notes, _ = self.batch("rev", "train")
        notes.write_bytes(notes.read_bytes().replace(b"\n", b"\r\n"))
        old = SAMPLES["train"][0]
        new = old.replace("düzelttim", "düzelttm")
        log = self.write("log.json", {"revision_id": "r1", "revisions": [
            {"drafts": str(notes), "changes": [{"draft_id": "rev", "change": "informal_spelling",
                                                "old_text": old, "new_text": new}]}]})
        result = revise_drafts(notes, log, self.root / "revised.json")
        self.assertEqual(result["revised"], 1)
        revised_bytes = (self.root / "revised.json").read_bytes()
        self.assertIn(b"\r\n", revised_bytes)
        [draft] = load_json(self.root / "revised.json")["drafts"]
        self.assertEqual((draft["memory_text"], draft["labels"]), (new, ["CAREER"]))
        with self.assertRaises(FileExistsError):
            revise_drafts(notes, log, self.root / "revised.json")

        stale = self.write("stale.json", {"revision_id": "r1", "revisions": [
            {"drafts": str(notes), "changes": [{"draft_id": "rev", "change": "lengthen",
                                                "old_text": "başka bir metin", "new_text": new}]}]})
        with self.assertRaisesRegex(ValueError, "no longer matches"):
            revise_drafts(notes, stale, self.root / "stale_out.json")
        self.assertFalse((self.root / "stale_out.json").exists())

    def test_duplicate_json_keys_fail_at_input(self):
        path = self.root / "invalid.json"
        path.write_text('{"memories": [], "memories": []}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            load_json(path)


if __name__ == "__main__":
    unittest.main()
