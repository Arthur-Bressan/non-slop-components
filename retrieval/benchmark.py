"""Known v3 regressions and a public diagnostic; no holdout is bundled."""
import json
import math
import subprocess
import sys
from collections import Counter
from time import perf_counter

import search


def p95(values):
    return round(sorted(values)[math.ceil(.95 * len(values)) - 1], 3)


def run_cases(split, cases, cards):
    samples = []
    for number, row in enumerate(cases, 1):
        label = row.get("id", number)
        query = {k: row[k] for k in ("intent", "must")}
        raw = search.encode(query)
        start = perf_counter()
        data = subprocess.run([sys.executable, "-B", search.HERE / "search.py"],
                              input=raw, stdout=subprocess.PIPE, check=True,
                              timeout=10).stdout
        cold = (perf_counter() - start) * 1000
        start = perf_counter()
        expected = search.encode(search.bounded(search.search(query, cards))) + b"\n"
        warm = (perf_counter() - start) * 1000
        response = json.loads(data)
        ids = [c["id"] for c in response["results"]]
        if (data != expected or response["error"] or response["issues"]
                or len(set(ids)) != len(ids) or len(ids) > 3
                or bool(ids) == bool(response["abstain"])):
            raise ValueError((split, label, "contract mismatch"))
        allowed = row["allowed"]
        if allowed is None:
            if query["must"]:
                raise ValueError((split, label, "missing eligibility labels"))
            allowed = cards
        samples.append({
            "case": row, "label": label, "ids": ids,
            "violation": len(set(ids) - set(allowed)),
            "bytes": len(data), "cold": cold, "warm": warm,
        })
    return samples


def summarize(split, samples):
    positives = [s for s in samples if s["case"]["gold"] is not None]
    negatives = [s for s in samples if s["case"]["gold"] is None]
    misses = [s["label"] for s in positives if s["case"]["gold"] not in s["ids"]]
    false_positives = [s["label"] for s in negatives if s["ids"]]
    hits = len(positives) - len(misses)
    abstentions = len(negatives) - len(false_positives)
    violations = sum(s["violation"] for s in samples)
    sizes = [s["bytes"] for s in samples]
    print(split, f"top3={hits}/{len(positives)} abstain={abstentions}/{len(negatives)}",
          f"hard_violations={violations} misses={misses} false_positives={false_positives}",
          f"bytes_p95={p95(sizes)} max={max(sizes)}",
          f"cold_p95_ms={p95([s['cold'] for s in samples])}",
          f"warm_p95_ms={p95([s['warm'] for s in samples])}", flush=True)
    contract = not violations and p95(sizes) <= 1500 and max(sizes) <= 2400
    return contract, hits, len(positives), not false_positives


FAMILIES = ("paraphrase", "stack-direction", "unverified", "ambiguity")
LANGUAGES = ("en", "pt")
PUBLIC_FIELDS = {"id", "family", "lang", "intent", "must", "gold", "allowed"}


def load_rows(filename):
    return [json.loads(line, object_pairs_hook=search.unique) for line in
            (search.HERE / filename).read_text(encoding="utf8").splitlines()]


def validate_public(rows, cards, known_rows):
    ids = set()
    intents = {search.plain(r["intent"]) for r in known_rows}
    counts = Counter()
    for row in rows:
        if (not isinstance(row, dict) or set(row) != PUBLIC_FIELDS
                or not search.strings([row["id"]]) or row["lang"] not in LANGUAGES
                or row["family"] not in FAMILIES or row["id"] in ids):
            raise ValueError("invalid public fixture")
        search.validate({k: row[k] for k in ("intent", "must")})
        intent = search.plain(row["intent"])
        if intent in intents:
            raise ValueError((row["id"], "duplicate normalized intent"))
        ids.add(row["id"])
        intents.add(intent)
        counts[row["family"], row["lang"]] += 1
        gold, allowed = row["gold"], row["allowed"]
        # Verify the supplied labels before running the ranker. Never repair
        # a stale list from engine output or count relevance as eligibility.
        expected = {key for key, card in cards.items() if search.eligible(card, row["must"])}
        if ((gold is not None and (not isinstance(gold, str) or gold not in expected))
                or (allowed is None and row["must"])
                or (allowed is not None and (
                    not search.strings(allowed) or set(allowed) != expected))):
            raise ValueError((row["id"], "invalid public labels"))
    if counts != {(f, lang): 3 for f in FAMILIES for lang in LANGUAGES}:
        raise ValueError("public fixture must have three cases per family and language")


def public_diagnostic(cards, known_rows):
    rows = load_rows("public-diagnostic-v3.jsonl")
    validate_public(rows, cards, known_rows)
    samples = run_cases("public", rows, cards)
    passed, _, _, _ = summarize("public", samples)
    for attr, values in (("lang", LANGUAGES), ("family", FAMILIES)):
        for value in values:
            summarize(f"public/{value}", [s for s in samples if s["case"][attr] == value])
    # Public relevance is diagnostic; protect the contract without tuning on it.
    return passed


if __name__ == "__main__":
    cards = search.catalog()
    rows = load_rows("gold-v3.jsonl")
    counts = {"dev": (9, 3), "replay": (28, 8), "regression": (1, 6),
              "probe": (4, 8), "neon": (3, 9)}
    passed = True
    for split, (positive, negative) in counts.items():
        cases = [row for row in rows if row["split"] == split]
        if len(cases) != positive + negative or sum(bool(r["gold"]) for r in cases) != positive:
            raise ValueError(split)
        contract, hits, _, abstains = summarize(split, run_cases(split, cases, cards))
        passed &= contract and abstains and hits >= (25 if split == "replay" else positive)
    passed &= public_diagnostic(cards, rows)
    sys.exit(0 if passed else 1)
