r"""
bc_portability_audit.py — executable backing for the §7 Beck-Chevalley portability audit (NEW node).

Before a verified result is ported from one model to another (fine -> coarse-grained, toy ->
simulation, simulation -> physical), the model-change square must be Beck-Chevalley-exact: portability
holds iff the square is BC-exact (a weak pullback). A defective square creates transport artefacts
(false-positive D+ / false-negative D- admissibility). This harness fills the §7 audit with REAL
verdicts on worked coarse-graining squares, REUSING the bundle's verified BC witness
(beck_chevalley_check) — no re-implementation.

Scope: the three named monic fixtures below admit NestedSub completions with
all paths admissible, zero burden and capacity one (see beck_chevalley_check.py).
TOY_CG is evaluated on its displayed bounded path sets. These are model examples,
not a physical-deployment audit. audit_row checks the two nesting state maps for
injectivity; that guard is NOT full object or morphism validation of arbitrary input.
The core's nonmonic general-function controls remain outside this table.

Portability is DEFINED here as BC-exactness (empty defects), not proved equivalent
to a separately measured deployment property. Prop 12.1d compares the defect and
comparison-map-surjectivity calculations. On these monic nestings the comparison
map is injective as well; weak-but-not-strict pullbacks are not NestedSub examples.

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

# Worked monic model changes; their concrete completions are documented in the core.
AUDIT = [
    ("identity (monic exact control)", BC.IDENT, "fine model", "identical target"),
    ("merge two lower states (bounded monic coarse-graining)", BC.TOY_CG, "fine pair", "coarse-grained pair"),
    ("monic upper merge (missing representative)", BC.MONIC_MERGE, "fine pair", "coarse-grained pair"),
]



def audit_row(name, sq, src, tgt):
    if not BC.has_injective_nestings(sq):
        raise ValueError("BC-AUDIT-SCOPE: both nesting state maps must be injective")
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
    for name, sq, _ in BC.GENERAL_SQUARES:
        try:
            audit_row(name, sq, "general source", "general target")
        except ValueError as exc:
            check(str(exc).startswith("BC-AUDIT-SCOPE:"), "BC-AUDIT-NONMONIC: named scope refusal required")
        else:
            check(False, "BC-AUDIT-NONMONIC: a general nonmonic square must be refused")
    try:
        rs = rows()
    except ValueError:
        check(False, "BC-AUDIT-MONIC: the declared monic examples must pass the scope guard")
    portable = [r["portability"] == "PORTABLE" for r in rs]
    # TEETH 1 — discriminating power: BOTH a portable and a non-portable model-change present.
    check(any(portable) and not all(portable),
          "BC-AUDIT-DISCRIMINATION: both exact and defective monic model changes are required")
    # TEETH 2 (Prop 12.1d) — two DIFFERENT routines must agree: defect-emptiness (from BC.analyse)
    # equals comparison-map surjectivity (from BC.phi_surjective). They live in the same module (so
    # NOT independent implementations), but they are distinct code paths; agreement is the non-trivial
    # content (a broken phi_surjective or a broken analyse would make them disagree). NOT tautological.
    for _, sq, _, _ in AUDIT:
        _, _, Dp, Dm, _ = BC.analyse(sq)
        surj, _ = BC.phi_surjective(sq)
        check(((not Dp) and (not Dm)) == surj,
              "Prop 12.1d cross-check: defect-route and surjectivity-route must agree on every square")
    print("selftest: monic model-change examples discriminate exact/defective; nonmonic controls refused. "
          "Prop 12.1d defect-route and surjectivity-route agree on the declared bounded path sets. "
          "Portability is DEFINED as BC-exactness here; physical deployment remains outside this example.")



if __name__ == "__main__":
    selftest()
    print()
    print("§7 portability audit (worked monic examples on declared path sets):\n")
    print(f"{'model-change':<44}{'weak PB?':<10}{'defect (D+/D-)':<22}portability")
    for r in rows():
        defect = "none" if not r["Dplus"] and not r["Dminus"] else f"{len(r['Dplus'])}+ / {len(r['Dminus'])}- orphaned"
        print(f"{r['name']:<44}{str(r['weak_pullback']):<10}{defect:<22}{r['portability']}")
    print("\nRule: no BC audit, no portability claim. Portability holds iff the model-change square is "
          "BC-exact (weak pullback); a defective square creates transport artefacts. Deployment-specific "
          "squares (toy -> simulation -> physical) remain per-deployment future work (stdlib only, -O-safe).")
