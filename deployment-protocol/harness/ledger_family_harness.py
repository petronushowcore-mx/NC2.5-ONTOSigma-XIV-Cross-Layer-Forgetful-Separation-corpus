r"""
ledger_family_harness.py — cross-observable ledger-family stress test (NEW deployment-side node).

FD-5 (robustness companion §3) shows the IE verdict is invariant under a strictly-increasing
REPARAMETERISATION of ONE declared ledger. This harness addresses the strictly stronger, distinct
question beyond FD-5: is the verdict robust under a FAMILY of genuinely DIFFERENT
physical observables used as the lower burden — length, divergence, coherence-loss,
connectivity-loss, entropy — that are NOT reparametrisations of one another?

HONEST SCOPE (do not overclaim):
  * The deliverable is a NEGATIVE result: the IE verdict is NOT observable-free. There exist
    (witness, reference) configurations on which different observables give different verdicts.
  * We demonstrate ONE genuine rank-incomparability via a rank reversal: length and entropy rank-reverse,
    so NO strictly-increasing reparameterisation (the FD-5 kind) carries one to the other — which is
    exactly what makes the family strictly beyond an FD-5 reparametrisation. (A rank reversal rules out a
    strictly-increasing map, NOT a decreasing one; the claim is "no FD-5-kind reparameterisation", not
    the stronger "no monotone map".) This is "rank-incomparable", NOT statistical or
    categorical independence (no ⊥ claim). The other observables are NOT shown pairwise-incomparable;
    on the worked witnesses length, coherence, connectivity co-move, and divergence passes only by a
    numerical tie under the `>=` threshold convention.
  * The split is REFERENCE-AND-THRESHOLD-ENGINEERED: capacities are pinned at the entropy-maximising
    reference and applied with per-observable `>=` thresholding. The honest claim is therefore narrow
    — under THIS reference and thresholding the verdict splits, which suffices to show the verdict is
    not observable-free; it is NOT a free-standing structural fact, and entropy is NOT singled out
    (its flip is a property of the entropy-maximising reference). Which observables disagree is
    witness-and-reference dependent (two witnesses give different disagreeing sets).

These observables are general trajectory FUNCTIONALS (entropy, divergence are not edge-additive),
so this works one level above the edge-additive Sub burden model. The upper substrate is held
fixed-and-surviving (XIV.1 cheap-upper regime), isolating the single varied quantity: the lower
burden observable. "IE here" therefore means only "lower overshoots its own pre-declared threshold
(upper assumed surviving)" — the lower half of the IE test, not the full discriminator.

check()-based (survives `python -O`), deterministic, standard library only.
Run:  PYTHONIOENCODING=utf-8 python3 ledger_family_harness.py
"""
import os, sys, math
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "harness"))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
from finite_state_harness import check

# --- lower substrate on a line 0..3; trajectories are state tuples ----------------------
def phi_len(g):  return len(g) - 1                                          # steps
def phi_div(g):  return max(abs(x - g[0]) for x in g)                       # max divergence from start
def phi_coh(g):  return sum(1 for i in range(len(g) - 1) if g[i] != g[i + 1])  # decoherence (state-changes)
def phi_conn(g): return len({(g[i], g[i + 1]) for i in range(len(g) - 1)})    # distinct edges traversed
def phi_ent(g):                                                            # entropy of visit distribution (nats)
    # NB: phi_ent is NOT monotone under trajectory extension — repetition can LOWER it (e.g. (0,1,2,3) has
    # higher entropy than (0,1,2,3,3)). It therefore does NOT satisfy the Phi-axiom (monotone irreversible
    # burden); it is used here strictly as a cross-observable STRESS observable (a general trajectory
    # functional probing observable-choice robustness), NOT as an admissible Phi-ledger / substrate burden.
    c = Counter(g); n = len(g)
    return -sum((k / n) * math.log(k / n) for k in c.values())

OBSERVABLES = [("len", phi_len), ("div", phi_div), ("coh", phi_coh),
               ("conn", phi_conn), ("ent", phi_ent)]

GAMMA_CRIT = (0, 1, 2, 3)                 # pre-declared critical reference (the entropy-maximising run)
GAMMA_W    = (0, 1, 2, 3, 2, 1, 0)        # witness 1: spreads out AND returns (longer; revisits)
GAMMA_W2   = (0, 1, 0, 1, 0, 1)           # witness 2: oscillates near home (long; low divergence)

# capacities pinned at the critical reference, each in its own observable's units
CAP = {name: f(GAMMA_CRIT) for name, f in OBSERVABLES}

def lower_threshold_pass(name, f, gamma_w, upper_survives=True):
    """'IE here' = the lower overshoots its own pre-declared collapse threshold (CAP = observable at
       the critical reference) while the upper is assumed surviving. Lower half of the IE test only."""
    return upper_survives and (f(gamma_w) >= CAP[name] - 1e-12)

def verdict_family(fam, gamma_w):
    cap = {n: f(GAMMA_CRIT) for n, f in fam}
    return [(f(gamma_w) >= cap[n] - 1e-12) for n, f in fam]

