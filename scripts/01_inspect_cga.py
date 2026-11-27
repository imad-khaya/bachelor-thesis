"""Step 1: Download and inspect the CGA-WIKI corpus.

Downloads the official archive from Cornell, extracts it, and prints
basic dataset statistics. No data is modified or filtered.
"""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import shutil
import statistics
import sys
from urllib.request import urlopen
import zipfile

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
NAME = "conversations-gone-awry-corpus"
DATA = RAW / NAME
URL = f"https://zissou.infosci.cornell.edu/convokit/datasets/{NAME}/{NAME}.zip"


def download():
    RAW.mkdir(parents=True, exist_ok=True)
    archive = RAW / f"{NAME}.zip"
    if not archive.exists():
        partial = archive.with_suffix(".zip.part")
        with urlopen(URL, timeout=120) as response, partial.open("wb") as output:
            shutil.copyfileobj(response, output)
        partial.replace(archive)
    with zipfile.ZipFile(archive) as source:
        for item in source.infolist():
            target = (RAW / item.filename).resolve()
            if not target.is_relative_to(RAW.resolve()):
                raise ValueError(f"Unsafe archive path: {item.filename}")
        source.extractall(RAW)
    with archive.open("rb") as source:
        print(f"Archive SHA256: {hashlib.file_digest(source, 'sha256').hexdigest()}")


def load():
    """Return (conversations_dict, utterances_list) from the raw corpus."""
    conversations = json.loads((DATA / "conversations.json").read_text(encoding="utf-8"))
    with (DATA / "utterances.jsonl").open(encoding="utf-8") as source:
        utterances = [json.loads(line) for line in source if line.strip()]
    return conversations, utterances


def inspect(conversations, utterances):
    """Validate and print dataset statistics."""
    grouped = defaultdict(list)
    for row in utterances:
        grouped[row["conversation_id"]].append(row)
    ids = {row["id"]: row for row in utterances}

    # Integrity checks
    assert len(ids) == len(utterances), "Duplicate utterance IDs"
    assert set(grouped) == set(conversations), "Conversation membership mismatch"
    assert all(type(c["conversation_has_personal_attack"]) is bool
               for c in conversations.values())
    assert {c["annotation_year"] for c in conversations.values()} == {"2018", "2019"}

    # Counts
    outcomes = Counter(c["conversation_has_personal_attack"] for c in conversations.values())
    comment_lengths = [sum(not r["meta"]["is_section_header"] for r in rows)
                       for rows in grouped.values()]
    ties = sum(len(rows) != len({r["timestamp"] for r in rows}) for rows in grouped.values())

    print(f"Conversations: {len(conversations):,} "
          f"({outcomes[False]:,} stable, {outcomes[True]:,} derailed)")
    print(f"Utterances: {len(utterances):,} "
          f"({sum(comment_lengths):,} comments, rest are section headers)")
    print(f"Comments per conversation: mean={statistics.mean(comment_lengths):.1f}, "
          f"median={statistics.median(comment_lengths):g}, "
          f"range={min(comment_lengths)}-{max(comment_lengths)}")
    print(f"Conversations with tied timestamps: {ties:,}")
    print(f"Annotation rounds: 2018 and 2019")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    if args.download:
        download()
    conversations, utterances = load()
    inspect(conversations, utterances)
