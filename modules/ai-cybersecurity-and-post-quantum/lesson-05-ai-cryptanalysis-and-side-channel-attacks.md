# Module 5: AI-Assisted Cryptanalysis, Deep-Learning Side-Channel Attacks & Constant-Time Hardening

> **Special Module:** AI Cybersecurity & Post-Quantum Cryptography | **Lesson 5 of 10** | **Estimated Time:** 60–90 min | **Tracks:** AI Cyber & PQC, Research | **Prerequisites:** [Module 4](./lesson-04-autonomous-cyber-defense-and-soc-engineering.md), [Glossary](../../guides/GLOSSARY.md)

## The Sharp Thesis

Can deep neural networks break modern AES-256 or ML-KEM mathematics just by training gradient descent over `(plaintext, ciphertext)` pairs? **No—and believing that myth reflects a fundamental misunderstanding of pseudo-randomness and diffusion.** Where machine learning *genuinely succeeds* with devastating empirical precision is **physical and microarchitectural side-channel cryptanalysis**: trained 1D-CNNs, Transformers, and MLPs routinely break protected hardware implementations—including post-quantum **ML-KEM Number Theoretic Transforms (NTT)** and masked ECC scalars—from power, electromagnetic (EM), and cache-timing leakage trajectories even under jitter, trace desynchronization, and first-order Boolean masking. Defending both classical and post-quantum implementations against AI attackers means auditing **implementation timing, hardware masking, and fault isolation**, not worrying that GPT-N will invert SHA3-256 algebraically.

## Core Mechanics & Mental Model

### 1. Why Deep Learning Fails on Black-Box Cryptographic Math (And Where It Excels)

Steelman both claims rigorously so you never mix real side-channel threats with crypto-magic:
- **Algebraic Cryptanalysis Barrier:** In well-designed ciphers (`AES-256`, `ChaCha20`), hash functions (`SHA3-256`), and hard lattice problems (`Module-LWE`), flipping 1 input bit induces an exponential avalanche: zero smooth gradients exist over output Hamming distances, and outputs appear computationally indistinguishable from uniform white noise. Even specialized neural-distinguisher research against reduced-round lightweight ciphers (such as 5–7 round Speck or Simon) relies on exploiting shallow non-random differential biases that vanish completely at full production round counts.
- **Physical Side-Channel Exploitation (`SCARE` & Profiled Attacks):** Real CPUs, smartcards, TPMs, and GPUs do not compute in mathematical Platonism—switching CMOS transistors leaks micro-amp power spikes ($\Delta I_{\text{VDD}}$), EM emissions, execution branch duration, and L1/L2 cache eviction timing correlated linearly or quadratically with secret intermediate bits (`S-box` lookups, modular reductions, NTT butterfly twists, or rejection sampling aborts!).

| Attack Surface | Target Example | Classical Statistical Tool | Why ML / Deep Learning Gives Massive Uplift |
| --- | --- | --- | --- |
| **Power / EM Trace Profiling** | Masked AES / ML-KEM NTT | Template Attack (`TA`) with fixed POI alignment | **1D-CNN / Multi-Head Attention** learns translation-invariant features directly across raw desynchronized traces ($10\times$ fewer attack traces) |
| **Higher-Order Masked Shares** | 1st/2nd-order Boolean/Arithmetic Masking | Multi-variate covariance precomputation | **MLP/ResNet layers** combine non-aligned share instants jointly without manual points-of-interest tuning |
| **Timing & Cache Microarchitecture** | KyberSlash division leaks / RSA CRT branches | Welch's $t$-test (`TVLA`) / cache flush-reload | Classifier detects noisy hyperthreading jitter & cloud co-tenant cache contention reliably |
| **Fault Injection Guidance** | EM pulse / voltage glitch timing sweep | Brute-force spatial-temporal grid search | Bayesian/RL search pinpoints exact clock cycle & coil $(x, y)$ coordinates to flip verification skips |

### 2. Profiled Deep-Learning Side-Channel Analysis (DLSCA) Lifecycle

In a profiled attack (mirroring practical evaluation labs for TPMs, hardware wallets, and accelerator roots of trust), the adversary buys an identical reference device where they control keys:

