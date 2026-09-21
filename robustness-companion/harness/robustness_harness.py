"""
robustness_harness.py — finite-state witnesses for the Robustness Companion to ONTOΣ XIV.

Delivers executable witnesses for three forward results of the main bundle:
  FD-1  IE-robustness margin  m_IE  + stability under bounded perturbation
  FD-5  declaration-invariance: the IE verdict is invariant under admissible
        (strictly-increasing) reparameterisation of the (burden, capacity) ledger;
        the XIV.1 asymmetry survives (exactly under linear rescaling, bounded under bi-Lipschitz)
  FD-2  portability: an admissibility-built (ν^#-pullback) effect transports without artefact
        EXACTLY when the model-change square is Beck-Chevalley-exact (companion Prop 12.1d)

Imports the base machinery from the main bundle harness (../../harness). Uses check()
(an unconditional raise) — survives `python -O`. Deterministic. Standard library only.
A selftest() shows the checks have teeth (none is a self-confirming x==x identity).

Run:  PYTHONIOENCODING=utf-8 python3 robustness_harness.py
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "harness"))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
from fractions import Fraction as Fr
from finite_state_harness import Sub, push, family, W, S, NU, check, is_path
import beck_chevalley_check as BC

# ============================================================ FD-1 : IE-margin m_IE
# For an admissible lower trajectory γ_i:
#   u(γ) = τ_S(ν_*γ) = C_S − Φ_S(ν_*γ)   (upper budget remaining; IE wants u > 0)
#   ℓ(γ) = −τ_{S_i}(γ) = Φ_{S_i}(γ) − C_{S_i}   (lower overshoot; IE wants ℓ ≥ 0)
# IE holds iff some admissible γ has u > 0 AND ℓ ≥ 0 (lower exhausts while upper stays alive).

def ie_witnesses(up, dn, nu, max_len=3):
    out = []
    for g in dn.trajs(max_len):
        if not dn.Adm(g):
            continue
        pg = push(nu, g)
        if not is_path(up, pg):
            continue
        u = up.tau(pg)
        l = -dn.tau(g)
        if u > 0 and l >= 0:
            out.append((g, u, l))
    return out

def m_IE(up, dn, nu, max_len=3):
    """IE-robustness margin = max over IE-witnesses of min(u, ℓ).
       None -> no IE witness within max_len (global absence needs a reduction
               certificate and a sufficient horizon);
       == 0 -> IE holds but boundary-fragile (best witness has ℓ=0; u is strictly positive);
       >  0 -> IE holds robustly (both margins strictly positive)."""
    ws = ie_witnesses(up, dn, nu, max_len)
    return max((min(u, l) for (_, u, l) in ws), default=None)

def ie_verdict(up, dn, nu, max_len=3):
    m = m_IE(up, dn, nu, max_len)
    if m is None:
        return "NOT-IE"
    return "NESTED-ROBUST" if m > 0 else "NESTED-BOUNDARY"

# overshoot toy: strict Φ_i > C_i (Φ_s(s0,s1)=5 > C_s=3) -> robust IE with m_IE = 2
S_over = Sub(S.X, S.E, {("s0", "s1"): Fr(5)}, S.K, 3)

def P_fd1_margin():
    check(m_IE(W, S, NU) == 0, "toy m_IE must be 0 (boundary)")
    for n in (2, 3, 10, 100):
        Wn, Sn, nu = family(n)
        check(m_IE(Wn, Sn, nu) == 0, f"family n={n} m_IE must be 0 (boundary)")
    n = 3
    Wn, Sn, nu = family(n)
    SnM = Sub(Sn.X, Sn.E, (lambda e: Fr(2) if e[0] == "s0" else Fr(0)), Sn.K, 2)
    check(m_IE(Wn, SnM, nu) == 0, "M-variant m_IE must be 0 (boundary)")
    check(m_IE(W, S_over, NU) == 2, "overshoot toy m_IE must be 2 (robust)")
    check(ie_verdict(W, S_over, NU) == "NESTED-ROBUST")
    check(ie_verdict(W, S, NU) == "NESTED-BOUNDARY")
    return ("standard witnesses m_IE=0 (boundary: Φ_i=C_i at first crossing); "
            "strict-overshoot m_IE=2 (robust); verdict reads off sign of the margin")

def P_fd1_stability():
    """Perturb only the lower capacity C_s upward by δ on the overshoot pair (m=2).
    The margin shrinks by exactly δ: δ<m preserves IE, δ=m reaches the boundary,
    and δ>m loses it in this example. Theorem 2.3 gives the general bound analytically:
    radius m in (u, ℓ) coordinates, or m/2 in the four-scalar declaration sup-norm.
    This routine exercises the one-capacity case."""
    m = m_IE(W, S_over, NU)
    check(m == 2)
    for d in (Fr(1), Fr(3, 2), Fr(19, 10)):                 # δ < m = 2
        Sp = Sub(S.X, S.E, {("s0", "s1"): Fr(5)}, S.K, 3 + d)
        check(ie_verdict(W, Sp, NU) in ("NESTED-ROBUST", "NESTED-BOUNDARY"), f"δ={d} < m must preserve IE")
        check(m_IE(W, Sp, NU) == m - d, f"margin must shrink by exactly δ={d}")
    Sb = Sub(S.X, S.E, {("s0", "s1"): Fr(5)}, S.K, 5)        # δ = m
    check(ie_verdict(W, Sb, NU) == "NESTED-BOUNDARY", "δ = m must reach the boundary")
    Sl = Sub(S.X, S.E, {("s0", "s1"): Fr(5)}, S.K, 6)        # δ > m
    check(ie_verdict(W, Sl, NU) == "NOT-IE", "δ > m must lose IE")
    return "perturbations δ<m=2 preserve IE (margin shrinks by exactly δ); δ=m boundary; δ>m lost"

# ============================================================ FD-5 : declaration-invariance
# A reparameterisation post-composes a strictly-increasing φ on the burden FUNCTIONAL and the
# capacity: u' = φ(C_S) − φ(Φ_S(ν_*γ)),  ℓ' = φ(Φ_i(γ)) − φ(C_i). Because φ is strictly
# increasing, φ(Φ) ≥ φ(C) ⟺ Φ ≥ C, so every threshold predicate — hence the IE verdict — is
# preserved exactly. (Applying φ per-edge would only preserve thresholds for linear φ; the
# functional-level reparameterisation is the admissible class for arbitrary trajectories.)

def m_IE_reparam(up, dn, nu, phi, max_len=3):
    out = []
    for g in dn.trajs(max_len):
        if not dn.Adm(g):
            continue
        pg = push(nu, g)
        if not is_path(up, pg):
            continue
        u = phi(up.C) - phi(up.Phi(pg))
        l = phi(dn.Phi(g)) - phi(dn.C)
        if u > 0 and l >= 0:
            out.append(min(u, l))
    return max(out, default=None)

# Strictly-increasing transforms witnessing verdict-invariance (Theorem 3.2), in two senses:
#   id / scale2 / scale1/3 / square fix φ(0)=0 — ledger RE-DECLARATIONS (φ∘Φ is itself a valid substrate
#   burden: Φ of the zero-length trajectory stays 0). affine (3x+1) has φ(0)=1≠0 — a THRESHOLD-ORDER
#   transform that preserves the IE verdict but is NOT a substrate ledger (it breaks Φ(zero-traj)=0);
#   it is included to show verdict-invariance holds even outside the ledger-preserving subclass.
THRESHOLD_ORDER_PHI = {
    "id":       lambda x: x,
    "scale2":   lambda x: 2 * x,
    "scale1/3": lambda x: x / 3,
    "square":   lambda x: x * x,
    "affine":   lambda x: 3 * x + 1,
}

def P_fd5_invariance():
    """The IE verdict is invariant under every threshold-order reparameterisation φ (the ledger-preserving
       subclass {id, scale2, scale1/3, square} additionally fixes φ(0)=0 — φ∘Φ stays a valid substrate
       burden; affine 3x+1 has φ(0)=1≠0, so it is threshold-order-only, NOT a substrate-ledger re-declaration)."""
    for (up, dn, nu, base) in ((W, S_over, NU, "NESTED-ROBUST"), (W, S, NU, "NESTED-BOUNDARY")):
        for name, phi in THRESHOLD_ORDER_PHI.items():
            m = m_IE_reparam(up, dn, nu, phi)
            v = "NOT-IE" if m is None else ("NESTED-ROBUST" if m > 0 else "NESTED-BOUNDARY")
            check(v == base, f"reparam {name}: verdict must stay {base}, got {v}")
    return ("IE verdict invariant under {id, 2x, x/3, x², 3x+1} on both the robust (overshoot) "
            "and boundary (toy) pairs — structure forces the verdict, not the chosen ledger")

def P_fd5_gap():
    """The XIV.1 normalised asymmetry survives reparameterisation (Theorem 3.3): linear rescaling
    preserves the gap EXACTLY; any admissible (strictly-increasing) phi keeps an IE-witnessing
    asymmetry (gap > 1, never inverts).

    Teeth note: on the CANONICAL toy event Phi_s = C_s = 3 (the IE witness saturates), the lower
    ratio phi(ps)/phi(cs) = phi(3)/phi(3) = 1 for ANY phi, so a nonlinear 'gap >= 1' test there is
    a tautology (g = phi(cw)/phi(pw)). The nonlinear branch is therefore exercised on a NON-
    DEGENERATE IE-witnessing event -- the strict-overshoot pair S_over (Phi_s = 5 > C_s = 3, lower
    ratio 5/3 > 1, in scope of Theorem 3.3(ii)) -- where the transported gap is pinned to its EXACT
    value, so a mis-applied phi (e.g. phi on the ratio instead of on Phi and C separately) is caught.
    The 'g > 1' assertion is Theorem 3.3(ii) itself (holds for every increasing phi on an IE-
    witnessing event); the teeth live in the exact-value checks, not in that inequality."""
    pw, cw = Fr(W.Phi(("w0", "w1"))), Fr(W.C)                               # 1, 20
    ps, cs = Fr(S.Phi(("s0", "s1"))), Fr(S.C)                               # 3, 3 (saturated canonical toy)
    base = (ps / cs) / (pw / cw)                                            # = 20
    check(base == 20, "toy designated-event gap must be 20 (Prop 7.3 anchor) — falsifiable by any C/burden mutation")
    for name, phi in (("id", lambda x: x), ("scale2", lambda x: 2 * x), ("scale1/3", lambda x: x / 3)):
        g = (phi(ps) / phi(cs)) / (phi(pw) / phi(cw))
        check(g == base, f"linear reparam {name} must preserve the gap exactly (= {base}), got {g}")
    # --- non-vacuous nonlinear branch: NON-DEGENERATE IE-witnessing event (over-saturated S_over) ---
    ops, ocs = Fr(S_over.Phi(("s0", "s1"))), Fr(S_over.C)                   # 5, 3 -> lower ratio 5/3 > 1
    obase = (ops / ocs) / (pw / cw)                                         # = (5/3)/(1/20) = 100/3
    check(obase == Fr(100, 3), "overshoot designated-event gap must be 100/3 — falsifiable by any value mutation")
    for name, phi, want in (("square", lambda x: x * x, Fr(10000, 9)),
                            ("affine", lambda x: 3 * x + 1, Fr(122, 5))):
        g = (phi(ops) / phi(ocs)) / (phi(pw) / phi(cw))
        check(g == want, f"nonlinear reparam {name} on over-saturating IE-witnessing event must equal EXACT {want}, got {g}")
        check(g > 1, f"nonlinear reparam {name}: Theorem 3.3(ii) asymmetry must survive (gap > 1), got {g}")
    return ("linear reparam preserves the asymmetry exactly (gap = 20 on the toy); on a non-degenerate "
            "IE-witnessing event (overshoot pair, lower ratio 5/3 > 1) nonlinear strictly-increasing "
            "reparam keeps gap > 1 with exact transported values (square = 10000/9, affine = 122/5) "
            "— non-vacuous teeth (exact values), not phi(C)/phi(C)")

# ============================================================ FD-2 : portability
# An admissibility-built (ν^#-pullback) effect transports without artefact across a model-change
# square iff the two transport routes ∃_{f_i}∘ν^# and ν'^#∘∃_{f_S} agree on every upper predicate
# (both BC defects empty) — which, by companion Prop 12.1d, is exactly BC-exactness (φ surjective,
# weak pullback). Portability ⟺ BC-exact. (Reuses the bundle's beck_chevalley witness; no duplication.)

def P_fd2_portability():
    BC.check_fixture_scopes()
    for name, sq, _ in BC.NESTED_SQUARES:
        _, _, Dp, Dm, _ = BC.analyse(sq)
        defect_free_transport = (not Dp) and (not Dm)
        surj, _ = BC.phi_surjective(sq)
        check(defect_free_transport == surj,
              f"{name}: portability (defect-free pullback-transport) must equal BC-exact (φ-surjective)")
    return ("portability (defect-free ν^#-pullback transport) == BC-exact (weak pullback) on every "
            "NestedSub fixture (identity + toy coarse-graining portable; monic merge not) — Prop 12.1d")

# ============================================================ FINITE-REDUCTION (harness completeness)
# Theorem R uses additive nonnegative edge burdens, an acyclic positive lower subgraph,
# zero lower self-loops with zero upper images, and admissibility preserved by deleting
# those loops (see ERRATA.md). It bounds finite witnesses by l+ edges, or l+ + 1 states.
# The supported selectors below are stay-in-K or a complete finite explicit set.
# General pre-safety alone does not imply deletion closure; custom burden/selector
# implementations need their own proof and are not certified by this recognizer.

def _additive_burden(sub):
    """Recognize the standard additive Sub.Phi implementation with nonnegative weights."""
    return (getattr(sub.Phi, "__func__", None) is Sub.Phi
            and all(sub.phi_edge(e) >= 0 for e in sub.E))

def in_reduction_class(dn):
    """Sufficient lower-side reduction conditions on a legitimate Sub declaration.

    Requires standard additive burden and Adm implementations, the positive-edge DAG,
    zero edges only as self-loops, and a supported selector closed under loop deletion.
    The upper-side condition is checked separately by nesting_respects_zero_loops.
    This is not a recognizer for every mathematically equivalent custom implementation.
    """
    if not _additive_burden(dn) or getattr(dn.Adm, "__func__", None) is not Sub.Adm:
        return False
    if dn.adm_kind == "explicit":
        for g in dn.adm_set:
            reduced = g[:1] + tuple(b for a, b in zip(g, g[1:])
                                    if a != b or dn.phi_edge((a, b)) != 0)
            if reduced not in dn.adm_set:
                return False
    elif dn.adm_kind != "stay_in_K":
        return False
    pos = [e for e in dn.E if dn.phi_edge(e) > 0]
    if any(a == b for (a, b) in pos):                       # positive self-loop = positive cycle
        return False
    if not all(a == b for (a, b) in dn.E if dn.phi_edge(e := (a, b)) == 0):
        return False
    adj = {}
    for (a, b) in pos:
        adj.setdefault(a, []).append(b)
    WHITE, GREY, BLACK = 0, 1, 2
    color = {}
    def dfs(u):
        color[u] = GREY
        for v in adj.get(u, []):
            c = color.get(v, WHITE)
            if c == GREY or (c == WHITE and not dfs(v)):
                return False
        color[u] = BLACK
        return True
    return all(dfs(u) for u in {a for a, _ in pos} if color.get(u, WHITE) == WHITE)

def nesting_respects_zero_loops(up, dn, nu):
    """Def 5-bis.1 clause (iii): ν maps every zero-burden lower self-loop to a declared zero-burden
    upper self-loop. This is the load-bearing hypothesis on the *upper* side that Lemma 5-bis.2 needs
    for the u-coordinate (not only ℓ) to be invariant under a zero-loop insertion: if the upper image
    self-loop carried positive burden, τ_S(ν_*γ) would change. (Lower-only in_reduction_class does NOT
    cover this — it is a property of (up, ν).) The upper burden must use the standard
    nonnegative additive implementation; an arbitrary functional needs a separate proof."""
    if not _additive_burden(up):
        return False
    f = nu if callable(nu) else nu.__getitem__
    for (a, b) in dn.E:
        if a == b and dn.phi_edge((a, b)) == 0:
            ub = (f(a), f(b))
            if ub not in up.E or up.phi_edge(ub) != 0:
                return False
    return True

def _check_reduction_scope():
    states = ["a", "b", "c"]
    edges = [("a", "b"), ("b", "b"), ("b", "c")]
    costs = {edges[0]: Fr(1), edges[1]: Fr(0), edges[2]: Fr(1)}
    g = ("a", "b", "b", "b", "c")
    windows = {g[i:j] for i in range(len(g)) for j in range(i + 1, len(g) + 1)}
    late = Sub(states, edges, costs, states, 2, adm_kind="explicit", adm_set=windows)
    check(not in_reduction_class(late), "R-SCOPE-DELETE: pre-safety without deletion closure must not certify")
    closed = Sub(states, edges, costs, states, 2, adm_kind="explicit",
                 adm_set=windows | {("a", "b", "c")})
    check(in_reduction_class(closed), "R-SCOPE-EXPLICIT: deletion-closed explicit control must certify")
    standard = Sub(states, edges, costs, states, 2)
    check(in_reduction_class(standard), "R-SCOPE-STAY: stay-in-K control must certify")
    changed = Sub(states, edges, costs, states, 2)
    changed.Phi = lambda path: Fr(len(path) - 1)  # charges the declared zero-cost loop
    check(not in_reduction_class(changed), "R-SCOPE-PHI: custom lower functional must not certify")
    check(not nesting_respects_zero_loops(changed, standard, {x:x for x in states}),
          "R-SCOPE-UPPER: custom upper functional must not certify zero-loop invariance")
    negative = Sub(states, [("a", "b")], {("a", "b"): Fr(-1)}, states, 2)
    check(not in_reduction_class(negative), "R-SCOPE-NONNEGATIVE: negative burden must not certify")
    unknown = Sub(states, edges, costs, states, 2, adm_kind="custom")
    check(not in_reduction_class(unknown), "R-SCOPE-KIND: unknown selector must not certify")
    changed = Sub(states, edges, costs, states, 2)
    changed.Adm = lambda path: path in windows
    check(not in_reduction_class(changed), "R-SCOPE-ADM: custom selector must not certify")


def P_finite_reduction():
    """Compare m_IE above the reduction bound on the named in-class objects.
    Its sign/absence also determines IE; no separate cost-projection check is run.
    The positive-cycle control shows why the acyclicity hypothesis matters."""
    _check_reduction_scope()
    # In-class: m_IE stable for max_len >= 2 (longest positive simple path = 1 on toy/family/overshoot).
    # The family stability is also the R1 witness: zero-burden self-loop extensions (s_k,s_k)=0 are
    # valid same-value IE witnesses (upper (w_k,w_k)=0 too), so they add no new (u, l) pair.
    for name, up, dn, nu in (("toy", W, S, NU), ("family n=3", *family(3)),
                             ("family n=10", *family(10)), ("overshoot", W, S_over, NU)):
        check(in_reduction_class(dn), f"{name}: lower must be in the reduction class")
        check(nesting_respects_zero_loops(up, dn, nu),
              f"{name}: ν must map zero lower self-loops to zero upper self-loops (Def 5-bis.1 (iii))")
        base = m_IE(up, dn, nu, max_len=2)
        for L in (3, 4, 6, 8):
            check(m_IE(up, dn, nu, max_len=L) == base,
                  f"{name}: m_IE must be stable for max_len>=2 (changed at L={L}) — finite-reduction")
    # Teeth: acyclicity is LOAD-BEARING. A positive lower 2-cycle (OUT of class) makes m_IE grow with
    # the length bound (full-path overshoot unbounded) — bounded enumeration is then incomplete.
    Cyc = Sub(["c0", "c1"], [("c0", "c1"), ("c1", "c0")],
              {("c0", "c1"): Fr(1), ("c1", "c0"): Fr(1)}, ["c0", "c1"], 3)
    U2 = Sub(["d0", "d1"], [("d0", "d1"), ("d1", "d0")],
             {("d0", "d1"): Fr(1, 100), ("d1", "d0"): Fr(1, 100)}, ["d0", "d1"], 10)
    nu2 = {"c0": "d0", "c1": "d1"}
    check(not in_reduction_class(Cyc), "Cyc (positive 2-cycle) must be OUT of the reduction class")
    # The class bound L* = l+ + 1 does NOT certify out of class: m_IE keeps changing past L*
    # (non-stabilisation), so no skeleton-computable bound is guaranteed. It need NOT grow without
    # bound — here it saturates (capped by the shrinking upper budget u); what fails is stabilisation
    # AT the class bound. The teeth show non-stabilisation across three bounds at/just past L*.
    m3, m5, m7 = (m_IE(U2, Cyc, nu2, max_len=L) for L in (3, 5, 7))
    check(m3 is not None and m3 < m5 < m7,
          "teeth: out-of-class positive cycle must NOT stabilise at the class bound (m_IE@3 < @5 < @7)")
    return ("Theorem R: m_IE stable for max_len>=2 on toy, family (n=3,10), overshoot "
            "(in-class: additive nonnegative burdens, deletion-closed Adm, acyclic positive subgraph, "
            "zero self-loops + ν zero-loop-respecting; family "
            "stability = R1 zero-loop irrelevance); the acyclicity hypothesis is load-bearing — a "
            "positive lower cycle (out of class) does NOT stabilise at the class bound (m_IE@3<@5<@7), "
            "so bounded enumeration certifies only in-class")

# ============================================================ teeth / mutation selftest
def selftest():
    def need(cond, msg):
        if not cond:
            raise AssertionError(msg)
    # m_IE has teeth: boundary pair must NOT read robust; overshoot must read robust
    need(m_IE(W, S, NU) == 0, "selftest: toy must be boundary (0)")
    need(m_IE(W, S_over, NU) == 2, "selftest: overshoot must be robust (2)")
    # FD-5 invariance is NON-vacuous: a DECREASING (non-admissible) reparameterisation flips the
    # verdict — so the invariance claim genuinely depends on φ being order-preserving.
    flipped = m_IE_reparam(W, S_over, NU, lambda x: -x)
    need(flipped is None or flipped <= 0, "selftest: a non-admissible (decreasing) reparam must NOT read robust")
    # FD-2 is NON-vacuous: the defect-free predicate has both an exact and a defective square.
    verdicts = []
    for _, sq, _ in BC.NESTED_SQUARES:
        _, _, Dp, Dm, _ = BC.analyse(sq)
        verdicts.append((not Dp) and (not Dm))
    need(any(verdicts) and not all(verdicts), "selftest: portability check must see BOTH portable and non-portable squares")
    # Finite-reduction is NON-vacuous: the reduction-class predicate separates the acyclic toy from a
    # positive cycle, and that separation is exactly what makes m_IE stable (certificate) vs growing.
    cyc = Sub(["c0", "c1"], [("c0", "c1"), ("c1", "c0")], {("c0", "c1"): Fr(1), ("c1", "c0"): Fr(1)}, ["c0", "c1"], 3)
    need(in_reduction_class(S) and not in_reduction_class(cyc),
         "selftest: reduction-class predicate must separate the acyclic toy from a positive cycle")
    # nesting_respects_zero_loops (Def 5-bis.1 (iii)) is LOAD-BEARING, not vacuously True: a zero lower
    # self-loop mapped to a POSITIVE upper self-loop must be REJECTED (its teeth are exhibited, not asserted).
    dn_z = Sub(["z0", "z1"], [("z0", "z1"), ("z1", "z1")], {("z0", "z1"): Fr(1), ("z1", "z1"): Fr(0)}, ["z0", "z1"], 3)
    up_z = Sub(["u0", "u1"], [("u0", "u1"), ("u1", "u1")], {("u0", "u1"): Fr(1), ("u1", "u1"): Fr(1)}, ["u0", "u1"], 10)
    need(not nesting_respects_zero_loops(up_z, dn_z, {"z0": "u0", "z1": "u1"}),
         "selftest: nesting_respects_zero_loops must REJECT a zero lower self-loop mapped to a positive upper self-loop")
    need(nesting_respects_zero_loops(W, S, NU),
         "selftest: nesting_respects_zero_loops must hold on the toy (no zero lower self-loop to violate)")
    print("selftest: m_IE / FD-5 invariance / FD-2 portability / finite-reduction / nesting-zero-loop all have teeth (non-vacuous).")

PROPS = [("FD-1 margin", P_fd1_margin), ("FD-1 stability", P_fd1_stability),
         ("FD-5 invariance", P_fd5_invariance), ("FD-5 gap", P_fd5_gap),
         ("FD-2 portability", P_fd2_portability), ("finite-reduction (Thm R)", P_finite_reduction)]

if __name__ == "__main__":
    selftest()
    ok = 0
    for name, fn in PROPS:
        msg = fn(); ok += 1
        print(f"[PASS] {name}: {msg}")
    print(f"\n{ok}/{len(PROPS)} robustness witnesses verified (FD-1 / FD-5 / FD-2 / finite-reduction Thm R); stdlib only, survives -O.")
