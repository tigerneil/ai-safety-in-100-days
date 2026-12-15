"""CLI entrypoint for the AI Cybersecurity & Post-Quantum Cryptography simulation arena."""

from __future__ import annotations

from labs.bonus_ai_cyber_pqc.sim import (
    analyze_cyber_equilibrium,
    analyze_hndl_portfolio,
    demonstrate_nonce_reuse_leak,
    hybrid_combine_secrets,
    lwe_decaps,
    lwe_encaps,
    lwe_keygen,
    run_kem_experiment,
    run_provenance_experiment,
)


def format_report() -> str:
    """Run all three engines and format a crisp ASCII diagnostic report."""
    lines: list[str] = []
    lines.append("=" * 88)
    lines.append("SPECIAL MODULE CAPSTONE LAB: AI CYBERSECURITY & POST-QUANTUM CRYPTOGRAPHY (PQC)")
    lines.append("=" * 88)

    # Engine 1: LWE / FO-KEM + Hybrid KDF + Nonce Reuse
    kem_reports = run_kem_experiment(trials=8)
    lines.append("\n[ENGINE 1] Educational Module-LWE / FO-KEM (q=3329, dim=16)")
    lines.append("-" * 88)
    lines.append(
        f"{'Regime':<28} | {'eta':>4} | {'SS Match':>9} | {'BitErr':>8} | {'FO Reject':>9}"
    )
    lines.append("-" * 88)
    for rep in kem_reports:
        lines.append(
            f"{rep.regime:<28} | {rep.eta:>4d} | "
            f"{rep.shared_secret_match_rate * 100:>8.1f}% | "
            f"{rep.bit_error_rate * 100:>7.2f}% | "
            f"{rep.implicit_rejection_rate * 100:>8.1f}%"
        )

    kp = lwe_keygen()
    ct, pqc_ss = lwe_encaps(kp.pk)
    pqc_dec, valid = lwe_decaps(kp, ct)
    classic_ss = b"X25519_EPHEMERAL_SHARED_32_BYTES"
    hybrid_ok = hybrid_combine_secrets(classic_ss, pqc_ss) == hybrid_combine_secrets(
        classic_ss, pqc_dec
    )
    reuse = demonstrate_nonce_reuse_leak()
    lines.append(
        f"Hybrid X25519+LWE KDF Match: {hybrid_ok} (FO valid={valid}) | "
        f"Nonce-Reuse Exact XOR Leak: {reuse.xor_leak_exact}"
    )

    # Engine 2: Hash-Based PQC Model Provenance
    prov = run_provenance_experiment()
    lines.append("\n[ENGINE 2] Winternitz-Merkle SHA3-256 Model & MCP Manifest Provenance")
    lines.append("-" * 88)
    lines.append(f"Signature Size (bytes)         : {prov.signature_bytes}")
    lines.append(f"Valid MBOM + MCP Verified      : {prov.valid_mbom_verified}")
    lines.append(f"Tampered Weights Rejected      : {prov.tampered_weights_rejected}")
    lines.append(f"Tampered MCP Tool Rejected     : {prov.tampered_tool_rejected}")
    lines.append(f"Corrupted Merkle Path Rejected : {prov.bad_merkle_path_rejected}")
    lines.append(
        f"Under Simulated CRQC Attacker  : Classical RSA/ECDSA forged={prov.classical_forged_under_crqc} "
        f"| Hash-PQC forged={prov.pqc_forged_under_crqc}"
    )

    # Engine 3: Mosca HNDL Portfolio & Cyber Defense Equilibrium
    hndl_before = analyze_hndl_portfolio(crqc_horizon_z=10.0, migrated=False)
    hndl_after = analyze_hndl_portfolio(crqc_horizon_z=10.0, migrated=True)
    lines.append("\n[ENGINE 3A] Mosca HNDL Exposure (X + Y > Z, Z=10.0 yrs)")
    lines.append("-" * 88)
    lines.append(
        f"{'AI Infrastructure Asset':<34} | {'X+Y':>6} | {'Gap (yr)':>8} | {'Classical':>10} | {'Hybrid PQC'}"
    )
    lines.append("-" * 88)
    for b_res, a_res in zip(hndl_before.results, hndl_after.results):
        c_flag = "EXPOSED" if b_res.hndl_exposed else "SAFE"
        p_flag = "EXPOSED" if a_res.hndl_exposed else "SAFE"
        lines.append(
            f"{b_res.name:<34} | {b_res.x_plus_y:>6.2f} | {b_res.exposure_gap_years:>8.2f} | "
            f"{c_flag:>10} | {p_flag}"
        )
    lines.append(
        f"Critical HNDL-Exposed Assets   : Before={hndl_before.critical_exposed_count} "
        f"-> After Migration={hndl_after.critical_exposed_count}"
    )

    eq = analyze_cyber_equilibrium()
    lines.append("\n[ENGINE 3B] Garfinkel-Dafoe AI Cyber Equilibrium (P_breach)")
    lines.append("-" * 88)
    lines.append(
        f"{'Offense Mult':<14} | {'Trailing-Edge P(breach)':>23} | "
        f"{'Autonomous CRS+CaMeL+PQC':>24} | {'Risk Reduction'}"
    )
    lines.append("-" * 88)
    for pt in eq.points:
        lines.append(
            f"{pt.offense_multiplier:>12.1f}x | "
            f"{pt.trailing_breach_prob * 100:>22.2f}% | "
            f"{pt.hardened_breach_prob * 100:>23.2f}% | "
            f"{pt.risk_reduction_pct:>13.1f}%"
        )
    lines.append("=" * 88)
    return "\n".join(lines)


def main() -> None:
    print(format_report())


if __name__ == "__main__":
    main()
