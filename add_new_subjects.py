#!/usr/bin/env python3
"""Safely append Unix, Computer Networks and Operating Systems questions.

Run from the project root:
    python add_new_subjects.py

Creates a timestamped backup before editing, validates all 90 additions,
avoids duplicate question text, and writes the updated JSON atomically.
"""
import json
import os
import shutil
from datetime import datetime
from pathlib import Path

TARGET = Path("interviewiq/data/questions.json")
NEW_QUESTIONS = Path("new_subject_questions.json")

def main():
    if not TARGET.exists() or not NEW_QUESTIONS.exists():
        raise SystemExit("Run from the project root and keep new_subject_questions.json beside this script.")
    existing = json.loads(TARGET.read_text(encoding="utf-8"))
    additions = json.loads(NEW_QUESTIONS.read_text(encoding="utf-8"))
    required = {"subject", "topic", "difficulty", "category", "text",
                "expected_concepts", "reference_answer", "evaluation_criteria"}
    if not isinstance(existing, list) or not isinstance(additions, list):
        raise SystemExit("Both question files must contain JSON arrays.")
    for i, q in enumerate(additions, 1):
        missing = required - q.keys()
        if missing:
            raise SystemExit(f"Question {i} is missing fields: {sorted(missing)}")
        if q["difficulty"] not in {"basic", "intermediate", "advanced"}:
            raise SystemExit(f"Invalid difficulty in question {i}.")
        if q["category"] != "technical" or not q["expected_concepts"] or not q["reference_answer"].strip():
            raise SystemExit(f"Question {i} has invalid category or missing evaluation content.")
    expected = {"Unix": 30, "Computer Networks": 30, "Operating Systems": 30}
    counts = {}
    for q in additions:
        counts[q["subject"]] = counts.get(q["subject"], 0) + 1
    if counts != expected:
        raise SystemExit(f"Expected {expected}; received {counts}. No files changed.")
    existing_texts = {q["text"].strip().casefold() for q in existing}
    fresh = [q for q in additions if q["text"].strip().casefold() not in existing_texts]
    if len(fresh) != 90:
        raise SystemExit(f"Expected 90 unique additions, found {len(fresh)}. No files changed.")
    backup = TARGET.with_name(f"questions.json.backup-{datetime.now().strftime('%Y%m%d-%H%M%S')}")
    shutil.copy2(TARGET, backup)
    updated = existing + fresh
    temp = TARGET.with_suffix(".json.tmp")
    temp.write_text(json.dumps(updated, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temp, TARGET)
    print(f"Backup created: {backup}")
    print(f"Added {len(fresh)} questions. New total: {len(updated)}")
    for subject in sorted(expected):
        print(f"{subject}: {sum(q['subject'] == subject for q in updated)} questions")

if __name__ == "__main__":
    main()
