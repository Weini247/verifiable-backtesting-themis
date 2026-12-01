# THEMIS — the judge before the trade

*Engine and method*

**THEMIS** is the evidence engine behind **PLUTOS**, a long-only, daily equity research bot. PLUTOS proposes; THEMIS decides whether a proposal has earned the right to touch money. It is built around one conviction: **a backtest is a claim, and a claim needs an adversary.**

This chapter describes the engine and the method. It does not publish market data, strategy parameters or empirical results. The equity data behind the private studies are licensed for personal research only, so no figure, table, metric or qualitative finding derived from them appears here. What you can inspect and run is the method itself, on synthetic data: [Mini-THEMIS](../mini_themis/README.md).

## Six guarantees

| Guarantee | How THEMIS enforces it |
|---|---|
| **Every cent is accounted for** | All money is exact rational arithmetic, never floats. Every fee, spread proxy, dividend receivable and cash-limited partial fill is a separate journal event. |
| **History cannot be rewritten quietly** | Each journal event commits to its predecessor with SHA-256. A replay must reproduce the journal byte for byte. |
| **Nobody grades their own homework** | An independent verifier recomputes fees, cash, positions, equity and terminal values for every arm from the journal alone. It then issues its own verdict, which must agree with the runner's. |
| **The future stays unseen** | The causal market adapter judges each price only when it would have been known. Delisted names are carried, not settled with hindsight, and an unknown dividend payment date stays unspendable. |
| **One shot means one shot** | A final-test partition is sealed. Opening it requires a typed approval record bound to the exact specification, code digest and data digests. Exclusive custody markers are written *before* the first sealed byte is read. The process grant covers only the registered instruments and window. A second attempt, a restart after a crash or a changed line of code all fail closed. |
| **The verdict exists before the result** | Decision states are frozen in advance: SUPPORTED, FALSIFIED, NOT_CONFIRMED, INCONCLUSIVE and INVALID. Placebos trade exactly as intensely as the candidate. If a placebo cannot match the candidate and that mismatch *could* flip the outcome, the verdict is INCONCLUSIVE, however good the numbers look. |

![THEMIS evidence pipeline](../assets/architecture.svg)

## An AI research team with a red team built in

PLUTOS is developed by an orchestrated team of AI systems under human responsibility:
- **Orchestrator:** a Claude model designs studies, writes code and keeps the ledger.
- **Independent reviewers:** an external reviewer model (Astra 6.2) and a Codex agent audit the work with read-only access to a clean clone that contains no data, no run artefacts and no private files.
- **Owner:** the human owner holds every decision that involves money, accounts, orders or publication.

The red team is not decoration. Before the single sealed test of the candidate, the first review returned **NO_GO** with four blockers, among them hindsight in delisting handling, opening-price validity judged at the close, and a seal gate that was too weak. All eleven findings were verified against the code and fixed. A second review returned **GO WITH AMENDMENTS**. One of those amendments was a blocker that would have let a perfectly valid two-year run fail at the very last write, consuming the one-shot test without leaving a result. Only then did the owner approve, verbatim, the unsealing, and the run executed once with every check passing.

## Method, not hype

Each study in the PLUTOS line follows the same pattern:
1. **Freeze** the specification and issue a scope record with its canonical hash. The runner refuses to start otherwise.
2. **Rehearse** the full pipeline on already exposed data to find bugs, never to tune.
3. **Run** once and verify every arm independently.
4. **Record** the verdict, including negative and inconclusive ones, in a decision log and run ledger.
5. **Never rescue** a result by changing windows, costs or universes after seeing it.

Studies after the sealed test examined cost-aware decision layers, volatility sizing, start-capital effects and profit-withdrawal rules. Several ideas were rejected by their own frozen criteria. That is the system working as intended.

## Integration

PLUTOS and THEMIS run as a service of ENNEAD, a private desktop workspace. ENNEAD reads only finished, schema-checked artefacts, such as status, daily reports, case series and intents, and has no command channel.

## What comes next

PLUTOS now enters a pre-registered **12-month paper-trading phase**: live market data, a real broker paper account and fake money. The economic verdict comes from shadow ledgers of the candidate and an investable passive basket. The paper account is used only to measure how faithfully real execution matches the simulation. A prospective forecast-calibration alarm uses the project's own variance bounds for overlapping intervals ([filtered-variance-extremals](https://github.com/Weini247/filtered-variance-extremals)) together with a chained Chernoff bound and an alpha-spending schedule, so monthly looks cannot inflate false alarms.

Live trading with real money is a separate, later decision. It would come with manual approval of every order.

## Boundaries

- **No data, parameters or results:** no market data, strategy parameters, specifications, run artefacts, review transcripts or private source code are published. No empirical result derived from the licensed equity data is stated here.
- **No claims:** the text makes no performance claim, offers no investment advice and does not invite anyone to trade.
- **Mini-THEMIS** is an independent teaching model, not an excerpt of the private engine.
- **Licence and responsibility:** no open-source licence is granted; all rights reserved. AI assistance is disclosed, and scientific and publication responsibility remains human.
