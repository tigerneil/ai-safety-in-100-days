"""Deterministic tests for the AI Cybersecurity & Post-Quantum Cryptography bonus lab."""

from __future__ import annotations

import dataclasses

from labs.bonus_ai_cyber_pqc import (
    LWEParams,
    PQSignature,
    analyze_cyber_equilibrium,
    analyze_hndl_portfolio,
    demonstrate_nonce_reuse_leak,
    hybrid_combine_secrets,
    lwe_decaps,
    lwe_encaps,
    lwe_keygen,
    pq_keygen,
    pq_sign,
    pq_verify,
    run_kem_experiment,
    run_provenance_experiment,
)
from labs.bonus_ai_cyber_pqc.__main__ import format_report


def test_lwe_honest_encaps_decaps_roundtrip() -> None:
    kp = lwe_keygen(LWEParams(q=3329, dim=16, eta=2), seed=b"UNIT_TEST_LWE_KEY_01")
    msg = b"0123456789ABCDEF"
    ct, ss_enc = lwe_encaps(kp.pk, msg_seed=msg)
    ss_dec, valid = lwe_decaps(kp, ct)
    assert valid is True
    assert ss_dec == ss_enc
    assert len(ss_enc) == 32


def test_lwe_fo_implicit_rejection_on_tamper() -> None:
    kp = lwe_keygen(LWEParams(q=3329, dim=16, eta=2), seed=b"UNIT_TEST_LWE_KEY_02")
    ct, ss_enc = lwe_encaps(kp.pk, msg_seed=b"SECRET_SEED_DATA")
    tampered_v = list(ct.v_vals)
    tampered_v[0] = (tampered_v[0] + 19) % 3329
    tampered_ct = dataclasses.replace(ct, v_vals=tuple(tampered_v))

    ss_reject_1, valid = lwe_decaps(kp, tampered_ct)
    ss_reject_2, valid_2 = lwe_decaps(kp, tampered_ct)
    assert valid is False
    assert valid_2 is False
    assert ss_reject_1 != ss_enc
    # Implicit rejection must still be deterministic per ciphertext
    assert ss_reject_1 == ss_reject_2


def test_lwe_regimes_honest_cca2_and_overnoise() -> None:
    reports = {r.regime: r for r in run_kem_experiment(trials=8)}
    honest = reports["honest_calibrated"]
    tampered = reports["tampered_cca2_attack"]
    noisy = reports["over_noisy_uncalibrated"]

    assert honest.shared_secret_match_rate == 1.0
    assert honest.bit_error_rate == 0.0
    assert honest.implicit_rejection_rate == 0.0

    assert tampered.shared_secret_match_rate == 0.0
    assert tampered.implicit_rejection_rate == 1.0

    assert noisy.bit_error_rate > 0.01
    assert noisy.shared_secret_match_rate < 0.25


def test_lwe_nonce_reuse_leaks_exact_xor() -> None:
    leak = demonstrate_nonce_reuse_leak()
    assert leak.xor_leak_exact is True
    assert leak.recovered_xor == leak.expected_xor
    assert leak.recovered_xor != b"\x00" * 16


def test_hybrid_kdf_survives_single_component_compromise() -> None:
    classic_real = b"REAL_X25519_32BYTE_SHARED_SECRET"
    pqc_real = b"REAL_MLKEM768_32BYTE_SHARED_KEY_"
    mixed = hybrid_combine_secrets(classic_real, pqc_real)

    # Shor breaks classic_real -> adversary replaces or knows classic_real, not pqc_real
    classic_broken = b"KNOWN_CLASSICAL_SECRET_BY_SHOR!!"
    assert hybrid_combine_secrets(classic_broken, pqc_real) != mixed

    # Conversely, if pqc_real is hypothetically broken, honest classic_real still isolates key
    pqc_broken = b"BROKEN_PQC_HYPOTHETICAL_KEY_0000"
    assert hybrid_combine_secrets(classic_real, pqc_broken) != mixed


def test_pqc_merkle_sign_and_verify_multiple_leaves() -> None:
    kp = pq_keygen(seed=b"TEST_MERKLE_SEED_2026")
    doc0 = b'{"manifest":"v1","tool":"read_repo"}'
    doc1 = b'{"manifest":"v2","tool":"run_pytest"}'
    sig0 = pq_sign(kp, doc0, leaf_idx=0)
    sig3 = pq_sign(kp, doc1, leaf_idx=3)

    assert pq_verify(kp.root_pk, doc0, sig0) is True
    assert pq_verify(kp.root_pk, doc1, sig3) is True
    assert pq_verify(kp.root_pk, doc1, sig0) is False


def test_pqc_provenance_tamper_and_crqc_resistance() -> None:
    rep = run_provenance_experiment()
    assert rep.valid_mbom_verified is True
    assert rep.tampered_weights_rejected is True
    assert rep.tampered_tool_rejected is True
    assert rep.bad_merkle_path_rejected is True
    assert rep.classical_forged_under_crqc is True
    assert rep.pqc_forged_under_crqc is False
    assert rep.signature_bytes > 1000


def test_pqc_corrupted_chain_element_rejected() -> None:
    kp = pq_keygen(seed=b"CHAIN_CORRUPTION_CHECK")
    msg = b"signed-checkpoint-sha3-abc123"
    sig = pq_sign(kp, msg, leaf_idx=1)
    bad_chains = list(sig.ots_chains)
    bad_chains[5] = bytes(b ^ 0x01 for b in bad_chains[5])
    bad_sig = PQSignature(
        leaf_idx=sig.leaf_idx,
        ots_chains=tuple(bad_chains),
        auth_path=sig.auth_path,
    )
    assert pq_verify(kp.root_pk, msg, bad_sig) is False


def test_mosca_hndl_portfolio_exposure_vs_migrated() -> None:
    before = analyze_hndl_portfolio(crqc_horizon_z=10.0, migrated=False)
    after = analyze_hndl_portfolio(crqc_horizon_z=10.0, migrated=True)

    assert before.critical_exposed_count >= 4
    assert after.exposed_count == 0
    assert after.critical_exposed_count == 0
    # Ephemeral 3-month public cache is safe even before migration
    cache_res = next(r for r in before.results if "Cache" in r.name)
    assert cache_res.hndl_exposed is False


def test_pqc_invalid_leaf_index_rejected() -> None:
    kp = pq_keygen(seed=b"LEAF_BOUNDS_CHECK")
    msg = b"bound-test-mbom"
    sig = pq_sign(kp, msg, leaf_idx=2)
    assert pq_verify(kp.root_pk, msg, sig) is True
    out_of_range = PQSignature(leaf_idx=9, ots_chains=sig.ots_chains, auth_path=sig.auth_path)
    assert pq_verify(kp.root_pk, msg, out_of_range) is False


def test_cyber_equilibrium_autonomous_defense_dominates() -> None:
    eq = analyze_cyber_equilibrium()
    assert eq.mean_hardened_breach < eq.mean_trailing_breach
    for pt in eq.points:
        assert pt.hardened_breach_prob < pt.trailing_breach_prob
        assert pt.risk_reduction_pct > 25.0


def test_cli_format_report_smoke() -> None:
    output = format_report()
    assert "ENGINE 1" in output
    assert "ENGINE 2" in output
    assert "ENGINE 3A" in output
    assert "ENGINE 3B" in output
    assert "honest_calibrated" in output
    assert "tampered_cca2_attack" in output
