#!/usr/bin/env python3
"""Generate every dictionary word that can be formed from the letters of an input word.

Reads the previous step's output from /output/input.json (shape: {"word": "..."}),
finds all dictionary words whose letters are a sub-multiset of the input word's
letters, and writes the result to /output/result.json (+ words.txt).
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

OUTPUT_DIR = Path("/output")
DICTIONARY = Path("/usr/share/dict/words")
MIN_LENGTH = 2


def read_input_word() -> str:
    input_path = OUTPUT_DIR / "input.json"
    step_input = json.loads(input_path.read_text(encoding="utf-8")) if input_path.exists() else {}
    word = step_input.get("word")
    if not isinstance(word, str) or not word.strip():
        raise SystemExit("No 'word' found in /output/input.json — the human step must provide one.")
    return word.strip().lower()


def can_be_formed(candidate: Counter[str], pool: Counter[str]) -> bool:
    return all(pool.get(letter, 0) >= needed for letter, needed in candidate.items())


def main() -> None:
    word = read_input_word()
    pool = Counter(letter for letter in word if letter.isalpha())

    matches: list[str] = []
    seen: set[str] = set()
    with DICTIONARY.open(encoding="utf-8", errors="ignore") as handle:
        for line in handle:
            candidate = line.strip().lower()
            if len(candidate) < MIN_LENGTH or not candidate.isalpha() or candidate in seen:
                continue
            if can_be_formed(Counter(candidate), pool):
                seen.add(candidate)
                matches.append(candidate)

    matches.sort(key=lambda entry: (len(entry), entry))
    result = {
        "status": "success",
        "input_word": word,
        "count": len(matches),
        "words": matches,
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    (OUTPUT_DIR / "words.txt").write_text("\n".join(matches) + "\n", encoding="utf-8")

    print(f"Input word: {word!r}")
    print(f"{len(matches)} words can be formed from its letters:")
    for entry in matches:
        print(entry)


if __name__ == "__main__":
    main()
