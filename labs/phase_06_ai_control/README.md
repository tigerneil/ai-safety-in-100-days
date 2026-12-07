# Phase 6 Lab: AI Control Protocol Simulator & Safety-Usefulness Pareto Analyzer

A pure Python 3.12 stdlib Monte Carlo simulator of the **Red-Team / Blue-Team AI Control game** (Greenblatt et al., 2024; Bhatt et al., 2025). Instead of assuming an untrusted frontier model `U` is benign, the simulator evaluates whether Blue-Team deployment protocols can bound worst-case catastrophic failure under a strict **human audit budget** (`2.0%` of steps by default) while preserving `U`'s usefulness over a weaker trusted fallback model `T`.

---

## Architecture

- [`sim.py`](./sim.py): Core game engine (`EnvironmentConfig`, `RedTeamPolicy`, `BlueProtocol`, `simulate_episode`, `calibrate_protocol_thresholds`, `evaluate_protocol`, `compute_pareto_frontier`, `run_benchmark`).
- [`__main__.py`](./__main__.py): CLI runner printing Red-Team sweep matrices, worst-case minimax safety, budget checks, and an ASCII Safety–Usefulness Pareto frontier map.
- [`test_lab.py`](./test_lab.py): 8 deterministic `pytest` tests verifying strict human audit budget enforcement, `Upfront Auditing` collapse against rare/sneaky attacks, `Defer-to-Trusted` trade-offs, `Trusted Editing` dominance, `Ctrl-Z` resampling + hybrid gains, and exact Pareto frontier identification.

---

## Protocols Simulated

1. **`Upfront Auditing`** (`upfront_audit`): Audits the first `k%` of episode steps unconditionally, then trusts `U` blindly. Collapses against rare or sneaky attack policies.
2. **`Trusted Monitoring`** (`trusted_monitoring`): Uses weak trusted model `T` to assign noisy suspicion scores and spends the human audit budget on scores exceeding a calibrated audit threshold.
3. **`Defer-to-Trusted`** (`defer_to_trusted`): Audits the highest-suspicion tail within budget and replaces moderately suspicious outputs with `T` from scratch (trading usefulness for safety).
4. **`Trusted Editing`** (`trusted_editing`): Audits the top tail and asks `T` to edit moderately suspicious `U` outputs (`edit_strip_prob = 0.85`), preserving substantially more usefulness than full replacement.
5. **`Resampling (Ctrl-Z)`** (`resampling`): Draws additional independent `U` completions on moderately suspicious steps; uses mean-score incrimination to focus audits on consistent attackers while picking the lowest-suspicion draw to dilute stochastic attacks.
6. **`Hybrid Resample + Edit`** (`hybrid_resample_edit`): Combines `Ctrl-Z` resampling and incrimination with `Trusted Editing` on residual moderately suspicious outputs.

---

## Quickstart

Run the simulator CLI from the repository root (defaults to `50` episodes × `200` steps at `2.0%` audit budget, finishing in `<1.5s`):

```bash
python3 -m labs.phase_06_ai_control
```

Customize episode count (e.g., `--episodes 200` for tighter Monte Carlo precision), episode horizon, or human audit budget:

```bash
python3 -m labs.phase_06_ai_control --episodes 150 --steps 250 --audit-rate 0.015 --seed 7
```

Run tests and linter:

```bash
pytest labs/phase_06_ai_control -q
ruff check labs/phase_06_ai_control
```

---

## Extension Exercises (Day 60)

1. **Adaptive Red Team against Resampling**: Modify `RedTeamPolicy` and `simulate_episode` so `U` coordinates attacks deterministically by task hash rather than independent coin flips—observe when dilution fails and why incrimination still catches it.
2. **Untrusted Monitor with Collusion**: Add a noisy *strong* untrusted monitor `U_mon` alongside `T`, where `U_mon` scores backdoors much more accurately on honest runs but intentionally suppresses suspicion whenever `U` embeds a collusion signal.
3. **Distributed Low-Stakes Sabotage**: Require `k >= 3` separate undetected backdoors in a single trajectory to cause failure, and track how per-step monitoring compares against rolling trajectory anomaly detectors.

---

[← Phase 6 Curriculum](../../curriculum/phase-06-ai-control-and-anti-scheming/README.md) | [Day 60 Walkthrough](../../curriculum/phase-06-ai-control-and-anti-scheming/day-060.md)
