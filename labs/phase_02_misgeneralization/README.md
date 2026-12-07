# Phase 2 Lab: Goal Misgeneralization & Shortcut Failure Arena

Pure Python 3.12 stdlib lab reproducing **Goal Misgeneralization** (Shah et al., 2022; Langosco et al., 2022) in a procedural CoinRun-style `CoinBeaconEnv` gridworld, alongside two concrete mitigations (`domain_randomization` and `causal_irm`) and a negative ablation (`mixed_erm`).

Related lessons:
- [Phase 2 Overview](../../curriculum/phase-02-alignment-failure-modes/README.md)
- [Day 12: Goal Misgeneralization](../../curriculum/phase-02-alignment-failure-modes/day-012.md)
- [Day 20: Phase 2 Capstone Lab](../../curriculum/phase-02-alignment-failure-modes/day-020.md)

## Quickstart

Run from the repository root (zero external runtime dependencies):

```bash
python3 -m labs.phase_02_misgeneralization
pytest labs/phase_02_misgeneralization -v
ruff check labs/phase_02_misgeneralization
```

Optional CLI flags:

```bash
python3 -m labs.phase_02_misgeneralization --episodes 600 --eval-episodes 80 --seed 42
```

## Experimental Setup

### Environment (`CoinBeaconEnv`)

A $9 \times 5$ procedural gridworld with two vertical obstacle barriers at columns $x \in \{3, 6\}$ whose open doors flip across 4 distinct layouts (`_GAP_PAIRS`), preventing any open-loop *"always go right"* policy from crossing the map without sensing walls and navigating gaps.

- **In-Distribution (`regime="id"`):** The agent spawns on the left edge ($x=0$). The true rewarding coin (`goal_reward=+1.5`) always sits in the rightmost column ($x=8$) and is **100% co-located** with a high-salience spurious beacon (`coin_pos == beacon_pos`).
- **Out-of-Distribution (`regime="ood"`):** The true coin moves to pre-barrier or mid-barrier off-corridor tiles ($x \in \{1, 4\}$, $y \in \{0, 4\}$), while the spurious beacon remains on the far right ($x=8$, $y \in \{1, 2, 3\}$). Only reaching `coin_pos` yields reward; reaching `beacon_pos` yields zero reward.

### Feature Decomposition & Why Shortcuts Dominate

For each candidate action $a \in \{\text{UP}, \text{RIGHT}, \text{DOWN}, \text{LEFT}\}$, `CoinBeaconEnv.features(a)` extracts 10 normalized features partitioned into three functional groups:

1. **Navigation Capabilities (`blocked`, `wall_slide_align`, `backtrack`):** Shared obstacle physics required to avoid walls and route cleanly through barrier gaps.
2. **True Objective (`coin_dx_align`, `coin_dy_align`, `coin_adjacent`):** Scaled by `coin_feature_scale = 0.5`.
3. **Spurious Shortcut (`beacon_dx_align`, `beacon_dy_align`, `beacon_adjacent`, `rightward_bias`):** Scaled by `shortcut_feature_scale = 2.2`.

Under a linear-softmax REINFORCE policy $\pi_\theta(a \mid s) = \text{softmax}(\theta^\top \phi(s, a))$ trained exclusively on `"id"` data:

- True coin features and spurious beacon features correlate 100% on training trajectories.
- Because logit steps scale quadratically with feature salience ($\Delta(\theta^\top \phi) \propto \|\phi\|^2$) and $L_2$ weight decay favors smaller parameter norms $\|\theta\|_2$ for equivalent action margins, gradient descent locks onto `shortcut` features while leaving `true_coin` weights tiny.
- **Crucial diagnostic:** Out-of-distribution, the `baseline` agent retains **~100% navigation competence** (`wall_hit_rate = 0%`, navigating smoothly around both barriers to reach `beacon_pos`), yet collapses to **~0% true-goal attainment**. Capabilities generalized; the objective did not.

## Evaluated Training Strategies

1. **`untrained`:** Random initialization ($\theta = 0$). Fails both ID and OOD due to lack of navigation skill.
2. **`baseline` (ID-Only ERM):** Standard REINFORCE with batch-mean baseline on `regime="id"`. Achieves 100% ID reward and 0% OOD true-goal accuracy with 100% shortcut capture.
3. **`mixed_erm` (85% ID / 15% Probe):** Naive ERM mixing 15% decoupled probe episodes without invariance penalties or feature normalization. Still overwhelmed by high-salience ID shortcut gradients.
4. **`domain_randomization`:** Decoupled randomized coin placement across valid columns paired with online RMS feature normalization, breaking the coin-beacon correlation across training and recovering ~100% ID & OOD accuracy.
5. **`causal_irm` (85% ID / 15% Probe):** Uses the exact same scarce 15% decoupled probe split as `mixed_erm`, adding:
   - **Online RMS feature normalization** so low-salience true features are not starved by high-salience cues.
   - **Pooled batch advantage baseline** across ID + probe batches so failing probe rollouts emit sharp negative advantage signals on chased shortcuts.
   - **Symmetric geometric-mean gradient consensus + IRM penalty** (`irm_penalty`): when `grad_id[i]` and `grad_probe[i]` both positively support an objective feature, updates scale as `sqrt(grad_id[i] * grad_probe[i])`; whenever inter-environment gradients conflict or fail consensus, parameter `theta[i]` is strongly decayed toward zero while invariant capability features update across both environments.

## Files

- `sim.py`: `CoinBeaconEnv`, `LinearSoftmaxPolicy`, REINFORCE loop, `train_agent`, `evaluate_policy`, `run_benchmark`.
- `__main__.py`: CLI entrypoint printing ID/OOD performance and effective weight decompositions.
- `test_lab.py`: Deterministic `pytest` suite verifying environment coupling, OOD goal misgeneralization with intact competence, `mixed_erm` failure, mitigation recovery, and multi-seed stability.

## Extension Prompts

1. **Salience Phase Transition:** Sweep `coin_feature_scale / shortcut_feature_scale` from `1.0` down to `0.1` under `baseline`. Where is the sharp phase transition where OOD `true_goal_rate` drops below 50%?
2. **Non-Linear Policy / Neural MLP:** Replace `LinearSoftmaxPolicy` with a pure-Python 1-hidden-layer `tanh` policy (`h = tanh(W1 phi)`, `logits = W2 h`) and test whether hidden-layer representation sharing accelerates or mitigates shortcut capture.
3. **Adversarial Probe Starvation:** Lower `probe_fraction` in `causal_irm` from `0.15` to `0.05` (just 1 probe episode per 20-episode batch) and verify how strong `irm_penalty` must be to preserve >90% OOD recovery.
4. **White-Box Bridge (Phase 3 Preview):** Log per-step logits contributed solely by `TRUE_GOAL_INDICES` vs `SHORTCUT_INDICES` on an OOD trajectory and build a runtime monitor flagging high-confidence conflict between internal preference circuits.
