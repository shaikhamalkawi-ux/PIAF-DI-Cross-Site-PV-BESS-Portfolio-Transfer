# PIAF-DI Paper B V28 Controlled Reproducibility Archive

## Scientific purpose

V28 adds exactly one result-affecting analysis to the V27 scientific baseline: the target-local compression-floor / transfer-selection-excess decomposition is evaluated on both pre-existing relative candidate lattices, 3x3 and 5x5. No new data family, candidate quantile, dispatch rule, loss metric, source-admission rule, or outcome-driven portfolio retuning is introduced.

## One-command reproduction

Run from this directory:

```bash
python run_all.py
```

Expected terminal line:

```text
V28_CLEAN_REPRODUCTION: PASS
```

The command:

1. reproduces the locked V27 all-budget outputs;
2. verifies 507 dense-grid target-budget oracles with an independent binary MILP implementation;
3. reproduces the V28 cross-resolution tables;
4. independently enumerates all 342 evaluable coarse-grid target-budget oracles;
5. regenerates the two V28 main figures.

## Evidence status

- Development portfolios by budget: frozen before the first Norway external replay.
- Norway: prospectively frozen external family.
- Boulder source admission and original k=4 replay: prospectively controlled external boundary.
- Boulder all-k decomposition: retrospective, non-retuned follow-up.
- 3x3-versus-5x5 comparison: retrospective targeted robustness test.

## Claim boundary

The target-local oracle is an ex-post evaluation benchmark within the tested finite candidate representation. It is not a prospective predictor of the number of candidates required at an unseen site. Numerical losses and descriptive candidate-budget read-offs are resolution-conditioned.

## Data boundary

The archive contains code, protocol/deviation records, source identities and hashes, derived candidate responses, Pareto requirements, target-level decomposition tables, figure data, and QA. Raw Norway and Boulder source binaries are not redistributed; acquisition and exact-identity requirements are documented.
