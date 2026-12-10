"""Import one synthetic dataset profile's memories into the backend database for demos.

    python -m backend.seed P002 --name "Demo Hasan" --address "Hasan Bey"

The dataset's labels are stored as caregiver labels and its approval and sensitivity
flags are kept; each memory is still classified so the suggestion is visible.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from backend import db
from backend.classifier import Classifier, MemoryClassifier
from backend.labels import canonical_labels
from backend.main import DEFAULT_DB_PATH, insert_memory

DEFAULT_DATASET = (Path(__file__).resolve().parent.parent / "data" / "synthetic" / "v2"
                   / "synthetic_memories_combined_2000.json")


def seed_profile(db_path: str | Path, dataset_profile_id: str, display_name: str, form_of_address: str, *,
                 dataset_path: str | Path = DEFAULT_DATASET, classifier: Classifier | None = None) -> int:
    """Create a profile from a dataset profile and return its new id."""
    records = json.loads(Path(dataset_path).read_text(encoding="utf-8"))["memories"]
    selected = [r for r in records if r["profile_id"] == dataset_profile_id]
    if not selected:
        raise ValueError(f"No memories for dataset profile {dataset_profile_id!r}.")
    classifier = classifier or MemoryClassifier()

    db.init_db(db_path)
    with db.connect(db_path) as conn:
        cursor = conn.execute("INSERT INTO profiles (display_name, form_of_address) VALUES (?, ?)",
                              (display_name, form_of_address))
        profile_id = int(cursor.lastrowid)
        for record in selected:
            insert_memory(conn, classifier, profile_id, record["memory_text"],
                          labels=canonical_labels(record["labels"]), approval_status=record["approval_status"],
                          sensitive=record["sensitive"], source_id=record["source_id"],
                          is_synthetic=record["is_synthetic"])
    return profile_id


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("dataset_profile_id", help="Profile id in the dataset, e.g. P002")
    parser.add_argument("--name", required=True, help="Display name for the new profile")
    parser.add_argument("--address", required=True, help="Form of address used on cards")
    parser.add_argument("--db", default=os.environ.get("HATIRANYETER_DB") or DEFAULT_DB_PATH)
    parser.add_argument("--dataset", default=DEFAULT_DATASET)
    args = parser.parse_args(argv)
    profile_id = seed_profile(args.db, args.dataset_profile_id, args.name, args.address, dataset_path=args.dataset)
    print(f"Created profile {profile_id} from {args.dataset_profile_id} in {args.db}")


if __name__ == "__main__":
    main()
