# Phase 3 Lab: Superposition, Sparse Dictionary & Activation Patching

Pure Python 3.12 stdlib lab implementing the three core mechanistic interpretability primitives from Phase 3 ([Phase 3 Overview](../../curriculum/phase-03-mechanistic-interpretability/README.md) | [Day 30 Capstone](../../curriculum/phase-03-mechanistic-interpretability/day-030.md)).

## Architecture

- [`sim.py`](./sim.py):
  1. **Toy Model of Superposition (`train_toy_superposition`)**: Trains $\hat{x} = \text{ReLU}(W^T W x + b)$ with analytic gradients and Adam in pure Python. Demonstrates the phase transition from dense interference to sparse superposition ($6 \to 3$ antipodal octahedron and $5 \to 2$ regular pentagon).
  2. **Sparse Autoencoder / Dictionary Learning (`train_sparse_dictionary`)**: Trains both **L1** and **Top-K** sparse autoencoders directly on the superposed bottleneck activations $h = W x$, comparing recovered ground-truth feature cosine similarity against raw polysemantic bottleneck neurons while measuring active $L_0$, dead latents, and unexplained variance ("dark matter" / FVU).
  3. **2-Layer Residual-Stream Circuit & Patching (`ResidualStreamCircuit`, `run_activation_patching_demo`, `run_two_hop_path_patching_demo`)**: Deterministic 2-layer transformer residual stream (`head_0a`, `head_0b`, `mlp_0`, `head_1a`) computing normalized logit-difference restoration under component activation patching and edge-level path patching.
- [`__main__.py`](./__main__.py): Runs all three coupled demos in `< 2s` and prints structured summary tables.
- [`test_lab.py`](./test_lab.py): 12 deterministic tests (gradient verification via finite differences, sparse-vs-dense geometry, 2D pentagon geometry, L1 & Top-K SAE recovery vs. raw neurons, dark-matter FVU tradeoff, parametrized single-component causal localization across all 4 components, and 2-hop path patching).

## Running the Lab

From the repository root:

```bash
python3 -m labs.phase_03_mech_interp
pytest labs/phase_03_mech_interp -q
ruff check labs/phase_03_mech_interp
```

## Suggested Hacking Extensions

1. **Non-uniform feature importance:** Pass decaying `importance=[0.7**i for i in range(6)]` into `train_toy_superposition` and observe which low-importance features collapse or enter superposition first.
2. **SAE Dark Matter & Shrinkage:** Sweep `l1_coef` from `0.01` to `0.50` in `train_sparse_dictionary(..., mode="l1")` and plot `mean_l0` vs. `fvu` to measure L1 feature shrinkage.
3. **Corrupting the Intermediate Path:** Modify `run_two_hop_path_patching_demo` so `head_0a` splits its signal between `head_1a` and the direct residual skip connection, and verify how path patching quantifies each pathway's fractional contribution.
