# Mini-THEMIS — the evidence discipline in 250 lines

A standalone illustration on synthetic data of how THEMIS judges a trading idea. It needs only Python 3.12's standard library and runs in a few seconds.

```sh
python mini_themis/demo.py
python -m unittest discover -s mini_themis -p 'test_*.py' -v
```

The walkthrough runs nine steps:
1. Freeze a specification.
2. Rehearse on the research window.
3. Get refused when reading the holdout.
4. Consume the seal exactly once.
5. Run the candidate, 39 trading-matched placebos and a passive reference, each verified independently from its own journal.
6. Apply the verdict rule frozen beforehand.
7. Fail to reopen the holdout.
8. Fail to swap the specification.
9. Watch a single silently zeroed fee break the hash chain.

| Idea | Where |
|---|---|
| Exact bookkeeping with `Fraction`, explicit fee events | `simulate` |
| Hash-chained journal | `Journal`, `chain_ok` |
| Independent verifier recomputing cash, positions, equity | `verify` |
| One-shot, specification-bound holdout | `SealedHoldout` |
| Placebos that trade as intensely as the candidate | `matched_placebo` |
| Verdict rule fixed before the run | `verdict` |

This is a teaching model. The private THEMIS engine is far larger and is not published. It adds causal delisting handling, corporate actions, cash-limited execution, rank-sensitivity checks, failure records, a dedicated sealed worker and reproduction from disk. The prices are synthetic, and neither the candidate rule nor the verdict says anything about real markets.
