"""Known v3 cases only. Compare real CLI bytes to in-process results."""
import json
import math
import subprocess
import sys
from time import perf_counter

import search


def context_bytes(cases, sizes, misses, cards):
    """Model one full guide per positive, or only on a top-three miss."""
    positive = manual = fallback = 0
    guides = {}
    for number, (case, size) in enumerate(zip(cases, sizes, strict=True), 1):
        if case["gold"] is None:
            continue
        positive += size
        source = cards[case["gold"]]["source"].split("#")[0]
        if source not in guides:
            text = (search.HERE.parent / source).read_text(encoding="utf8")
            guides[source] = len(text.encode("utf8"))
        manual += guides[source]
        if number in misses:
            fallback += guides[source]
    return dict(cli_bytes=sum(sizes), positive_cli_bytes=positive,
                manual_est_bytes=manual, fallback_est_bytes=fallback,
                combined_est_bytes=positive + fallback)


def p95(values):
    return round(sorted(values)[math.ceil(.95 * len(values)) - 1], 3)


def measure(split, cases, cards):
    cold, warm, sizes = [], [], []
    hits = negatives = abstentions = violations = 0
    misses = []
    for number, row in enumerate(cases, 1):
        query = {k: row[k] for k in ("intent", "must")}
        raw = search.encode(query)
        start = perf_counter()
        data = subprocess.run([sys.executable, "-B", search.HERE / "search.py"],
                              input=raw, stdout=subprocess.PIPE, check=True).stdout
        cold.append((perf_counter() - start) * 1000)
        start = perf_counter()
        expected = search.encode(search.bounded(search.search(query, cards))) + b"\n"
        warm.append((perf_counter() - start) * 1000)
        sizes.append(len(data))
        response = json.loads(data)
        ids = [c["id"] for c in response["results"]]
        if (data != expected or response["error"] or response["issues"]
                or len(set(ids)) != len(ids) or len(ids) > 3
                or bool(ids) == bool(response["abstain"])):
            raise ValueError((split, number, "contract mismatch"))
        allowed = row["allowed"]
        if allowed is None:
            if query["must"]:
                raise ValueError("missing eligibility labels")
            allowed = cards
        violations += len(set(ids) - set(allowed))
        if row["gold"] is None:
            negatives += 1
            abstentions += not ids
        elif row["gold"] in ids:
            hits += 1
        else:
            misses.append(number)
    positives = len(cases) - negatives
    costs = context_bytes(cases, sizes, misses, cards)
    print(split, f"top3={hits}/{positives} abstain={abstentions}/{negatives}",
          f"hard_violations={violations} misses={misses}",
          *(f"{key}={value}" for key, value in costs.items()),
          f"bytes_p95={p95(sizes)} max={max(sizes)}",
          f"cold_p95_ms={p95(cold)} warm_p95_ms={p95(warm)}", flush=True)
    return (hits >= (25 if split == "replay" else positives)
            and negatives == abstentions and not violations
            and p95(sizes) <= 1500 and max(sizes) <= 2400)


if __name__ == "__main__":
    cards = search.catalog()
    rows = [json.loads(line) for line in
            (search.HERE / "gold-v3.jsonl").read_text(encoding="utf8").splitlines()]
    counts = {"dev": (9, 3), "replay": (28, 8), "regression": (1, 6),
              "probe": (4, 8), "neon": (3, 9)}
    passed = True
    for split, (positive, negative) in counts.items():
        cases = [row for row in rows if row["split"] == split]
        if len(cases) != positive + negative or sum(bool(r["gold"]) for r in cases) != positive:
            raise ValueError(split)
        passed &= measure(split, cases, cards)
    sys.exit(0 if passed else 1)
