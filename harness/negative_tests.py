"""
negative_tests.py — FAIL-harness (negative controls) for the ONTOΣ XIV finite-state model.

Companion to finite_state_harness.py. Where the main harness checks that the
DECLARED witnesses PASS the criteria (9/9), this file checks that the criteria
correctly REJECT malformed cases — i.e. that the discriminators have teeth and do
not accept everything. Each NC constructs a deliberately-bad instance and verifies
the relevant predicate returns its reject verdict. A green run means: the criteria
are non-vacuous (they exclude bad cases), not merely that one hand-built witness
happens to pass.

Standard library only. Uses check() (unconditional raise) from the main harness, so
the controls are NOT stripped under `python -O`.

Run:  python3 negative_tests.py     (7/7 negative controls correctly REJECT)
"""
from fractions import Fraction as Fr
from finite_state_harness import Sub, push, check, W, S, is_injective, theorem6_bound_holds

def rejects(label, criterion_holds):
    """A negative control passes iff the criterion does NOT hold on the bad case
    (i.e. the criterion correctly rejects it). If a bad case were accepted, this
    raises — exposing a toothless criterion."""
    check(not criterion_holds, f"{label}: bad case was NOT rejected (criterion has no teeth)")
    return f"[REJECTED] {label}"

def _localisation_square_commutes(ell_source, ell_target, effects_map, internal_map):
    """The §4.3 compatibility equation on supplied finite pointed maps.

    Inputs here are the explicit, basepoint-preserving maps below. This helper
    checks the square, not the underlying Sub-morphism or a whole category.
    """
    return all(ell_target[effects_map[e]] == internal_map[h]
               for e, h in ell_source.items())

# Finite edge-event restriction of the §7.1 toy, with None as the basepoint.
# The two extensions differ at (w0,w1); all other declared events are unresolved.
# This one disagreement obstructs the identity lift in Theorem 3 (§4.4).
_ELL_SOURCE = {None: None, **{e: None for e in W.E if W.Adm(e)}}
_ELL_SOURCE[("w0", "w1")] = "h1"
_ELL_TARGET = {e: None for e in _ELL_SOURCE}

# NC1 — non-injective ν must fail the monic / injective-state-map requirement (Definition 2.2).
def NC1():
    nu_bad = {"s0": "w0", "s1": "w0"}                     # both lower states -> same upper state
    injective = is_injective(nu_bad)                      # SAME production criterion P1 uses (no inline restatement)
    return rejects("NC1 non-injective nu (Def 2.2 monic)", injective)

# NC2 — K-preservation must fail when ν pushes an admissible lower trajectory to a REAL
# upper edge that nonetheless leaves K_w = {w0,w1,w2} (Definition 2.2 AdmDyn-morphism).
# Target chosen so is_path PASSES (the edge (w2,w3) exists) and the rejection is via the
# stay-in-K selector specifically — keeping NC2 (K-property) and NC7 (edge-path property)
# as cleanly separated malformed-ν classes.
def NC2():
    nu_bad = {"s0": "w2", "s1": "w3"}                     # (w2,w3) IS an edge; w3 is OUTSIDE K_w
    g = ("s0", "s1")                                      # admissible lower trajectory
    preserves = W.Adm(push(nu_bad, g))                    # pushes to (w2,w3): real edge, w3 not in K_w
    return rejects("NC2 non-K-preserving nu (Def 2.2 stay-in-K)", preserves)

# NC3 — Theorem 6 admissible-overhead bound must reject M > C - Phi^(X): the §7.1 toy at
# C_s = 3 cannot admit a one-unit M overhead (exactly the violation P6 flags).
def NC3():
    e_dn = ("s0", "s1")
    M = Fr(1)
    bound_holds = theorem6_bound_holds(M, S.C, S.Phi(e_dn))  # SAME production criterion P6 uses; C_s=3 -> False
    return rejects("NC3 M-overhead bound (Theorem 6) at C_s=3", bound_holds)

# NC4 — a non-exhausting lower event must NOT be accepted as an IE witness:
# Definition 3.1 requires tau_i <= 0 at first crossing.
def NC4():
    g0 = ("s0",)                                          # zero-length: Phi_s = 0, tau_s = 3 > 0
    lower_exhausted = (S.tau(g0) <= 0)                    # must be False (budget intact)
    return rejects("NC4 non-exhausting event as IE witness (Def 3.1)", lower_exhausted)