def boundary(gamma_w):
    return [n for (n, f) in OBSERVABLES if not lower_threshold_pass(n, f, gamma_w)]

def table(gamma_w):
    return [(n, round(f(gamma_w), 4), round(CAP[n], 4), lower_threshold_pass(n, f, gamma_w)) for n, f in OBSERVABLES]


def selftest():
    # TEETH 1 — ONE genuine independence: a rank reversal proves no strictly-increasing reparameterisation
    # (the FD-5 kind) relates len and ent, so the family is strictly beyond an FD-5 reparametrisation of one
    # ledger. (Rules out an increasing map, not a decreasing one — "no FD-5-kind reparam", not "no monotone
    # map". Only this pair is claimed rank-incomparable; len/coh/conn co-move on these witnesses.)
    check(phi_len(GAMMA_W) > phi_len(GAMMA_CRIT), "len must rank W above crit")
    check(phi_ent(GAMMA_W) < phi_ent(GAMMA_CRIT),
          "ent must rank W BELOW crit — a rank reversal vs len, so no strictly-increasing (FD-5-kind) reparam relates them")

    # TEETH 2 — the cross-observable verdict SPLITS on a genuine witness (non-vacuous): at least one
    # observable passes and at least one flips. This is FAILABLE — it would NOT split if the family
    # were monotone-related (cf. the reparam family below, which never splits). NOTE: reference-as-
    # witness trivially ties every threshold by construction — lower_threshold_pass(.,GAMMA_CRIT) = f(crit) >=
    # f(crit) - eps is always True — so "reference gives no split" is NOT used as a test (it cannot
    # fail); the failable content is the SPLIT on W plus the reparam-vs-cross-observable contrast.
    vW = verdict_family(OBSERVABLES, GAMMA_W)
    check(any(vW) and not all(vW),
          "witness W must SPLIT (both a passing band and a disagreeing member) — verdict not observable-free")

    # TEETH 3 — which observables disagree is CONFIG-DEPENDENT: two witnesses give DIFFERENT boundary
    # sets, so entropy is not intrinsically the odd-one-out. (W -> {ent}; W2 -> {div, conn, ent}.)
    bW, bW2 = boundary(GAMMA_W), boundary(GAMMA_W2)
    check(bW == ["ent"], f"W boundary must be {{ent}} for this config, got {bW}")
    check(set(bW2) == {"div", "conn", "ent"}, f"W2 boundary must be {{div,conn,ent}}, got {bW2}")
    check(bW != bW2, "the disagreeing set must DIFFER between witnesses (boundary is config-dependent)")

    # NOTE (M4 honesty) — div passes on W only by a tie: div(W) == cap. Record it so the 'band' is
    # not oversold as four robust independent passes.
    check(phi_div(GAMMA_W) == CAP["div"], "div passes on W only by equality (a tie), not a margin")

    # MUTATION — a pure-reparam family of ONE observable all-agrees (the FD-5 case, vacuous).
    reparam_fam = [("len", phi_len), ("2*len", lambda g: 2 * phi_len(g)), ("len^2", lambda g: phi_len(g) ** 2)]
    check(all(verdict_family(reparam_fam, GAMMA_W)),
          "a monotone-reparam family must all-agree (the FD-5 case — no new content)")
    check(any(vW) and not all(vW),
          "the genuine cross-observable family must SPLIT (content strictly beyond FD-5)")

    print("selftest: cross-observable family has teeth — one genuine rank-incomparability (len/ent "
          "rank reversal, NOT ⊥-independence), verdict splits and is observable-dependent, boundary is "
          "config-dependent (W→{ent}, W2→{div,conn,ent}), div passes by a `>=` tie, reparam family "
          "vacuous (FD-5). Split is reference-and-threshold-engineered (narrow honest claim).")


if __name__ == "__main__":
    selftest()
    print()
    print(f"critical reference γ_crit = {GAMMA_CRIT}  (entropy-maximising run; capacities pinned here)")
    for label, g in (("γ_W ", GAMMA_W), ("γ_W2", GAMMA_W2)):
        print(f"\nwitness {label} = {g}")
        print(f"  {'observable':<8}{'Φ(γ)':>10}{'C=Φ(γ_crit)':>14}{'lower≥C?':>8}")
        for name, w, cap, ok in table(g):
            print(f"  {name:<8}{w:>10}{cap:>14}{('PASS' if ok else 'flip'):>8}")
        print(f"  disagreeing set: {boundary(g)}")
    print("\nHonest reading: under THIS reference and `>=` thresholding the IE verdict splits across "
          "observables — enough to show it is NOT observable-free, but the split is reference-and-"
          "threshold-engineered, not a free-standing structural fact. Strictly stronger than FD-5 via "
          "one genuine rank-incomparability (len/ent, NOT ⊥-independence). It does NOT single out "
          "entropy (its flip is a property of the entropy-maximising reference); div passes on γ_W only "
          "by a `>=` tie. The deliverable is the narrow negative result.")
