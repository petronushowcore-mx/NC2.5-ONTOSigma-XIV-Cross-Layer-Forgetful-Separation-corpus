r"""
bc_portability_audit.py — executable backing for the §7 Beck-Chevalley portability audit (NEW node).

Before a verified result is ported from one model to another (fine -> coarse-grained, toy ->
simulation, simulation -> physical), the model-change square must be Beck-Chevalley-exact: portability
holds iff the square is BC-exact (a weak pullback). A defective square creates transport artefacts
(false-positive D+ / false-negative D- admissibility). This harness fills the §7 audit with REAL
verdicts on worked coarse-graining squares, REUSING the bundle's verified BC witness
(beck_chevalley_check) — no re-implementation.

Scope (honest): the squares here are the bundle's finite-state coarse-graining examples relabelled as
deployment model-changes. They demonstrate the audit PROCEDURE and that it discriminates portable from
non-portable; the deployment-specific squares (toy -> simulation -> physical) remain per-deployment
future work — this harness fixes the audit, not those squares.

Teeth: the audit must contain BOTH a portable (BC-exact) and a non-portable (defective) model-change
(else no discriminating power). Portability here is DEFINED as BC-exactness (so "portability == exact"
is a renaming, not a discovery); the FAILABLE Prop 12.1d content the harness verifies is that
BC-exactness equals comparison-map surjectivity — two different routines (BC.analyse defect-route vs
BC.phi_surjective) reached by distinct code paths — on every square.

check()-based (survives -O), deterministic, stdlib only.
Run:  PYTHONIOENCODING=utf-8 python3 bc_portability_audit.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "harness"))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
from finite_state_harness import check
import beck_chevalley_check as BC

# Deployment model-changes (fine -> coarse), reusing the bundle's verified squares.
AUDIT = [
    ("identity (no coarse-graining)",              BC.IDENT,        "fine model",  "identical target"),
    ("merge two lower states (coarse-graining)",   BC.TOY_CG,       "fine pair",   "coarse-grained pair"),
    ("non-injective collapse (weak pullback)",     BC.WEAK_PB,      "fine pair",   "collapsed pair"),
    ("orphan-target merge (lossy coarse-graining)", BC.MERGE,       "fine pair",   "coarse-grained pair"),
]


def audit_row(name, sq, src, tgt):
    ie, iff, Dp, Dm, _ = BC.analyse(sq)               # also asserts the square commutes
    exact = (not Dp) and (not Dm)
    surj, _ = BC.phi_surjective(sq)
    check(exact == surj, f"{name}: Prop 12.1d — BC-exact ({exact}) must equal phi-surjective ({surj})")
    return {"name": name, "src": src, "tgt": tgt,
            "weak_pullback": surj, "Dplus": sorted(Dp), "Dminus": sorted(Dm),
            "portability": "PORTABLE" if exact else "NOT PORTABLE (transport artefact)"}


def rows():
    return [audit_row(*a) for a in AUDIT]


def selftest():
    rs = rows()
    portable = [r["portability"] == "PORTABLE" for r in rs]
    # TEETH 1 — discriminating power: BOTH a portable and a non-portable model-change present.
    check(any(portable) and not all(portable),
          "audit must contain BOTH a portable and a non-portable model-change (else no discrimination)")
    # TEETH 2 (Prop 12.1d) — two DIFFERENT routines must agree: defect-emptiness (from BC.analyse)
    # equals comparison-map surjectivity (from BC.phi_surjective). They live in the same module (so
    # NOT independent implementations), but they are distinct code paths; agreement is the non-trivial
    # content (a broken phi_surjective or a broken analyse would make them disagree). NOT tautological.
    for _, sq, _, _ in AUDIT:
        _, _, Dp, Dm, _ = BC.analyse(sq)
        surj, _ = BC.phi_surjective(sq)
        check(((not Dp) and (not Dm)) == surj,
              "Prop 12.1d cross-check: defect-route and surjectivity-route must agree on every square")
    # TEETH 3 — a weak (non-strict) pullback is still portable: weak-pullback is the right criterion,
    # strictness is not required (the WEAK_PB row must be PORTABLE).
    wp = next(r for r in rs if "weak pullback" in r["name"])
    check(wp["portability"] == "PORTABLE", "weak (non-strict) pullback must be PORTABLE (Prop 12.1d)")
    print("selftest: BC portability audit has teeth — Prop 12.1d cross-check (defect-route == "
          "surjectivity-route, two different routines) on every square, both portable and non-portable "
          "model-changes present, weak-pullback is portable. Portability is DEFINED as BC-exactness; the "
          "harness VERIFIES the Prop 12.1d equivalence (exactness == surjectivity) on these worked "
          "squares — it does not prove portability⟺exactness (that is the definition) nor prove it a "
          "general deployment fact.")


if __name__ == "__main__":
    selftest()
    print()
    print("§7 portability audit (worked example on the bundle's coarse-graining squares):\n")
    print(f"{'model-change':<44}{'weak PB?':<10}{'defect (D+/D-)':<22}portability")
    for r in rows():
        defect = "none" if not r["Dplus"] and not r["Dminus"] else f"{len(r['Dplus'])}+ / {len(r['Dminus'])}- orphaned"
        print(f"{r['name']:<44}{str(r['weak_pullback']):<10}{defect:<22}{r['portability']}")
    print("\nRule: no BC audit, no portability claim. Portability holds iff the model-change square is "
          "BC-exact (weak pullback); a defective square creates transport artefacts. Deployment-specific "
          "squares (toy -> simulation -> physical) remain per-deployment future work (stdlib only, -O-safe).")
