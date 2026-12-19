# Public lexical diagnostic (v3)

This is an engineering diagnostic, not a blind test, a skill A/B, or an
embeddings evaluation. It runs only the optional local lexical CLI. Neither the
search code nor its 31-card corpus changes in this benchmark PR.

## Frozen reference

- Baseline implementation commit: `d8e598487bdb348cbc0ada3d280318892fb68564`.
- `search.py` blob: `826b924c653c536016a1edf7b6fadb04023f7281`.
- `corpus-v3.json` blob: `2aff461397d9f3e3d5fae6e1411a4f8feb6be586`.
- [Known regressions](gold-v3.jsonl) keep their original gates and are not
  pooled: dev 9/9 top 3 and 3/3 correct abstentions, replay 25/28 and 8/8,
  regression 1/1 and 6/6, probe 4/4 and 8/8, and Neon regressions 3/3 and 9/9.

[Public diagnostic cases](public-diagnostic-v3.jsonl) are human-readable,
curated against the v3 card titles and evidence limits. After the initial run
at ce92b36, review identified two inconsistent prompts. The corrected public
set keeps all 24 IDs, 12 EN and 12 PT, with three per language in each family.
The denominators remain 10 positives and 14 expected abstentions. Explicit
constraints now cover 11 of 24 cases, previously 12. Only pub-09 and pub-12
changed. Historical cases and gates remain frozen.

- pub-09 retains the upward page request. Upward motion has no structured
  direction value in v3, so the old downward constraint and allowlist were
  removed. Returning any card counts as a false positive here.
- pub-12 retains its positive diagonal target and explicit filters. Removing
  the negative comparison leaves a cornerward motion paraphrase. It still
  misses with the frozen engine.

No normalized intent is copied from the historical rows. The public cases
were reviewed after exposure and share concepts with those rows. They
cannot establish generalization. Each positive has one expected card in
`gold`. Null means expected abstention. Other relevant answers are unjudged.
The validator rejects duplicate JSON keys and blank IDs. It checks each
`allowed` list against the full set eligible under `must` before scoring.
Null is valid only without constraints. The check uses the engine's own
eligibility predicate, so shared mistakes in that predicate may escape it.
Unverified requirements measure evidence in this corpus only.

| Slice | Top 3 | Correct abstentions |
| --- | ---: | ---: |
| Public total | 2/10 | 12/14 |
| English | 2/5 | 6/7 |
| Portuguese | 0/5 | 6/7 |
| Paraphrase | 2/6 | n/a |
| Stack and direction | 0/4 | 2/2 |
| Unverified requirements | n/a | 6/6 |
| Ambiguity or no suitable match | n/a | 4/6 |

Observed no outputs outside the labelled hard eligibility sets. Public CLI
response size was 746 UTF-8 bytes at p95 and 1066 bytes max, including final LF.
These are bytes, not model tokens. Reproducible size/ranking snapshot from Python
3.12.10 on Windows with the unchanged engine. Local timings are illustrative and
vary with host/load. A p95 over a small slice is nearest-rank and may equal max.

The two public false positives are `pub-20` (physical cards → layered drawer)
and `pub-23` (paper tab → named tab variants). Relevance is reported, not a
pass/fail gate on this exposed diagnostic. The existing CI command still gates
known quality thresholds, CLI/in-process byte equality, output shape and unique
max-three results. Both sets additionally gate zero hard eligibility violations,
p95 ≤ 1500 bytes and absolute ≤ 2400 bytes. The corrected diagnostic shows no change in aggregate scores.

## Reproduce

From the repo root:

```sh
python -B retrieval/test_search.py
python -B retrieval/benchmark.py
```

Keep `public` separate from the historical splits and record exact corpus,
engine version, hardware, interpreter and command for any comparison.

## Future sealed holdout (not run or bundled)

1. Have an independent curator prepare and freeze a private labelled lot before
   testing a new ranker: suggested 120 prompts, 60 per language, distributed
   across paraphrases, multi-constraint combinations, clear valid requests and
   negatives (unknown evidence, ambiguities and out-of-domain requests).
   Keep paraphrase/translation/intent families together so they do not leak
   between development and holdout. Record label rationale and all acceptable
   IDs before seeing outputs.
2. Store the lot privately with a dated version and hash. The ranker implementer
   sees the public diagnostic only. Predeclare desired quality and non-inferiority
   targets on top 3 and abstentions, zero hard violations and size ceilings; do
   not choose thresholds after opening the results.
3. Run lexical baseline and candidate on the same frozen catalogue, unchanged
   queries and host; compare top 3, correct abstention, hard violations, bytes
   p95/max, and cold/warm p95 by language and family. Publish denominators and
   aggregate results, not queries or labels of the still-sealed lot. If exposed
   or used to tune, treat it as development data and freeze a fresh holdout.
