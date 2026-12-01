# THEMIS — the judge before the trade

**A backtest is a claim. A claim needs an adversary.**

THEMIS is the evidence engine behind **PLUTOS**, a long-only, daily equity research bot. PLUTOS proposes; THEMIS decides whether a proposal has earned the right to touch money. Nothing between the claim and the verdict is trusted, including the code that produced the numbers.

![THEMIS evidence pipeline](assets/architecture.svg)

## Six guarantees

| | Guarantee | Mechanism |
|---|---|---|
| 01 | **Every cent is an event** | Exact rational arithmetic, no floats in the ledger. Fees, spread proxies, dividend receivables and cash-limited partial fills are each booked once, explicitly. |
| 02 | **History is tamper-evident** | A SHA-256 hash-chained journal. A replay must reproduce it byte for byte. |
| 03 | **A second set of books** | An independent verifier recomputes every arm from its own journal and issues its own verdict, which must agree with the runner's. |
| 04 | **No hindsight** | The causal market adapter judges prices only when they would have been known. Vanished names are carried, not settled with foresight. |
| 05 | **One shot means one shot** | The sealed final test needs a typed approval record bound to the code, specification and data digests. Exclusive custody markers are written before the first sealed byte. The grant covers only the registered instruments and window. Retries fail closed. |
| 06 | **The verdict comes first** | Five decision states are frozen before any result. Placebos trade as intensely as the candidate. If a mismatch could flip the outcome, the answer is *inconclusive*. |

## Reviewers paid to say no

PLUTOS is built by an orchestrated AI research team under human authority:
- an orchestrating model designs studies, writes code and keeps the decision log;
- independent reviewer models audit everything read-only on a clean clone that contains no data;
- the owner alone approves unsealing, orders and publication, and every approval is quoted verbatim in the record.

The first review of the one-shot test returned **NO_GO** with four blockers. All were fixed, verified in code and re-reviewed before the single run was approved. → [The full method](docs/THEMIS.md)

## Run the idea yourself

[Mini-THEMIS](mini_themis/README.md) is a 250-line, standard-library teaching model on synthetic prices. It walks through these steps:
1. freeze a specification;
2. rehearse on the research window;
3. consume the seal exactly once;
4. verify 41 runs independently;
5. apply the frozen verdict rule;
6. watch one silently forged fee break the chain.

```sh
python mini_themis/demo.py
python -m unittest discover -s mini_themis -p 'test_*.py' -v
```

## Part of ENNEAD

PLUTOS and THEMIS run as a service of **ENNEAD**, a private desktop workspace (Tauri/React). ENNEAD shows the paper-trading phase read-only. It covers every start-capital case as its own curve, the economic comparison against a passive basket, planned orders, deviations and the audit trail. ENNEAD can display, but never trade or steer; trading authority stays in the backend.

## Theory inside

The forecast-calibration alarm for the coming paper-trading phase uses the project's own variance bounds for scores on overlapping information intervals. It combines them with a chained Chernoff bound and alpha spending, so monthly looks cannot inflate false alarms. → [filtered-variance-extremals](https://github.com/Weini247/filtered-variance-extremals)

## Status

THEMIS has judged the PLUTOS research line through a sealed one-shot test and several follow-up studies. Some of those studies rejected their own ideas by their frozen criteria, which is the system working. PLUTOS now enters a pre-registered 12-month paper-trading phase with fake money. Live trading would be a separate decision, with manual approval of every order.

## Boundaries

- **No private material:** no market data, strategy, parameters, specifications, run artefacts, review transcripts or private engine code are published.
- **No licensed-data results:** the private studies use equity data licensed for personal research only, so no figure, metric or finding derived from them appears here.
- **No claims:** this repository makes no performance claim and gives no investment advice.
- **Mini-THEMIS** is an independent teaching model, not an excerpt of the private engine.
- **All rights reserved** (see [NOTICE](NOTICE.md)). AI assistance is disclosed; responsibility is human.
