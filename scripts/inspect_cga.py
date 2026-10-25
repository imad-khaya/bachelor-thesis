"""Download and inspect the official CGA-WIKI corpus (Python standard library only)."""

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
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
    print(f"Archive: {archive}")
    with archive.open("rb") as source:
        print(f"SHA256: {hashlib.file_digest(source, 'sha256').hexdigest()}")
    print("Files:")
    for path in sorted(DATA.rglob("*")):
        if path.is_file():
            print(f"  {path.relative_to(DATA)}: {path.stat().st_size:,} bytes")


def load():
    """Return original records, including all conversation annotation_year values."""
    conversations = json.loads((DATA / "conversations.json").read_text(encoding="utf-8"))
    with (DATA / "utterances.jsonl").open(encoding="utf-8") as source:
        utterances = [json.loads(line) for line in source if line.strip()]
    return conversations, utterances


def inspect(conversations, utterances):
    """Describe raw records; never filter or write a processed dataset."""
    grouped = defaultdict(list)
    for row in utterances:
        grouped[row["conversation_id"]].append(row)
    ids = {row["id"]: row for row in utterances}
    assert len(ids) == len(utterances), "Duplicate utterance IDs"
    assert set(grouped) == set(conversations), "Conversation membership mismatch"
    assert all(type(c["conversation_has_personal_attack"]) is bool for c in conversations.values())
    assert {c["annotation_year"] for c in conversations.values()} == {"2018", "2019"}
    assert all(conversations[cid]["conversation_has_personal_attack"] ==
               any(row["meta"]["comment_has_personal_attack"] for row in rows)
               for cid, rows in grouped.items()), "Comment/conversation labels disagree"
    lines = ["# CGA-WIKI inspection (Step 1)", "",
             "Full official distribution; original records and annotation_year retained unchanged.", "",
             "## Conversation counts", "", "| Round | Stable | Derailed | Total |",
             "| --- | ---: | ---: | ---: |"]
    for year in ["2018", "2019", "All"]:
        counts = Counter(c["conversation_has_personal_attack"] for c in conversations.values()
                         if year == "All" or c["annotation_year"] == year)
        lines.append(f"| {year} | {counts[False]:,} | {counts[True]:,} | {sum(counts.values()):,} |")
    lines += ["", "## Conversation lengths", "",
              "Both definitions are reported for inspection; no rows are removed from the data.", "",
              "| Records counted | Group | Total records | Min | Q1 | Median | Q3 | Mean | Max |",
              "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for include_headers in [True, False]:
        for label in [None, False, True]:
            lengths = [sum(include_headers or not row["meta"]["is_section_header"] for row in rows)
                       for cid, rows in grouped.items()
                       if label is None or conversations[cid]["conversation_has_personal_attack"] == label]
            q1, median, q3 = statistics.quantiles(lengths, n=4, method="inclusive")
            group = "All" if label is None else ("Derailed" if label else "Stable")
            kind = "All utterances" if include_headers else "Comments (not headers)"
            lines.append(f"| {kind} | {group} | {sum(lengths):,} | {min(lengths)} | {q1:g} | "
                         f"{median:g} | {q3:g} | {statistics.mean(lengths):.3f} | {max(lengths)} |")
    ties = sum(len(rows) != len({r["timestamp"] for r in rows}) for rows in grouped.values())
    unordered = sum(any(a["timestamp"] > b["timestamp"] for a, b in zip(rows, rows[1:]))
                    for rows in grouped.values())
    missing_parents = [r["id"] for r in utterances if r["reply-to"] is not None and r["reply-to"] not in ids]
    backward = sum(r["timestamp"] < ids[r["reply-to"]]["timestamp"] for r in utterances
                   if r["reply-to"] in ids)
    lines += ["", "## Structure and integrity", "",
              f"- Utterance fields: {', '.join(sorted(set().union(*(r.keys() for r in utterances))))}.",
              f"- Utterance meta fields: {', '.join(sorted(set().union(*(r['meta'].keys() for r in utterances))))}.",
              f"- Conversation fields: {', '.join(sorted(set().union(*(c.keys() for c in conversations.values()))))}.",
              f"- Section headers: {sum(r['meta']['is_section_header'] for r in utterances):,}.",
              f"- Distinct speakers in utterances: {len({r['speaker'] for r in utterances}):,}.",
              f"- Conversations with tied timestamps: {ties:,}.",
              f"- Conversations whose raw file order has a timestamp decrease: {unordered:,}.",
              f"- Missing reply targets: {len(missing_parents):,}.",
              f"- Conversation IDs absent from utterance IDs: {sum(cid not in ids for cid in conversations):,}.",
              f"- Self-replies: {sum(r['reply-to'] == r['id'] for r in utterances):,}.",
              f"- Replies timestamped before their parent: {backward:,}.",
              "- Unique utterance IDs, conversation membership, both annotation rounds, and agreement of conversation/comment attack labels checked successfully.",
              "- Stable = conversation_has_personal_attack false; derailed = true. verified and pair_verified are quality flags, not outcome labels.",
              "- conversation_id joins each utterance to a key in conversations.json. Documentation defines it as the first utterance ID, but that root record is not always present in this release. id identifies an utterance. The raw reply field is spelled reply-to.",
              "- timestamp stores Unix seconds. File position is not a reliable chronological order. Ties are unresolved in this inspection; reply-to supplies additional structure for a future ordering decision.",
              "- Quartiles use Python statistics.quantiles(method='inclusive').", "",
              "## Example conversations", "",
              "One short conversation per annotation round and outcome, selected deterministically by ID from conversations with unique timestamps. All records are shown, ordered by timestamp, with headers marked. These examples illustrate structure, not representativeness. Text is displayed verbatim; no cleaning is applied."]
    for year in ["2018", "2019"]:
        for label in [False, True]:
            candidates = [cid for cid, rows in grouped.items()
                          if conversations[cid]["annotation_year"] == year
                          and conversations[cid]["conversation_has_personal_attack"] == label
                          and len(rows) == len({r["timestamp"] for r in rows})]
            cid = min(candidates, key=lambda key: (len(grouped[key]), key))
            lines += ["", f"### {cid} — {year}, {'derailed' if label else 'stable'}", "",
                      f"Page: {conversations[cid]['page_title']}", ""]
            for number, row in enumerate(sorted(grouped[cid], key=lambda r: r["timestamp"]), 1):
                stamp = datetime.fromtimestamp(row["timestamp"], timezone.utc).isoformat()
                lines += [f"{number}. {stamp} | id={row['id']} | speaker={row['speaker']} | "
                          f"reply-to={row['reply-to']} | header={row['meta']['is_section_header']} | "
                          f"attack={row['meta']['comment_has_personal_attack']}", "", "```text",
                          row["text"], "```", ""]
    outcomes = Counter(c["conversation_has_personal_attack"] for c in conversations.values())
    comment_lengths = [sum(not r["meta"]["is_section_header"] for r in rows)
                       for rows in grouped.values()]
    lines += ["", "## Short summary", "",
              f"We downloaded and inspected the full official CGA-WIKI dataset, containing Wikipedia discussions from both annotation rounds (2018 and 2019). It contains {len(conversations):,} conversations: {outcomes[False]:,} labelled stable (no annotated personal attack) and {outcomes[True]:,} labelled derailed (containing an annotated personal attack). The annotation year remains available for every conversation.", "",
              f"There are {len(utterances):,} records in total, of which {sum(comment_lengths):,} are actual comments and the rest are section headings. Conversations contain about {statistics.mean(comment_lengths):.1f} comments on average, with a median of {statistics.median(comment_lengths):g} and a range of {min(comment_lengths)} to {max(comment_lengths)}. The full report above includes four example conversations.", "",
              "The main issue to resolve later is turn order: file order is not always chronological, some timestamps are tied, and some reply links are missing or inconsistent. We recorded these issues without changing the data or choosing a repair rule.", "",
              "The next requested data-handling step will need utterances.jsonl for comment text, IDs, timestamps, reply links and comment flags, plus conversations.json for conversation labels and metadata, including annotation_year. Step 1 is complete; no preprocessing, emotion models or volatility analysis have been performed."]
    return "\n".join(lines)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--report", type=Path,
                        default=ROOT / ".docs" / "step_1_cga_inspection.md",
                        help="Save UTF-8 Markdown (default: .docs/step_1_cga_inspection.md)")
    args = parser.parse_args()
    if args.download:
        download()
    conversations, utterances = load()
    report = inspect(conversations, utterances)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(report + "\n", encoding="utf-8")
    print(report)
