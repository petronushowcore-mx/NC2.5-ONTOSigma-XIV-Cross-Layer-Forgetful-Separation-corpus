r"""
sim_benchmark.py — fixed finite-state scenario battery feeding the deployment scorer (NEW node).

This is a SMALL, fixed, SIMULATED scenario set — NOT a graded benchmark, NOT physical measurement,
and NOT a physical claim (no fabricated data). Register: Model witness. It is four hardcoded
declarations with EXPECTED-BY-CONSTRUCTION verdict classes, run through the verified gate
(deploy_score.admit_and_score). It does NOT independently establish that a scenario "is nested" —
the labels are the fixture's construction, and the harness only checks the gate reproduces the
expected branch. Its value is a DISCRIMINATION regression: the gate must separate expected-nested
from never-exhausting and reject procedure violations — not rubber-stamp.

It is NOT a measuring instrument and proves nothing it did not hardcode. Promotion to a real
benchmark (graded, scale-swept) or a deployment witness (real sealed physical measurements) is
future work; this only guards the discrimination branches on a handful of toys.

check()-based (survives -O), deterministic, stdlib only.
Run:  PYTHONIOENCODING=utf-8 python3 sim_benchmark.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "harness"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "robustness-companion", "harness"))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
from finite_state_harness import check
from deploy_score import admit_and_score, full_admission, _decl, declaration_sha256

# Scenarios are DECLARATIONS (the gate builds the scored substrate from each). Labels are the
# fixture's construction (expected-by-construction), NOT independently proven by this harness.
BENCH = [
    ("expected-nested by construction (robust)",      _decl(lower_burden="5", c_i=3),    "IE-ADMITTED"),
    ("expected-nested by construction (boundary)",    _decl(lower_burden="3", c_i=3),    "IE-ADMITTED"),
    ("over-capacious lower / never-exhausts (ctrl)",  _decl(lower_burden="5", c_i=100),  "ROLE-BOUND"),
    ("procedure violation: unsealed (ctrl)",          _decl(sealed=False),               "REJECTED"),
]


def run():
    rows = []
    for name, decl, _ in BENCH:
        out = admit_and_score(decl)
        rows.append((name, out["verdict"], out.get("m_IE"), out["ie_admitted"]))
    return rows


def selftest():
    # BRANCH-REGRESSION TEETH — every scenario must land in its expected-by-construction class.
    # (This guards the gate's branches; it does NOT prove the 'nested' labels — those are the fixtures'.)
    for name, decl, expect in BENCH:
        out = admit_and_score(decl)
        check(expect in out["verdict"], f"scenario misclassified '{name}': got '{out['verdict']}', expected {expect}")

    # DISCRIMINATION TEETH — raising the DECLARED lower capacity so the lower never exhausts removes
    # the claim (same coupling and burden; only the declared capacity changes). The gate discriminates.
    good = admit_and_score(_decl(lower_burden="5", c_i=3))
    over = admit_and_score(_decl(lower_burden="5", c_i=100))
    check(good["ie_admitted"] and not over["ie_admitted"],
          "teeth: raising declared lower capacity so it never exhausts must drop the XIV claim")

    # NEGATIVE-CONTROL TEETH — both claimed and non-claimed scenarios present (not an all-pass stamp).
    claims = [admit_and_score(d)["ie_admitted"] for _, d, _ in BENCH]
    check(any(claims) and not all(claims), "battery must contain both claimed and non-claimed scenarios")

    # INTEGRATION TEETH — IE-admission alone is not a complete candidate packet; full_admission needs ACCEPTED audit
    # artifacts in BOTH slots. A valid ACCEPTED cross-observable-stress artifact with the BC slot ABSENT
    # must still be NOT a complete candidate packet (the missing BC slot is the operative reason).
    _d = _decl()
    _stress = {"artifact_status": "ACCEPTED", "audit_outcome": "SPLIT_DISCLOSED", "pair_id": _d["pair_id"],
               "declaration_sha256": declaration_sha256(_d), "audit_kind": "cross_observable_stress",
               "producer": "ledger_family_harness", "evidence_sha256": "a" * 64, "artifact_version": "1.0",
               "result_summary": "audit completed (recorded)"}
    fa = full_admission(_d, observable_audit=_stress, bc_audit=None)
    check(fa["ie_admitted"] and fa["candidate_packet_complete"] is False,
          "teeth: IE-admitted + a valid stress artifact but NO BC artifact is NOT a complete candidate packet")

    print("selftest: scenario battery has teeth — guards the gate's discrimination branches "
          "(nested vs never-exhausting vs procedure-violation), both claimed and non-claimed present, "
          "and IE-admission alone is not a complete candidate packet.")


if __name__ == "__main__":
    selftest()
    print()
    print("# fixed finite-state scenario battery (SIMULATED — Model-witness register, not physical data,")
    print("# not a graded benchmark; labels are expected-by-construction, scored through the gate)")
    print("scenario,verdict,m_IE,ie_admitted")
    for name, verdict, m, claim in run():
        print(f"{name},{verdict},{m},{claim}")
    print("\nThe scored substrate is built FROM each declaration (declared == scored), so a scenario's")
    print("verdict follows its own declared dynamics — no decoupled fiction. Labels are the fixtures'")
    print("construction, not proven here. IE-admission is the IE-stage only; a complete candidate packet")
    print("also needs the cross-observable stress + BC portability audit (full_admission). Promotion to a")
    print("graded benchmark or a deployment witness (real sealed measurements) is future work.")
