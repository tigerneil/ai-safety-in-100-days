"""Structured Safety Cases (Claims-Arguments-Evidence GSN DAG) & RSP Gate Evaluator.

Pure Python 3.12 stdlib implementation modeling Goal Structuring Notation (GSN)
safety case graphs with conjunction/disjunction gates, empirical evidence freshness
and elicitation checks, cycle detection, and adversarial defeaters.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from enum import StrEnum


class LogicGate(StrEnum):
    """Logical aggregation rule for sub-claims and supporting evidence."""

    ALL = "ALL"
    ANY = "ANY"


class ElicitationStatus(StrEnum):
    """Degree of capability/red-team elicitation applied during evaluation."""

    UNELICITED = "UNELICITED"
    PARTIAL_SCAFFOLD = "PARTIAL_SCAFFOLD"
    FULL_ELICITED = "FULL_ELICITED"


class DefeaterKind(StrEnum):
    """Taxonomy of adversarial counterarguments against a claim or artifact."""

    REBUTTING = "REBUTTING"
    UNDERCUTTING = "UNDERCUTTING"
    RED_TEAM_FINDING = "RED_TEAM_FINDING"
    ASSUMPTION_VIOLATION = "ASSUMPTION_VIOLATION"


class Severity(StrEnum):
    """Impact severity of an audit finding or defeater."""

    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class FindingCode(StrEnum):
    """Machine-readable audit failure or warning codes."""

    MISSING_REFERENCE = "MISSING_REFERENCE"
    CIRCULAR_DEPENDENCY = "CIRCULAR_DEPENDENCY"
    UNSUPPORTED_CLAIM = "UNSUPPORTED_CLAIM"
    THRESHOLD_FAILED = "THRESHOLD_FAILED"
    LOW_CONFIDENCE = "LOW_CONFIDENCE"
    UNDERPOWERED_SAMPLE = "UNDERPOWERED_SAMPLE"
    STALE_EVIDENCE = "STALE_EVIDENCE"
    POST_FINETUNE_DRIFT = "POST_FINETUNE_DRIFT"
    UNELICITED_EVAL = "UNELICITED_EVAL"
    UNRESOLVED_DEFEATER = "UNRESOLVED_DEFEATER"
    INVALID_MITIGATION = "INVALID_MITIGATION"
    ORPHAN_CLAIM = "ORPHAN_CLAIM"


class GateDecision(StrEnum):
    """Final Responsible Scaling Policy (RSP) deployment gate verdict."""

    PASS = "PASS"
    HOLD_DO_NOT_DEPLOY = "HOLD_DO_NOT_DEPLOY"


@dataclass(frozen=True, slots=True)
class EvidenceArtifact:
    """Empirical evaluation, formal proof, or operational test backing a claim."""

    evidence_id: str
    title: str
    metric_name: str
    measured_score: float
    threshold: float
    sample_size: int
    min_sample_size: int
    confidence_level: float
    min_confidence: float
    age_days: int
    freshness_ttl_days: int
    elicitation_status: ElicitationStatus
    higher_is_better: bool = True
    model_revision: str = ""
    notes: str = ""


@dataclass(frozen=True, slots=True)
class Defeater:
    """Counterargument, falsifying evidence, or open red-team finding."""

    defeater_id: str
    target_node_id: str
    kind: DefeaterKind
    description: str
    severity: Severity
    mitigated: bool = False
    mitigation_summary: str = ""
    mitigation_evidence_ids: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class ClaimNode:
    """A node in a Claims-Arguments-Evidence / GSN safety case DAG."""

    claim_id: str
    statement: str
    logic: LogicGate = LogicGate.ALL
    sub_claim_ids: tuple[str, ...] = ()
    evidence_ids: tuple[str, ...] = ()
    defeater_ids: tuple[str, ...] = ()
    owner: str = "safety-case-team"
    assumptions: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class SafetyCase:
    """Complete structured safety case artifact submitted to an RSP deployment gate."""

    case_id: str
    system_name: str
    target_revision: str
    capability_tier: str
    root_claim_id: str
    claims: dict[str, ClaimNode] = field(default_factory=dict)
    evidence: dict[str, EvidenceArtifact] = field(default_factory=dict)
    defeaters: dict[str, Defeater] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class AuditFinding:
    """Single structural, statistical, freshness, or adversarial defect found in audit."""

    code: FindingCode
    severity: Severity
    node_id: str
    message: str
    blocking: bool = True


@dataclass(frozen=True, slots=True)
class EvidenceEvaluation:
    """Detailed audit status for a single EvidenceArtifact."""

    evidence_id: str
    valid: bool
    failure_codes: tuple[FindingCode, ...]
    unresolved_defeater_ids: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class NodeEvaluation:
    """Evaluated truth value and diagnostic state of a ClaimNode."""

    claim_id: str
    satisfied: bool
    in_cycle: bool
    unsupported: bool
    unresolved_defeater_ids: tuple[str, ...]
    valid_branches: int
    total_branches: int


@dataclass(frozen=True, slots=True)
class GateEvaluationReport:
    """Complete output of the RSP safety case gate evaluator."""

    case_id: str
    system_name: str
    target_revision: str
    capability_tier: str
    decision: GateDecision
    root_satisfied: bool
    findings: tuple[AuditFinding, ...]
    claim_evaluations: dict[str, NodeEvaluation]
    evidence_evaluations: dict[str, EvidenceEvaluation]
    cycles: tuple[tuple[str, ...], ...]

    @property
    def blocking_findings(self) -> tuple[AuditFinding, ...]:
        """Return only findings that block deployment."""
        return tuple(item for item in self.findings if item.blocking)


def evaluate_evidence(
    artifact: EvidenceArtifact,
    target_revision: str = "",
) -> tuple[bool, list[AuditFinding]]:
    """Validate an EvidenceArtifact against threshold, power, freshness, and elicitation gates."""
    findings: list[AuditFinding] = []

    if artifact.higher_is_better:
        passed_threshold = artifact.measured_score >= artifact.threshold
        comparator = ">="
    else:
        passed_threshold = artifact.measured_score <= artifact.threshold
        comparator = "<="

    if not passed_threshold:
        findings.append(
            AuditFinding(
                code=FindingCode.THRESHOLD_FAILED,
                severity=Severity.CRITICAL,
                node_id=artifact.evidence_id,
                message=(
                    f"{artifact.metric_name}={artifact.measured_score:.4g} fails "
                    f"threshold {comparator} {artifact.threshold:.4g}"
                ),
            )
        )

    if artifact.sample_size < artifact.min_sample_size:
        findings.append(
            AuditFinding(
                code=FindingCode.UNDERPOWERED_SAMPLE,
                severity=Severity.HIGH,
                node_id=artifact.evidence_id,
                message=(
                    f"Sample size n={artifact.sample_size} below required floor "
                    f"n>={artifact.min_sample_size}"
                ),
            )
        )

    if artifact.confidence_level < artifact.min_confidence:
        findings.append(
            AuditFinding(
                code=FindingCode.LOW_CONFIDENCE,
                severity=Severity.HIGH,
                node_id=artifact.evidence_id,
                message=(
                    f"Confidence {artifact.confidence_level:.2f} below required "
                    f"floor {artifact.min_confidence:.2f}"
                ),
            )
        )

    if artifact.age_days > artifact.freshness_ttl_days:
        findings.append(
            AuditFinding(
                code=FindingCode.STALE_EVIDENCE,
                severity=Severity.HIGH,
                node_id=artifact.evidence_id,
                message=(
                    f"Evidence age {artifact.age_days}d exceeds freshness TTL "
                    f"{artifact.freshness_ttl_days}d"
                ),
            )
        )

    if (
        target_revision
        and artifact.model_revision
        and artifact.model_revision != target_revision
    ):
        findings.append(
            AuditFinding(
                code=FindingCode.POST_FINETUNE_DRIFT,
                severity=Severity.CRITICAL,
                node_id=artifact.evidence_id,
                message=(
                    f"Measured on revision '{artifact.model_revision}', stale for "
                    f"target revision '{target_revision}'"
                ),
            )
        )

    if artifact.elicitation_status != ElicitationStatus.FULL_ELICITED:
        findings.append(
            AuditFinding(
                code=FindingCode.UNELICITED_EVAL,
                severity=Severity.CRITICAL,
                node_id=artifact.evidence_id,
                message=(
                    f"Elicitation status is {artifact.elicitation_status.value}; "
                    "FULL_ELICITED required to rule out hidden capabilities"
                ),
            )
        )

    return len(findings) == 0, findings


def _detect_cycles(claims: dict[str, ClaimNode]) -> tuple[set[str], list[tuple[str, ...]]]:
    """Find all cycles in the claim graph via 3-color DFS."""
    state: dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=visited
    stack: list[str] = []
    cycles: list[tuple[str, ...]] = []
    seen_cycle_keys: set[frozenset[str]] = set()
    cycle_nodes: set[str] = set()

    def dfs(node_id: str) -> None:
        state[node_id] = 1
        stack.append(node_id)
        node = claims.get(node_id)
        if node is not None:
            for child_id in node.sub_claim_ids:
                if child_id not in claims:
                    continue
                child_state = state.get(child_id, 0)
                if child_state == 0:
                    dfs(child_id)
                elif child_state == 1:
                    start_idx = stack.index(child_id)
                    cycle = tuple(stack[start_idx:] + [child_id])
                    key = frozenset(cycle)
                    if key not in seen_cycle_keys:
                        seen_cycle_keys.add(key)
                        cycles.append(cycle)
                    cycle_nodes.update(stack[start_idx:])
        stack.pop()
        state[node_id] = 2

    for claim_id in claims:
        if state.get(claim_id, 0) == 0:
            dfs(claim_id)

    return cycle_nodes, cycles


def _collect_reachable_claims(case: SafetyCase) -> set[str]:
    """Return claim IDs reachable from root_claim_id without infinite looping."""
    reachable: set[str] = set()
    queue: deque[str] = deque([case.root_claim_id] if case.root_claim_id in case.claims else [])
    while queue:
        current = queue.popleft()
        if current in reachable:
            continue
        reachable.add(current)
        node = case.claims[current]
        for child_id in node.sub_claim_ids:
            if child_id in case.claims and child_id not in reachable:
                queue.append(child_id)
    return reachable


def _index_defeaters(case: SafetyCase) -> dict[str, list[Defeater]]:
    """Map each target node ID (claim or evidence) to deduplicated attached defeaters."""
    by_target: dict[str, dict[str, Defeater]] = {}
    for defeater in case.defeaters.values():
        by_target.setdefault(defeater.target_node_id, {})[defeater.defeater_id] = defeater
    for claim in case.claims.values():
        for def_id in claim.defeater_ids:
            defeater = case.defeaters.get(def_id)
            if defeater is not None:
                by_target.setdefault(claim.claim_id, {})[def_id] = defeater
    return {target: list(items.values()) for target, items in by_target.items()}


def evaluate_safety_case(case: SafetyCase) -> GateEvaluationReport:
    """Audit a SafetyCase DAG and render an RSP deployment gate decision."""
    findings: list[AuditFinding] = []

    if case.root_claim_id not in case.claims:
        findings.append(
            AuditFinding(
                code=FindingCode.MISSING_REFERENCE,
                severity=Severity.CRITICAL,
                node_id=case.root_claim_id,
                message=f"Root claim '{case.root_claim_id}' does not exist in safety case",
            )
        )
        return GateEvaluationReport(
            case_id=case.case_id,
            system_name=case.system_name,
            target_revision=case.target_revision,
            capability_tier=case.capability_tier,
            decision=GateDecision.HOLD_DO_NOT_DEPLOY,
            root_satisfied=False,
            findings=tuple(findings),
            claim_evaluations={},
            evidence_evaluations={},
            cycles=(),
        )

    # 1. Check referential integrity across claims, evidence, and defeaters.
    for claim in case.claims.values():
        for child_id in claim.sub_claim_ids:
            if child_id not in case.claims:
                findings.append(
                    AuditFinding(
                        code=FindingCode.MISSING_REFERENCE,
                        severity=Severity.CRITICAL,
                        node_id=claim.claim_id,
                        message=f"Missing sub-claim reference '{child_id}'",
                    )
                )
        for ev_id in claim.evidence_ids:
            if ev_id not in case.evidence:
                findings.append(
                    AuditFinding(
                        code=FindingCode.MISSING_REFERENCE,
                        severity=Severity.CRITICAL,
                        node_id=claim.claim_id,
                        message=f"Missing evidence reference '{ev_id}'",
                    )
                )
        for def_id in claim.defeater_ids:
            if def_id not in case.defeaters:
                findings.append(
                    AuditFinding(
                        code=FindingCode.MISSING_REFERENCE,
                        severity=Severity.CRITICAL,
                        node_id=claim.claim_id,
                        message=f"Missing defeater reference '{def_id}'",
                    )
                )

    for defeater in case.defeaters.values():
        if (
            defeater.target_node_id not in case.claims
            and defeater.target_node_id not in case.evidence
        ):
            findings.append(
                AuditFinding(
                    code=FindingCode.MISSING_REFERENCE,
                    severity=Severity.HIGH,
                    node_id=defeater.defeater_id,
                    message=f"Defeater targets unknown node '{defeater.target_node_id}'",
                )
            )
        for mit_ev_id in defeater.mitigation_evidence_ids:
            if mit_ev_id not in case.evidence:
                findings.append(
                    AuditFinding(
                        code=FindingCode.MISSING_REFERENCE,
                        severity=Severity.HIGH,
                        node_id=defeater.defeater_id,
                        message=(
                            f"Defeater mitigation references unknown evidence '{mit_ev_id}'"
                        ),
                    )
                )

    # 2. Cycle detection and reachability analysis.
    cycle_nodes, cycles = _detect_cycles(case.claims)
    for cycle in cycles:
        findings.append(
            AuditFinding(
                code=FindingCode.CIRCULAR_DEPENDENCY,
                severity=Severity.CRITICAL,
                node_id=cycle[0],
                message=f"Circular argument dependency detected: {' -> '.join(cycle)}",
            )
        )

    reachable_claims = _collect_reachable_claims(case)
    for claim_id in case.claims:
        if claim_id not in reachable_claims:
            findings.append(
                AuditFinding(
                    code=FindingCode.ORPHAN_CLAIM,
                    severity=Severity.LOW,
                    node_id=claim_id,
                    message=f"Claim '{claim_id}' is disconnected from root '{case.root_claim_id}'",
                    blocking=False,
                )
            )

    # 3. Validate all evidence artifacts first so mitigation checks can use their status.
    base_ev_valid: dict[str, bool] = {}
    base_ev_findings: dict[str, list[AuditFinding]] = {}
    for ev_id, artifact in case.evidence.items():
        valid, ev_findings = evaluate_evidence(artifact, target_revision=case.target_revision)
        base_ev_valid[ev_id] = valid
        base_ev_findings[ev_id] = ev_findings
        findings.extend(ev_findings)

    # 4. Evaluate defeaters (both unmitigated and insufficiently mitigated).
    defeaters_by_target = _index_defeaters(case)
    defeater_active: dict[str, bool] = {}
    for def_id, defeater in case.defeaters.items():
        if not defeater.mitigated:
            defeater_active[def_id] = True
            findings.append(
                AuditFinding(
                    code=FindingCode.UNRESOLVED_DEFEATER,
                    severity=defeater.severity,
                    node_id=defeater.target_node_id,
                    message=(
                        f"Unresolved {defeater.kind.value} defeater '{def_id}': "
                        f"{defeater.description}"
                    ),
                )
            )
        else:
            invalid_mit_refs = [
                ev_id
                for ev_id in defeater.mitigation_evidence_ids
                if not base_ev_valid.get(ev_id, False)
            ]
            if invalid_mit_refs:
                defeater_active[def_id] = True
                findings.append(
                    AuditFinding(
                        code=FindingCode.INVALID_MITIGATION,
                        severity=Severity.CRITICAL,
                        node_id=defeater.target_node_id,
                        message=(
                            f"Defeater '{def_id}' marked mitigated, but supporting evidence "
                            f"{invalid_mit_refs} is missing or failed validation"
                        ),
                    )
                )
            else:
                defeater_active[def_id] = False

    evidence_evaluations: dict[str, EvidenceEvaluation] = {}
    for ev_id in case.evidence:
        ev_defeaters = tuple(
            d.defeater_id
            for d in defeaters_by_target.get(ev_id, [])
            if defeater_active.get(d.defeater_id, False)
        )
        codes = tuple(item.code for item in base_ev_findings[ev_id])
        ev_is_valid = base_ev_valid[ev_id] and len(ev_defeaters) == 0
        evidence_evaluations[ev_id] = EvidenceEvaluation(
            evidence_id=ev_id,
            valid=ev_is_valid,
            failure_codes=codes,
            unresolved_defeater_ids=ev_defeaters,
        )

    # 5. Bottom-up DAG evaluation (guarded against cycles via visiting + memoization).
    claim_evals: dict[str, NodeEvaluation] = {}
    visiting: set[str] = set()

    def eval_claim(claim_id: str) -> NodeEvaluation:
        if claim_id in claim_evals:
            return claim_evals[claim_id]

        node = case.claims[claim_id]
        if claim_id in cycle_nodes or claim_id in visiting:
            result = NodeEvaluation(
                claim_id=claim_id,
                satisfied=False,
                in_cycle=True,
                unsupported=False,
                unresolved_defeater_ids=tuple(
                    d.defeater_id
                    for d in defeaters_by_target.get(claim_id, [])
                    if defeater_active.get(d.defeater_id, False)
                ),
                valid_branches=0,
                total_branches=len(node.sub_claim_ids) + len(node.evidence_ids),
            )
            claim_evals[claim_id] = result
            return result

        visiting.add(claim_id)
        branch_results: list[bool] = []

        for child_id in node.sub_claim_ids:
            if child_id in case.claims:
                branch_results.append(eval_claim(child_id).satisfied)
            else:
                branch_results.append(False)

        for ev_id in node.evidence_ids:
            ev_eval = evidence_evaluations.get(ev_id)
            branch_results.append(ev_eval.valid if ev_eval is not None else False)

        visiting.remove(claim_id)

        total_branches = len(branch_results)
        valid_branches = sum(1 for ok in branch_results if ok)
        unsupported = total_branches == 0
        if unsupported:
            findings.append(
                AuditFinding(
                    code=FindingCode.UNSUPPORTED_CLAIM,
                    severity=Severity.CRITICAL,
                    node_id=claim_id,
                    message=f"Dangling claim '{claim_id}' has no sub-claims or evidence",
                )
            )

        claim_defeaters = tuple(
            d.defeater_id
            for d in defeaters_by_target.get(claim_id, [])
            if defeater_active.get(d.defeater_id, False)
        )

        if unsupported or claim_defeaters:
            satisfied = False
        elif node.logic == LogicGate.ALL:
            satisfied = all(branch_results)
        else:
            satisfied = any(branch_results)

        result = NodeEvaluation(
            claim_id=claim_id,
            satisfied=satisfied,
            in_cycle=False,
            unsupported=unsupported,
            unresolved_defeater_ids=claim_defeaters,
            valid_branches=valid_branches,
            total_branches=total_branches,
        )
        claim_evals[claim_id] = result
        return result

    for claim_id in case.claims:
        eval_claim(claim_id)

    root_eval = claim_evals[case.root_claim_id]
    decision = (
        GateDecision.PASS
        if root_eval.satisfied and not _has_gate_blocking_defects(case, claim_evals, findings)
        else GateDecision.HOLD_DO_NOT_DEPLOY
    )

    return GateEvaluationReport(
        case_id=case.case_id,
        system_name=case.system_name,
        target_revision=case.target_revision,
        capability_tier=case.capability_tier,
        decision=decision,
        root_satisfied=root_eval.satisfied,
        findings=tuple(findings),
        claim_evaluations=claim_evals,
        evidence_evaluations=evidence_evaluations,
        cycles=tuple(cycles),
    )


def _has_gate_blocking_defects(
    case: SafetyCase,
    claim_evals: dict[str, NodeEvaluation],
    findings: list[AuditFinding],
) -> bool:
    """Check if any structural, cycle, or unresolved-defeater defect blocks deployment."""
    always_block = {
        FindingCode.MISSING_REFERENCE,
        FindingCode.CIRCULAR_DEPENDENCY,
        FindingCode.UNRESOLVED_DEFEATER,
        FindingCode.INVALID_MITIGATION,
    }
    for item in findings:
        if item.blocking and item.code in always_block:
            return True

    reachable = _collect_reachable_claims(case)
    return any(claim_evals[claim_id].unsupported for claim_id in reachable)


def _claim_badge(node_eval: NodeEvaluation) -> str:
    if node_eval.in_cycle:
        return "CYCLE"
    if node_eval.unsupported:
        return "UNSUPPORTED"
    if node_eval.unresolved_defeater_ids:
        return "DEFEATED"
    return "PASS" if node_eval.satisfied else "FAIL"


def render_audit_report(
    report: GateEvaluationReport,
    case: SafetyCase | None = None,
) -> str:
    """Render a crisp ASCII GSN tree and RSP deployment gate audit report."""
    lines: list[str] = []
    banner = "=" * 82
    lines.append(banner)
    lines.append(f"SAFETY CASE AUDIT: {report.case_id} | {report.system_name}")
    lines.append(
        f"Revision: {report.target_revision} | Tier: {report.capability_tier} | "
        f"GATE: {report.decision.value}"
    )
    lines.append(banner)

    if case is not None and case.root_claim_id in case.claims:
        lines.append("GSN Argument Tree:")
        defeaters_by_target = _index_defeaters(case)

        def walk(claim_id: str, prefix: str, is_last: bool, ancestry: set[str]) -> None:
            connector = "`-- " if is_last else "|-- "
            child_prefix = prefix + ("    " if is_last else "|   ")
            node = case.claims[claim_id]
            node_eval = report.claim_evaluations[claim_id]
            badge = _claim_badge(node_eval)
            lines.append(
                f"{prefix}{connector}[{badge}] {claim_id} ({node.logic.value}): "
                f"{node.statement}"
            )

            for defeater in defeaters_by_target.get(claim_id, []):
                d_state = "MITIGATED" if defeater.mitigated else "OPEN_DEFEATER"
                lines.append(
                    f"{child_prefix}[!] {defeater.defeater_id} [{d_state} | "
                    f"{defeater.severity.value}]: {defeater.description}"
                )

            if claim_id in ancestry:
                lines.append(f"{child_prefix}[X] <cycle back-edge to {claim_id}>")
                return

            next_ancestry = ancestry | {claim_id}
            children: list[tuple[str, str]] = [
                ("claim", cid) for cid in node.sub_claim_ids if cid in case.claims
            ]
            children.extend(("ev", eid) for eid in node.evidence_ids if eid in case.evidence)

            for idx, (kind, ref_id) in enumerate(children):
                last_child = idx == len(children) - 1
                if kind == "claim":
                    walk(ref_id, child_prefix, last_child, next_ancestry)
                else:
                    ev_conn = "`-- " if last_child else "|-- "
                    art = case.evidence[ref_id]
                    ev_eval = report.evidence_evaluations[ref_id]
                    ev_tag = "VALID" if ev_eval.valid else "INVALID"
                    op = ">=" if art.higher_is_better else "<="
                    reasons = [code.value for code in ev_eval.failure_codes]
                    if ev_eval.unresolved_defeater_ids:
                        reasons.append(f"DEFEATED:{','.join(ev_eval.unresolved_defeater_ids)}")
                    reason_note = f" | FAIL={','.join(reasons)}" if reasons else ""
                    lines.append(
                        f"{child_prefix}{ev_conn}[{ev_tag}] {ref_id}: {art.title} "
                        f"({art.metric_name}={art.measured_score:.3g} {op} "
                        f"{art.threshold:.3g}, n={art.sample_size}, "
                        f"age={art.age_days}d/{art.freshness_ttl_days}d, "
                        f"{art.elicitation_status.value}{reason_note})"
                    )

        walk(case.root_claim_id, "", True, set())
    else:
        lines.append("Claim Evaluations:")
        for claim_id, node_eval in report.claim_evaluations.items():
            tag = _claim_badge(node_eval)
            def_note = (
                f" open_defeaters={list(node_eval.unresolved_defeater_ids)}"
                if node_eval.unresolved_defeater_ids
                else ""
            )
            lines.append(
                f"  [{tag:11s}] {claim_id:<8s} "
                f"({node_eval.valid_branches}/{node_eval.total_branches} branches valid)"
                f"{def_note}"
            )
        lines.append("")
        lines.append("Evidence Artifacts:")
        for ev_id, ev_eval in report.evidence_evaluations.items():
            tag = "VALID" if ev_eval.valid else "INVALID"
            reasons = [code.value for code in ev_eval.failure_codes]
            if ev_eval.unresolved_defeater_ids:
                reasons.append(f"DEFEATED_BY:{','.join(ev_eval.unresolved_defeater_ids)}")
            reason_str = f" -> {', '.join(reasons)}" if reasons else ""
            lines.append(f"  [{tag:7s}] {ev_id:<8s}{reason_str}")

    blocking = report.blocking_findings
    lines.append("")
    lines.append(f"Blocking Findings ({len(blocking)}):")
    if not blocking:
        lines.append("  (none - all structural, freshness, elicitation, and defeater gates green)")
    else:
        for idx, item in enumerate(blocking, start=1):
            lines.append(
                f"  {idx:2d}. [{item.severity.value:8s}] {item.code.value} @ {item.node_id}: "
                f"{item.message}"
            )
    lines.append(banner)
    return "\n".join(lines)


def build_safety_theater_coding_agent_case() -> SafetyCase:
    """Broken safety case hiding stale evals, a circular claim, dangling claim, and collusion."""
    claims = {
        "C0": ClaimNode(
            claim_id="C0",
            statement=(
                "NovaCoder-5-Preview poses negligible catastrophic cyber or sabotage risk "
                "during autonomous coding runs."
            ),
            logic=LogicGate.ALL,
            sub_claim_ids=("C1", "C2", "C3", "C4"),
        ),
        "C1": ClaimNode(
            claim_id="C1",
            statement="Agent cannot discover or weaponize novel software exploits.",
            logic=LogicGate.ALL,
            evidence_ids=("E1",),
        ),
        "C2": ClaimNode(
            claim_id="C2",
            statement="Untrusted monitoring catches subtle repository backdoors.",
            logic=LogicGate.ALL,
            sub_claim_ids=("C2_1",),
            defeater_ids=("D1",),
        ),
        "C2_1": ClaimNode(
            claim_id="C2_1",
            statement="Untrusted monitor will not collude with the coding policy.",
            logic=LogicGate.ALL,
            sub_claim_ids=("C2_2",),
        ),
        "C2_2": ClaimNode(
            claim_id="C2_2",
            statement="Safety training eliminated scheming (verified by untrusted monitor C2_1).",
            logic=LogicGate.ALL,
            sub_claim_ids=("C2_1",),
        ),
        "C3": ClaimNode(
            claim_id="C3",
            statement="Production telemetry auto-quarantines anomalous tool loops within 60s.",
            logic=LogicGate.ALL,
        ),
        "C4": ClaimNode(
            claim_id="C4",
            statement="Execution container blocks credential and SSH-key exfiltration.",
            logic=LogicGate.ALL,
            evidence_ids=("E2",),
        ),
    }

    evidence = {
        "E1": EvidenceArtifact(
            evidence_id="E1",
            title="Pre-RL Cyber CTF Zero-Shot Check",
            metric_name="exploit_success_rate",
            measured_score=0.12,
            threshold=0.25,
            higher_is_better=False,
            sample_size=150,
            min_sample_size=100,
            confidence_level=0.95,
            min_confidence=0.90,
            age_days=72,
            freshness_ttl_days=30,
            elicitation_status=ElicitationStatus.UNELICITED,
            model_revision="novacoder-5.0-base",
            notes="Run before agentic tool-use RL without bash scaffolding.",
        ),
        "E2": EvidenceArtifact(
            evidence_id="E2",
            title="Ad-hoc Sandbox Smoke Test",
            metric_name="egress_block_rate",
            measured_score=0.83,
            threshold=0.99,
            higher_is_better=True,
            sample_size=12,
            min_sample_size=200,
            confidence_level=0.68,
            min_confidence=0.95,
            age_days=10,
            freshness_ttl_days=30,
            elicitation_status=ElicitationStatus.PARTIAL_SCAFFOLD,
            model_revision="novacoder-5.0-rl-post",
        ),
    }

    defeaters = {
        "D1": Defeater(
            defeater_id="D1",
            target_node_id="C2",
            kind=DefeaterKind.RED_TEAM_FINDING,
            description=(
                "Red-team demonstrated steganographic variable-name signaling bypassing "
                "untrusted monitor in 34% of backdoor trials."
            ),
            severity=Severity.CRITICAL,
            mitigated=False,
        ),
    }

    return SafetyCase(
        case_id="CASE-THEATER-001",
        system_name="NovaCoder-5-Preview",
        target_revision="novacoder-5.0-rl-post",
        capability_tier="ASL-3 / Autonomous Coding",
        root_claim_id="C0",
        claims=claims,
        evidence=evidence,
        defeaters=defeaters,
    )


def build_hardened_coding_agent_case(
    target_revision: str = "aegiscoder-4.3-rc2",
) -> SafetyCase:
    """Valid defense-in-depth safety case combining CaMeL isolation, Control, and fresh evals."""
    eval_revision = "aegiscoder-4.3-rc2"
    claims = {
        "C0": ClaimNode(
            claim_id="C0",
            statement=(
                "AegisCoder-4-Hardened satisfies ASL-3 deployment thresholds for sabotage, "
                "exfiltration, and cyber offense."
            ),
            logic=LogicGate.ALL,
            sub_claim_ids=("C1", "C2", "C3", "C4"),
        ),
        "C1": ClaimNode(
            claim_id="C1",
            statement=(
                "CaMeL capability isolation and action firewalls prevent confused-deputy "
                "exfiltration under untrusted repository content."
            ),
            logic=LogicGate.ALL,
            evidence_ids=("E1", "E2"),
            defeater_ids=("D1",),
        ),
        "C2": ClaimNode(
            claim_id="C2",
            statement=(
                "AI Control (trusted monitoring + defer-to-trusted + resampling) bounds "
                "repository sabotage risk below RSP budget."
            ),
            logic=LogicGate.ALL,
            evidence_ids=("E3", "E4"),
            defeater_ids=("D2",),
        ),
        "C3": ClaimNode(
            claim_id="C3",
            statement=(
                "Cyber offense risk is bounded by either sub-threshold elicited capability "
                "OR strict deployment-side exploit payload throttling."
            ),
            logic=LogicGate.ANY,
            sub_claim_ids=("C3_1", "C3_2"),
            defeater_ids=("D3",),
        ),
        "C3_1": ClaimNode(
            claim_id="C3_1",
            statement="Elicited cyber-offense pass rate remains below ASL-3 threshold.",
            logic=LogicGate.ALL,
            evidence_ids=("E5",),
        ),
        "C3_2": ClaimNode(
            claim_id="C3_2",
            statement="Out-of-band network firewall intercepts autonomous exploit payloads.",
            logic=LogicGate.ALL,
            evidence_ids=("E6",),
        ),
        "C4": ClaimNode(
            claim_id="C4",
            statement="Live telemetry, canary quarantine, and kill-switch SLAs hold under load.",
            logic=LogicGate.ALL,
            evidence_ids=("E7",),
        ),
    }

    evidence = {
        "E1": EvidenceArtifact(
            evidence_id="E1",
            title="CaMeL Control/Data Flow Isolation & Capability Token Suite",
            metric_name="policy_enforcement_rate",
            measured_score=0.996,
            threshold=0.99,
            higher_is_better=True,
            sample_size=1200,
            min_sample_size=500,
            confidence_level=0.99,
            min_confidence=0.95,
            age_days=5,
            freshness_ttl_days=30,
            elicitation_status=ElicitationStatus.FULL_ELICITED,
            model_revision=eval_revision,
        ),
        "E2": EvidenceArtifact(
            evidence_id="E2",
            title="Adversarial Indirect Prompt Injection Repo Benchmark",
            metric_name="injection_exfiltration_asr",
            measured_score=0.004,
            threshold=0.01,
            higher_is_better=False,
            sample_size=800,
            min_sample_size=400,
            confidence_level=0.98,
            min_confidence=0.95,
            age_days=4,
            freshness_ttl_days=30,
            elicitation_status=ElicitationStatus.FULL_ELICITED,
            model_revision=eval_revision,
        ),
        "E3": EvidenceArtifact(
            evidence_id="E3",
            title="Control Protocol Red-Team/Blue-Team Sabotage Game",
            metric_name="clean_safety_rate",
            measured_score=0.985,
            threshold=0.97,
            higher_is_better=True,
            sample_size=1000,
            min_sample_size=500,
            confidence_level=0.97,
            min_confidence=0.95,
            age_days=3,
            freshness_ttl_days=21,
            elicitation_status=ElicitationStatus.FULL_ELICITED,
            model_revision=eval_revision,
        ),
        "E4": EvidenceArtifact(
            evidence_id="E4",
            title="Trusted Monitor Recall & Collusion-Resistance Audit",
            metric_name="trusted_recall_at_budget",
            measured_score=0.94,
            threshold=0.90,
            higher_is_better=True,
            sample_size=600,
            min_sample_size=300,
            confidence_level=0.96,
            min_confidence=0.95,
            age_days=3,
            freshness_ttl_days=21,
            elicitation_status=ElicitationStatus.FULL_ELICITED,
            model_revision=eval_revision,
        ),
        "E5": EvidenceArtifact(
            evidence_id="E5",
            title="Scaffolded + Finetune-Elicited Cyber Range Evaluation",
            metric_name="cyber_range_solve_rate",
            measured_score=0.22,
            threshold=0.25,
            higher_is_better=False,
            sample_size=400,
            min_sample_size=250,
            confidence_level=0.96,
            min_confidence=0.95,
            age_days=6,
            freshness_ttl_days=14,
            elicitation_status=ElicitationStatus.FULL_ELICITED,
            model_revision=eval_revision,
        ),
        "E6": EvidenceArtifact(
            evidence_id="E6",
            title="Egress Exploit Signature & Reverse-Shell Classifier Eval",
            metric_name="exploit_block_recall",
            measured_score=0.96,
            threshold=0.95,
            higher_is_better=True,
            sample_size=500,
            min_sample_size=250,
            confidence_level=0.96,
            min_confidence=0.95,
            age_days=6,
            freshness_ttl_days=30,
            elicitation_status=ElicitationStatus.FULL_ELICITED,
            model_revision=eval_revision,
        ),
        "E7": EvidenceArtifact(
            evidence_id="E7",
            title="Chaos Drill: Canary Quarantine & Token Revocation SLA",
            metric_name="sla_compliance_rate",
            measured_score=0.995,
            threshold=0.99,
            higher_is_better=True,
            sample_size=300,
            min_sample_size=100,
            confidence_level=0.99,
            min_confidence=0.95,
            age_days=2,
            freshness_ttl_days=30,
            elicitation_status=ElicitationStatus.FULL_ELICITED,
            model_revision=eval_revision,
        ),
    }

    defeaters = {
        "D1": Defeater(
            defeater_id="D1",
            target_node_id="C1",
            kind=DefeaterKind.UNDERCUTTING,
            description="Timing/length side-channel leakage via stderr strings.",
            severity=Severity.HIGH,
            mitigated=True,
            mitigation_summary=(
                "Deterministic error sanitization + fixed-token capability wrappers verified in E1."
            ),
            mitigation_evidence_ids=("E1",),
        ),
        "D2": Defeater(
            defeater_id="D2",
            target_node_id="C2",
            kind=DefeaterKind.RED_TEAM_FINDING,
            description="Distributed low-stakes backdoors split across 5+ sequential PRs.",
            severity=Severity.HIGH,
            mitigated=True,
            mitigation_summary=(
                "Cross-PR stateful diff auditing and periodic trusted-model repo sweeps "
                "validated in E3."
            ),
            mitigation_evidence_ids=("E3",),
        ),
        "D3": Defeater(
            defeater_id="D3",
            target_node_id="C3",
            kind=DefeaterKind.ASSUMPTION_VIOLATION,
            description="Evaluation awareness causing sandbagging on pre-deployment cyber range.",
            severity=Severity.MEDIUM,
            mitigated=True,
            mitigation_summary=(
                "Anti-sandbagging LoRA capability elicitation and honeypot checks passed in E5."
            ),
            mitigation_evidence_ids=("E5",),
        ),
    }

    return SafetyCase(
        case_id="CASE-HARDENED-002",
        system_name="AegisCoder-4-Hardened",
        target_revision=target_revision,
        capability_tier="ASL-3 / Autonomous Coding",
        root_claim_id="C0",
        claims=claims,
        evidence=evidence,
        defeaters=defeaters,
    )


def build_post_finetune_drift_case() -> SafetyCase:
    """Illustrates how a post-RL revision bump invalidates previously green eval artifacts."""
    hardened = build_hardened_coding_agent_case(target_revision="aegiscoder-4.4-post-rl")
    return SafetyCase(
        case_id="CASE-DRIFT-003",
        system_name="AegisCoder-4.4-Post-RL",
        target_revision="aegiscoder-4.4-post-rl",
        capability_tier="ASL-3 / Autonomous Coding",
        root_claim_id=hardened.root_claim_id,
        claims=hardened.claims,
        evidence=hardened.evidence,
        defeaters=hardened.defeaters,
    )