1. **Profiling Phase:** Collect $N_{\text{prof}} \approx 10^4\text{–}10^5$ power/EM traces $T_i \in \mathbb{R}^M$ under known secret keys $k$ and inputs $x_i$. Label each trace by a targeted **sensitive intermediate variable** $Z_i = f(x_i, k_{\text{sub}})$—for example, `SBox[p_i ^ k_i]`, the message-bit branch in ML-KEM poly decoding, or the Montgomery reduction bit in an NTT butterfly—mapped through a leakage model (Hamming Weight $\text{HW}(Z_i)$ or exact identity $Z_i \in \{0,\dots,255\}$).
2. **Neural Feature Extraction:** Train a compact CNN or lightweight ResNet minimizing cross-entropy over predicted label probabilities $\hat{p}(Z \mid T_i)$. Crucially, convolutional strides and pooling naturally absorb **random clock jitter and dummy-operation desynchronization** that cripple classical template attacks.
3. **Key-Recovery Phase:** Capture a tiny handful ($1\text{–}20$) of traces from the target victim device, accumulate log-likelihood scores across candidate subkey guesses $k^*$:

$$\text{Score}(k^*) = \sum_{i=1}^{N_{\text{atk}}} \log \hat{p}\!\left(f(x_i, k^*) \mid T_i^{\text{victim}}\right)$$

Even when single-trace top-1 label accuracy is merely $3\%$ (barely above uniform $1/256 \approx 0.39\%$), combining **5 to 15 traces multiplicative likelihood** pushes the true subkey guess to rank #1! Notice also how **single-trace attacks on ephemeral KEM encapsulation/decapsulation** differ from symmetric ciphers: public-key ML-KEM/ML-DSA keys must survive attackers observing just **one trace per fresh ephemeral secret**, making horizontal single-trace DLSCA over 256 coefficients inside one NTT call doubly dangerous.

### 3. Case Study: Real Side Channels in Post-Quantum Lattice Code (`KyberSlash` & NTT Leaks)

Remember why Module 7 (`ML-KEM`) and Module 5 connect tightly: even when a mathematical lattice scheme has formal IND-CCA2 proofs under Fujisaki–Okamoto (FO), **C/Rust implementations routinely reintroduce side channels**:
- **Variable-Time Division Timing (`KyberSlash`, 2023):** Several widely deployed Kyber libraries compiled coefficient compression (`round(x * 2 / q)`) using hardware division instructions whose CPU latency depended on the secret numerator! Remote attackers observing network decapsulation timing could infer secret message bits—circumventing the entire mathematical lattice hardness assumption.
- **FO Re-Encryption Comparison Abort:** Remember inside `labs/bonus_ai_cyber_pqc/sim.py`, decapsulation checks `hmac.compare_digest(ct_bytes, ct_prime_bytes)`. Using standard short-circuit `==` byte comparison leaks exact mismatch positions and opens a timing oracle right through the FO safeguard!
- **Lattice Signing Aborts (`ML-DSA` Rejection Loops):** Fiat–Shamir with Aborts retries signing when secret coefficient norms exceed threshold $\gamma_1 - \beta$; leaking loop counts or timing variance across masked rejections reveals correlations to the long-term secret vector $s_1$.

### 4. Constant-Time Engineering & AI-Augmented Cryptographic Verification

Defending against both AI timing extractors and physical profiling requires **layered deterministic hardening**:
1. **Strict Constant-Time Programming (`dudect` & Formal Checkers):** Eliminate all secret-dependent branches (`if secret_bit:`), secret-indexed array lookups (`table[secret]`, vulnerable to cache hits), and variable-cycle CPU instructions (`div`, variable shifts on older ISAs). Verify compiled machine assembly (`x86_64` / `ARMv8`), NOT just C source, because aggressive `-O3` compiler optimizations sometimes re-introduce branches!
2. **Masking & Shuffling Over Arithmetic Rings:** For physical hardware deployments exposed to EM/power capture (smartcards, HSMs, enclave TPMs), split every sensitive coefficient over modulus $q = 3329$ into arithmetic shares $x \equiv x_0 + x_1 \pmod q$ randomized per execution, forcing deep learning attackers to combine correlated multivariate noise spikes simultaneously across higher-order moments.
3. **LLM-Assisted Crypto Constant-Time Auditing:** Turn AI offense into defense (Module 4): build automated white-box audit pipelines pairing LLM semantic taint identification (`secret key variables -> division/branch sinks`) with dynamic timing leakage tools (`dudect` Welch $t$-test & Binsec/Rel symbolic verification) across every cryptographic library upgrade.

## Frontier & Futuristic Horizon (2026–2035)

- **Foundation Models for Hardware Trace Transferability:** Rather than profiling each target silicon chip individually, pre-trained cross-device trace encoders transfer physical side-channel leakage signatures from evaluation kits directly onto unknown commercial microcontroller/ASIC boards with minimal target calibration shots.
- **Compiler-Verified Constant-Time Intermediate Representations (`Jasmin` / `CryptOpt`):** High-assurance cryptography shifts from manual C bit-twiddling toward formally verified assembly generators proving constant-time non-interference **on emitted binaries** for ML-KEM, ML-DSA, and hybrid TLS primitives.
- **Encrypted Silicon Execution Without EM Leakage:** Hardware security co-processors supporting AI clusters integrate dual-rail asynchronous logic and active EM noise shields so physical probe attacks against on-chip model decryption keys fail at the sensor layer.

