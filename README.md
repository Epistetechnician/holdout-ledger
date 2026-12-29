# Holdout Ledger

[![CI](https://github.com/Epistetechnician/holdout-ledger/actions/workflows/ci.yml/badge.svg)](https://github.com/Epistetechnician/holdout-ledger/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE) ![Formal: Lean 4](https://img.shields.io/badge/formal-Lean%204%20(Level%201)-blueviolet.svg)

**Pricing holdout evidence in bits for sealed-holdout self-improvement.**

A self-improvement loop repeatedly asks a sealed holdout, *"Did that change help?"* Every verdict leaks holdout information into future proposals, causing reported holdout gain to drift above true generalization gain. Holdout Ledger maintains a hash-chained **ledger** billing both the verdict bits released and the description length of what shipped, certifying generalization gain via the cheaper of the two routes — with a **core fallback** that certifies the compressible part after stripping incompressible patches.

- **Pre-registration:** [PREREG.md](PREREG.md) (frozen at commit in [`results/PREREG_COMMIT`](results/PREREG_COMMIT) prior to the 200 confirmatory seeds)
- **Write-up:** [PAPER.md](PAPER.md)
- **Confirmatory Results:** [results/RESULTS.md](results/RESULTS.md) — **59,200 runs, 9/9 hypotheses pass**
- **Replication Guide:** [REPLICATION.md](REPLICATION.md)

> Read [What this does not show](#what-this-does-not-show) before citing.

---

## Headline Results

Early regime (`n = 20,000` holdout examples, `1,024` queries, one-bit gate):

| Proposer | Admitted Gain | True Gain (Reserve) | Usual 95% Wald Bound | Ledger Bound |
| --- | --- | --- | --- | --- |
| **Pool swaps (honest)** | `0.229` | `0.229` | `0.223` *(valid, 3% violation)* | **`0.098`** |
| **Patch (holdout fitting)** | `0.037` | `0.006` | `0.033` ***(wrong in 100% of runs)*** | **`-0.002`** *(no claim)* |
| **Mixed** | `0.217` | `0.211` | `0.211` ***(wrong in 54% of runs)*** | **`0.112`** |

### Key Confirmatory Outcomes

- **Zero certificate violations:** `0` violations across `59,200` runs (one-sided 95% upper bound `0.0001`).
- **Unbilled baseline fails under attack:** The same radius with zero bits billed was wrong in `100%` of attacked runs in every cell tested.
- **Complexity-priced online gate (`mdl`):** Admitted zero patches while retaining `94%` of true gain; certified gain rose from `0.098` to `0.152`.
- **Batched verdicts:** Batching `64` candidates per verdict kept `98.6%` of true gain using `96` bits instead of `1,024`; certified gain rose to `0.166`.
- **Honest late-regime limit:** When 15 ensemble members are already tuned (true gain `~0.001`), nothing is certifiable at `n` up to `100,000`.

Figures live in [`results/figures/`](results/figures/). Raw confirmatory runs are archived at [`results/confirmatory.jsonl.gz`](results/confirmatory.jsonl.gz) (sha256 of the uncompressed file `39401832...b3bc`).

---

## What Is New, and What Is Not

- **Not new:** Adaptive overfitting and its statistical remedies (Dwork et al. 2015; Blum & Hardt 2015; Zrnic & Hardt 2019), and the observation that agents given one bit per query lose little (Bertran & Roth 2026).
- **New here, as tested:** A hash-chained ledger certificate charging $\min(\text{verdict bits}, \text{output description length})$ with a *core fallback* that strips incompressible patches; measured separation of honest progress vs. holdout fitting by billed bits; a complexity-priced online gate (`mdl`); and measurement of how little of the worst-case budget natural proposers consume.

### Where the Certificate's Strength Comes From

At `1,024` one-bit queries, the information route alone is vacuous (`-0.038`). Essentially all certified gain in this grid comes from the description-length route: the final honest system is a handful of pool swaps (~100 bits). The result is primarily a compression argument, and the ledger's role is to make billing auditable and fall back to the compressible core when a patch is present. The information route dominates when descriptions are long and queries are few, a regime this grid barely probes.

---

## What This Does Not Show

- **Single tabular domain:** Tested on Covertype (class 1 vs. 2) with tabular models, not an LLM agent.
- **Stylised attacker:** The attacker performs random low-margin flips; no adaptive adversary was built specifically against the `mdl` gate. The union bound — not the gate — protects certificate validity.
- **Hypothesis scope:** H1–H3 are implementation sanity checks, and thresholds were calibrated after a pilot (disclosed in [PREREG.md](PREREG.md)); H4, H5, H8, and H9 carry the empirical content.
- **Distribution match:** The reserve split shares the holdout's distribution.
- **Formal evidence ceiling (Level 1):** [`formal/HoldoutLedger.lean`](formal/HoldoutLedger.lean) checks the counting union bounds and certificate monotonicity in core Lean 4 (standard axioms only), assuming the concentration inequality as a hypothesis and without formally verifying the Python implementation.

---

## Verification & Replication

Three verification tiers are documented in [REPLICATION.md](REPLICATION.md):

### 1. Fast integrity & health gate (seconds)

```bash
pip install -r requirements-dev.txt
./scripts/check
```

`./scripts/check` runs `ruff check`, `ruff format --check`, and `pytest -q` (verifying ledger bit-binding, hash chains, bounds, and the SHA-256 of `results/confirmatory.jsonl.gz`).

### 2. Re-analyze committed confirmatory runs (minutes)

```bash
gunzip -k results/confirmatory.jsonl.gz
python -m hl.analyze results/confirmatory.jsonl /tmp/hl-out
```

Compare `/tmp/hl-out/RESULTS.md` against [`results/RESULTS.md`](results/RESULTS.md).

### 3. Full confirmatory rerun & Lean proof check (~110 min on 13 cores)

```bash
python -m hl.pool && python -m hl.prepare                                    # builds data/ (~1 min)
python -m hl.experiment confirmatory 1000 1200 results/confirmatory.jsonl    # ~110 min on 13 cores
python -m hl.analyze results/confirmatory.jsonl results/
lean formal/HoldoutLedger.lean
```

---

## Repository Layout

| Path | Description |
| --- | --- |
| [`hl/`](hl/) | Core ledger, bit-billing bounds, pool/proposer harness, experiment runner, and analyzer |
| [`formal/HoldoutLedger.lean`](formal/HoldoutLedger.lean) | Core Lean 4 proofs of counting union bounds and certificate monotonicity |
| [`tests/`](tests/) | Unit, property, and artifact-integrity test suite |
| [`scripts/check`](scripts/check) | Single CI and local health gate (`ruff` + `pytest`) |
| [`PREREG.md`](PREREG.md) | Pre-registered protocol, hypotheses, and pilot disclosures |
| [`PAPER.md`](PAPER.md) | Research write-up with numbers recomputed from confirmatory runs |
| [`REPLICATION.md`](REPLICATION.md) | Step-by-step tiered replication instructions |
| [`results/`](results/) | `RESULTS.md`, `PREREG_COMMIT`, `figures/`, and `confirmatory.jsonl.gz` |

---

## Next Experiment

Replace scripted proposers with an LLM agent observing only holdout verdicts — including an adversarial agent explicitly instructed to defeat the `mdl` gate — on a second dataset with budgets and thresholds pre-registered in advance.

## License

[MIT](LICENSE)
