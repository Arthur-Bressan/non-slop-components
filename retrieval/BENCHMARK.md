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
curated against the v3 card titles/semantics and their evidence limits. The
query and labels were fixed before the first diagnostic run, with 12 EN and 12
PT prompts, three per language in each family. No normalized intent is copied
from the known rows, but component concepts and the corpus were not held out; this is
not independent proof of generalization. `gold` is one defensible expected card,
or null for expected abstention; this fixture does not judge unlabelled
alternative recommendations. `allowed` enumerates IDs permitted by explicit
constraints; null means no hard filter is asserted. A constraint-compliant
but irrelevant card can still be a miss or a false positive. “Unverified” tests
what evidence the CLI can back from the frozen corpus, not the actual quality or
safety of any source.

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
3.12.16 and unchanged baseline engine; local timings are illustrative and
vary with host/load. A p95 over a small slice is nearest-rank and may equal max.

The two public false positives are `pub-20` (physical cards → layered drawer)
and `pub-23` (paper tab → named tab variants). Relevance is reported, not a
pass/fail gate on this exposed diagnostic. The existing CI command still gates
known quality thresholds, CLI/in-process byte equality, output shape and unique
max-three results. Both sets additionally gate zero hard eligibility violations,
p95 ≤ 1500 bytes and absolute ≤ 2400 bytes. No ranking or labels were changed
to raise the observed scores.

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