## Actionable Drill (45 Minutes)

**Goal:** Audit a sensitive ML-KEM decryption/FO routine for non-constant-time primitives and understand why single-bit statistical leakage collapses key confidentiality.

1. **Trace Secret Taint Paths (15 min):**
   - Inspect [`lwe_decaps` and `_pke_decrypt` inside `labs/bonus_ai_cyber_pqc/sim.py`](../../labs/bonus_ai_cyber_pqc/sim.py). Identify every line touching secret key `kp.s`, decrypted seed `m_prime`, or rejection secret `kp.z`.
   - Spot why standard Python `==` comparison on byte strings fails timing safety compared against `hmac.compare_digest`, and explain why branching on `if valid:` only AFTER both hashes/branches compute prevents response-latency correlation (or better yet, using constant-time conditional masking over fixed-length buffers in compiled C).
2. **Contrast Welch's $t$-test (`TVLA`) vs. Profiled Classifier Leakage (15 min):**
   - Suppose a masked NTT implementation passes a 10,000-trace fixed-vs-random Welch's $t$-test when traces suffer $\pm 4$ cycles of random clock jitter. Explain specifically why trace misalignment zeroes out mean trace differences in a naive pointwise $t$-test while a 1D-CNN with `conv1d + maxpool` recovers the subkey across the exact same trace batch.
3. **Design a Cryptographic CI Gate (15 min):**
   - Write a 4-stage CI verification gate for an open-source C/Rust post-quantum library covering: (a) source-level Valgrind/MSAN taint checking marking secrets as uninitialized, (b) `dudect` continuous runtime timing check ($|t| < 4.5$ over $10^6$ inputs), (c) disassembly inspection banning `div`/`idiv` in secret-tainted functions, and (d) compiler flag pinning (`-fno-if-conversion` verification).

**Acceptance Criteria:** You cleanly separate black-box cipher robustness from side-channel vulnerabilities and enforce binary-level constant-time invariants rather than high-level source intuition.

## Research Taste & Open Problems

**Open Problem 1 (Automated Post-Quantum Side-Channel Audit Scaffolds):** Can LLM agents coupled with symbolic binary analysis (`angr` / `Binsec`) discover novel timing bugs equivalent to `KyberSlash` automatically across messy multi-language wrappers (Python C-extensions, Go assembly, WebAssembly crypto bundles)?

**Open Problem 2 (Minimum Overhead Masking Thresholds Against High-Capacity DL Profilers):** First-order masking already multiplies ML-KEM latency by $2\times\text{–}3\times$, while high-capacity neural profilers recover secrets across weak random masks whenever hardware trace SNR is moderate. What tight theoretical lower bounds link hardware noise entropy, trace budget, and required masking order $d$?

**Cargo-Cult Trap to Avoid:** Claiming `"Our implementation is post-quantum safe because we switched to ML-KEM-1024"` while compiling C/Python code with non-constant-time integer division, short-circuit equality checks, and unsanitized cache lookups.

**1-Week Minimal Experiment:** Generate a synthetic simulated Hamming-Weight side-channel dataset in pure Python/NumPy (`5,000` traces of length 64 containing random subkey XOR + S-box lookup leakage plus random $\pm 3$-index Gaussian trace jitter + Gaussian noise). Measure how a simple linear point-wise correlation attack fails under jitter while a tiny sliding-window detector recovers the secret key cleanly.

## Primary Reading & Artifacts

- **Picek et al. (2023)**, *SoK: Deep Learning-Based Physical Side-Channel Analysis* (`ACM Computing Surveys`) — Authoritative survey of CNN, MLP, and trace desynchronization breakthroughs in profiled cryptanalysis.
- **Bernstein, Chou, et al. (`KyberSlash`, 2023)**, *Demystifying Timing Vulnerabilities in NIST PQC Reference Implementations* — Exact demonstration of secret-dependent division instructions inside deployed lattice code.
- **Barthe et al. / Almeida et al. (`Jasmin` / `Ct-verif`)**, *Formal Constant-Time Verification of Cryptographic Primitives*.
- **Next Module:** [Module 6: Quantum Threat Models for AI Systems — Shor, Grover, Mosca's Theorem & Harvest-Now-Decrypt-Later →](./lesson-06-quantum-threat-models-shor-grover-hndl.md)

[← Module 4](./lesson-04-autonomous-cyber-defense-and-soc-engineering.md) | [Module Overview](./README.md) | [Module 6 →](./lesson-06-quantum-threat-models-shor-grover-hndl.md)