# NC5 — post-hoc capacity revision is inadmissible (Remark 2.7 sealing rule). The IE witness
# (s0,s1) exhausts at the SEALED C_s = 3 (Phi_s = 3 -> tau = 0). A forbidden post-hoc inflation
# to C_s = 6 DESTROYS that sealed witness (tau = 6-3 = 3 > 0, no longer exhausts). The control
# confirms the inflated reading does NOT exhaust, so the IE verdict is capacity-dependent and a
# retroactive C-bump cannot be passed off as the sealed verdict — only sealed C_s = 3 is admissible.
def NC5():
    e_dn = ("s0", "s1")                                   # Phi_s = 3; exhausts at sealed C_s = 3 (tau = 0)
    S_inflated = Sub(S.X, S.E, S.phi_edge, S.K, 6)        # forbidden post-hoc revision C_s: 3 -> 6
    exhausts_under_inflated = (S_inflated.tau(e_dn) <= 0) # tau = 6-3 = 3 > 0 -> sealed IE witness destroyed
    return rejects("NC5 post-hoc capacity inflation destroys the sealed IE witness (Remark 2.7)", exhausts_under_inflated)

# NC6 — with the bare §7.1 pair fixed, its identity induces identity maps on
# Effects and Internal. It cannot lift between the two localisation extensions:
# ell_target o id_Effects != id_Internal o ell_source (§4.3 / Theorem 3).
def NC6():
    effects_id = {e: e for e in _ELL_SOURCE}
    internal_id = {None: None, "h1": "h1"}
    result = rejects("NC6.identity-nonlift",
                     _localisation_square_commutes(_ELL_SOURCE, _ELL_TARGET,
                                                   effects_id, internal_id))
    check(_localisation_square_commutes(_ELL_SOURCE, _ELL_SOURCE,
                                        effects_id, internal_id),
          "NC6.identity-control: the identity on one extension must commute")
    # An unequal pair of localisation maps CAN commute with nonidentity maps.
    # This is a control of the pointed-square predicate, not a claim that these
    # maps have been realised as another NestedSub morphism.
    source = {None: None, "e1": "h1", "e2": "h2"}
    target = {None: None, "e1": "h3", "e2": "h2"}
    effects = {None: None, "e1": "e2", "e2": "e1"}
    internal = {None: None, "h1": "h2", "h2": "h3", "h3": "h1"}
    check(_localisation_square_commutes(source, target, effects, internal),
          "NC6.nonidentity-control: unequal localisation maps can form a commuting square")
    return result + " (Thm 3 square; compatible identity and nonidentity controls pass)"

# NC7 — injective ν that stays INSIDE K_w but maps a lower edge to a NON-edge of the upper
# skeleton: (s0,s1) -> (w0,w2), with (w0,w2) not in W.E though w0,w2 in K_w. A stay-in-K-only
# check wrongly accepts it; the is_path guard (Definition 2.1: Adm is a predicate on
# edge-paths) rejects. This is precisely the malformed-ν class NC2 does NOT catch — the
# edge-preservation gap (in-K but not an edge-path); the negative controls have teeth on it.
def NC7():
    nu_bad = {"s0": "w0", "s1": "w2"}                     # injective; w0, w2 both in K_w
    g = ("s0", "s1")
    pg = push(nu_bad, g)                                  # = ("w0","w2"); ("w0","w2") not in W.E
    preserves_dynamics = W.Adm(pg)                        # must be False, via the is_path guard
    return rejects("NC7 non-trajectory-preserving nu (in-K but not an edge-path)", preserves_dynamics)

NEG = [("NC1 non-injective nu", NC1), ("NC2 K-not-preserved", NC2),
       ("NC3 M-overhead bound", NC3), ("NC4 non-exhausting IE", NC4),
       ("NC5 post-hoc capacity", NC5), ("NC6 identity does not lift", NC6),
       ("NC7 nu maps edge to non-edge", NC7)]
if __name__ == "__main__":
    import sys; sys.stdout.reconfigure(encoding='utf-8')
    ok = 0
    for name, fn in NEG:
        print(fn()); ok += 1
    print(f"\n{ok}/{len(NEG)} negative controls correctly REJECT the malformed case "
          f"(criteria have teeth; stdlib only, survives -O).")
