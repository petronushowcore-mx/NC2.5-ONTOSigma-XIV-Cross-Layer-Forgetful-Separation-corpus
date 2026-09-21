r"""
beck_chevalley_check.py — finite-state Beck-Chevalley defect witness for the cross-layer
adjoint triple of the companion (Theorem 11; Proposition 12.1a of section 12.1-bis).

Theorem 11 gives the cross-layer adjoint triple  exists^nu -| nu^#  -| forall^nu  along ONE
nesting nu. The named NestedSub fixtures illustrate a morphism square (Definition 2.4);
separate general-function controls and the random sweep do not require injective nestings:

        S_i --nu--> S
        |f_i         |f_S
        S'_i --nu'--> S'        (commuting: nu' o f_i = f_S o nu)

Two lax Beck-Chevalley inclusions ALWAYS hold (Proposition 12.1a, proven by square
commutativity alone):

    (exists)  exists_{f_i}(nu^# P)  subset  nu'^#(exists_{f_S} P)
    (forall)  nu'^#(forall_{f_S} P) subset  forall_{f_i}(nu^# P)

The square is BC-exact iff both are equalities for every upper predicate P. The two defects

    D+ (P) = nu'^#(exists_{f_S} P) \ exists_{f_i}(nu^# P)   false-positive lower admissibility
                                                            (transport CREATES an allowance
                                                            with no real lower source witness)
    D- (P) = forall_{f_i}(nu^# P) \ nu'^#(forall_{f_S} P)   false-negative
                                                            (transport DROPS a certification
                                                            that holds on the direct route)

are the obstruction to exactness. This is the cross-layer instance of the Beck-Chevalley
condition the schema paper registers as an open slot (Operator-Mobility, section 6 item 6):
not BC-exactness in general (defective squares exist, below), but a defect-controlled
partial law.

The functors operate on predicates of WELL-FORMED edge-paths: this witness builds its path
universe constructively via paths() below, so every predicate ranges over genuine edge-paths
and both comparison routines use the SAME four supplied universes. They may be full path
universes or restricted admissible universes, but must not mix the two (see ERRATA.md).
For the cyclic toy the displayed universes are bounded, not all finite paths. This is the same edge-path
well-formedness the main harness enforces by the is_path guard (Definition 2.1; cf.
negative_tests NC7) — there predicates are checked rather than built constructively.

stdlib only; uses check() (survives `python -O`); deterministic; < 1 s.
Run:  python3 beck_chevalley_check.py
"""
import itertools, sys
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
from finite_state_harness import check, is_injective

def paths(states, edges, max_len=1):
    """Edge-path universe: single states + edge-paths up to max_len edges."""
    out = [(s,) for s in states]
    frontier = list(out)
    for _ in range(max_len):
        frontier = [t + (b,) for t in frontier for (a, b) in edges if a == t[-1]]
        out += frontier
    return out

def img(fmap, U):                       # exists_f : direct image of a path-set
    return {tuple(fmap[s] for s in t) for t in U}
def preim(fmap, P, dom):                # f^# : preimage along the pushforward
    return {t for t in dom if tuple(fmap[s] for s in t) in P}
def forall(fmap, Q, dom, cod):          # forall_f : b in result iff f_*^{-1}(b) subset Q (vacuous if empty)
    return {b for b in cod if all(t in Q for t in dom if tuple(fmap[s] for s in t) == b)}

def analyse(sq):
    """Compute over EVERY upper predicate P: the two lax inclusions (must hold) and the
    union of both defects (the obstruction to exactness). Returns
    (incl_exists_ok, incl_forall_ok, Dplus_union, Dminus_union, witness)."""
    Si, S, Sip, Sp = sq["Si"], sq["S"], sq["Sip"], sq["Sp"]
    nu, fS, fi, nup = sq["nu"], sq["fS"], sq["fi"], sq["nup"]
    # commutation of the square on every lower path
    for t in Si:
        left  = tuple(nup[s] for s in tuple(fi[x] for x in t))
        right = tuple(fS[s]  for s in tuple(nu[x] for x in t))
        check(left == right, f"square does not commute on {t}: {left} != {right}")
    ie = iff = True
    Dp, Dm, witness = set(), set(), None
    Slist = list(S)
    for r in range(len(Slist) + 1):
        for sub in itertools.combinations(Slist, r):
            P = set(sub)
            lhs_e = img(fi, preim(nu, P, Si))
            rhs_e = preim(nup, img(fS, P), Sip)
            lhs_f = forall(fi, preim(nu, P, Si), Si, Sip)
            rhs_f = preim(nup, forall(fS, P, S, Sp), Sip)
            ie  = ie  and (lhs_e <= rhs_e)
            iff = iff and (rhs_f <= lhs_f)
            dp, dm = rhs_e - lhs_e, lhs_f - rhs_f
            if witness is None and dp:          # prefer the false-positive (D+) defect as the headline witness
                witness = (P, dp, dm)
            Dp |= dp; Dm |= dm
    return ie, iff, Dp, Dm, witness

def phi_surjective(sq):
    """Proposition 12.1d (exact-square characterisation, OP 12.1): the square is BC-exact
    iff the canonical comparison map  phi: T_i -> T x_{T'} T'_i ,  x |-> (nu_*x, f_i*x)
    is surjective (i.e. the square is a weak pullback on the trajectory universes).
    Returns (is_surjective, missed_pullback_elements)."""
    Si, S, Sip = sq["Si"], sq["S"], sq["Sip"]
    nu, fS, fi, nup = sq["nu"], sq["fS"], sq["fi"], sq["nup"]
    ap = lambda fmap, t: tuple(fmap[s] for s in t)
    pullback = {(t, y) for t in S for y in Sip if ap(fS, t) == ap(nup, y)}
    image    = {(ap(nu, x), ap(fi, x)) for x in Si}
    check(image <= pullback, "phi image must land in the pullback (square commutation)")
    return (image == pullback, pullback - image)

def phi_injective(sq):
    """Whether the comparison map phi is injective. phi surjective + injective = the square is a
    set-theoretic pullback; surjective but noninjective is possible for general functions.
    For NestedSub's injective nu, phi is already injective, so this distinction disappears.
    This tests trajectory sets, not a pullback universal property for budgeted objects."""
    Si, nu, fi = sq["Si"], sq["nu"], sq["fi"]
    ap = lambda fmap, t: tuple(fmap[s] for s in t)
    imgs = [(ap(nu, x), ap(fi, x)) for x in Si]
    return len(set(imgs)) == len(imgs)

# --------------------------------------------------------------------------- squares
# (1) EXACT control: identity square — everything is its own image.
IDENT = dict(
    Si=paths(["a", "b"], [("a", "b")]), S=paths(["a", "b"], [("a", "b")]),
    Sip=paths(["a", "b"], [("a", "b")]), Sp=paths(["a", "b"], [("a", "b")]),
    nu={"a": "a", "b": "b"}, fS={"a": "a", "b": "b"},
    fi={"a": "a", "b": "b"}, nup={"a": "a", "b": "b"})

# (2) TOY coarse-graining: merge the two nu-distinguished walker states w0,w1 -> u01; the
# swarm collapses s0,s1 -> sigma to keep the square commuting. f_i is SURJECTIVE on S'_i.
TOY_CG = dict(
    Si=paths(["s0", "s1"], [("s0", "s1")]),
    S=paths(["w0", "w1", "w2", "w3"],
            [("w0", "w1"), ("w1", "w2"), ("w2", "w0"), ("w2", "w3"), ("w3", "w3")]),
    Sip=paths(["sg"], [("sg", "sg")]),
    Sp=paths(["u01", "u2", "u3"],
             [("u01", "u01"), ("u01", "u2"), ("u2", "u01"), ("u2", "u3"), ("u3", "u3")]),
    nu={"s0": "w0", "s1": "w1"},
    fS={"w0": "u01", "w1": "u01", "w2": "u2", "w3": "u3"},
    fi={"s0": "sg", "s1": "sg"},
    nup={"sg": "u01"})

# GENERAL-FUNCTION control (noninjective nup), not a NestedSub square.
# (3) NON-PULLBACK merging square: upper merge x,y -> m, with a lower-target state q that has
# NO f_i-preimage. q is an orphan lower-target STATE; the single lower a covers only (x,p), so
# the pullback {(x,p),(x,q),(y,p),(y,q)} has three orphaned PAIRS (x,q),(y,p),(y,q) -> defect.
MERGE = dict(
    Si=paths(["a"], []), S=paths(["x", "y"], []),
    Sip=paths(["p", "q"], []), Sp=paths(["m"], []),
    nu={"a": "x"}, fS={"x": "m", "y": "m"}, fi={"a": "p"}, nup={"p": "m", "q": "m"})

# (4) WEAK-PULLBACK-NOT-STRICT: phi surjective (BC-exact) but NOT injective — two lower states
# a, a2 collapse onto the single pullback element (x, p). This is a GENERAL-FUNCTION control:
# noninjective nu excludes it from NestedSub, whose comparison is automatically injective.
WEAK_PB = dict(
    Si=paths(["a", "a2"], []), S=paths(["x"], []),
    Sip=paths(["p"], []), Sp=paths(["m"], []),
    nu={"a": "x", "a2": "x"}, fS={"x": "m"},
    fi={"a": "p", "a2": "p"}, nup={"p": "m"})

# GENERAL-FUNCTION control (noninjective nup), not a NestedSub square.
# (5) MULTI-ORPHAN merge: a genuinely RICHER defect than MERGE — THREE upper states x,y,z and THREE
# lower-targets p,q,r all collapse to m, while the single lower a covers only (x,p). The pullback has
# 3×3 = 9 elements; φ's image is {(x,p)}, so EIGHT pullback pairs are orphaned (vs MERGE's three).
# A structurally distinct, strictly larger BC-defective shape for the regression library.
MULTI_ORPHAN = dict(
    Si=paths(["a"], []), S=paths(["x", "y", "z"], []),
    Sip=paths(["p", "q", "r"], []), Sp=paths(["m"], []),
    nu={"a": "x"}, fS={"x": "m", "y": "m", "z": "m"}, fi={"a": "p"}, nup={"p": "m", "q": "m", "r": "m"})

# Monic defective square: the upper state y has no lower-source representative.
# All four skeletons are discrete; Adm contains all paths, Phi=0, C=1. Thus both
# horizontal maps are Sub-morphisms and both nesting maps are injective.
MONIC_MERGE = dict(
    Si=paths(["a"], []), S=paths(["x", "y"], []),
    Sip=paths(["p"], []), Sp=paths(["m"], []),
    nu={"a": "x"}, fS={"x": "m", "y": "m"}, fi={"a": "p"}, nup={"p": "m"})

# IDENT and TOY_CG also admit a zero-burden/all-paths/C=1 completion on the
# graphs listed above. TOY_CG calculations enumerate only the displayed horizon.
NESTED_SQUARES = [("identity (NestedSub exact control)", IDENT, "exact"),
                  ("toy coarse-graining (NestedSub bounded paths)", TOY_CG, "report"),
                  ("monic upper merge (NestedSub defective control)", MONIC_MERGE, "defective")]
GENERAL_SQUARES = [("general weak pullback, noninjective nu", WEAK_PB, "exact"),
                   ("general non-pullback merge, noninjective nup", MERGE, "defective"),
                   ("general multi-orphan merge, noninjective nup", MULTI_ORPHAN, "defective")]
SQUARES = NESTED_SQUARES + GENERAL_SQUARES

def has_injective_nestings(sq):
    """Check only the two state-map injectivity conditions; not complete object typing."""
    return is_injective(sq["nu"]) and is_injective(sq["nup"])

def check_fixture_scopes():
    """Keep the named monic fixtures separate from nonmonic general-function controls."""
    for name, sq, _ in NESTED_SQUARES:
        check(has_injective_nestings(sq), f"BC-SCOPE-NESTED: {name} requires both injective nesting maps")
        check(phi_injective(sq), f"BC-SCOPE-COMPARISON: {name} must have injective comparison")
    for name, sq, _ in GENERAL_SQUARES:
        check(not has_injective_nestings(sq), f"BC-SCOPE-GENERAL: {name} must exercise a nonmonic control")

if __name__ == "__main__":
    check_fixture_scopes()
    print("Cross-layer Beck-Chevalley defect witness (Theorem 11 + Propositions 12.1a / 12.1d)\n")
    for name, sq, expect in SQUARES:
        ie, iff, Dp, Dm, w = analyse(sq)
        # The two lax inclusions are a THEOREM (square-commutativity) — must hold on every square.
        check(ie,  f"{name}: exists-side lax inclusion FAILED (should be a theorem)")
        check(iff, f"{name}: forall-side lax inclusion FAILED (should be a theorem)")
        exact = (not Dp) and (not Dm)
        surj, missed = phi_surjective(sq)
        # Proposition 12.1d: BC-exact  <=>  phi surjective (weak pullback). Must agree on every square.
        check(exact == surj, f"{name}: Proposition 12.1d FAILS — BC-exact={exact} but phi-surjective={surj}")
        verdict = "BC-EXACT" if exact else "BC-DEFECTIVE"
        print(f"[{verdict:13}] {name}")
        print(f"               lax inclusions hold: exists={ie} forall={iff} | "
              f"D+ union={sorted(Dp)} D- union={sorted(Dm)}")
        print(f"               Prop 12.1d: phi(->pullback) surjective={surj} (matches BC-exact={exact}); "
              f"missed pullback elts={sorted(missed)}")
        if w is not None:
            P, dp, dm = w
            print(f"               first defect witness: P={sorted(P)} -> D+={sorted(dp)} D-={sorted(dm)}")
        if expect == "exact":
            check(exact, f"{name}: expected BC-exact, found defect (D+={Dp}, D-={Dm})")
        elif expect == "defective":
            check(Dp, f"{name}: expected a false-positive defect D+ != empty, found exact")
            check(Dm, f"{name}: expected a false-negative defect D- != empty, found exact")
    # --- counterexample-library taxonomy (non-vacuity + weak-vs-strict pullback) ---
    verdicts = {}
    for name, sq, _ in SQUARES:
        _, _, Dp, Dm, _ = analyse(sq)
        verdicts[name] = "exact" if (not Dp and not Dm) else "defective"
    check("exact" in verdicts.values() and "defective" in verdicts.values(),
          "library must populate BOTH the exact and the defective class (the iff is non-vacuous)")
    surj_wpb, _ = phi_surjective(WEAK_PB)
    check(surj_wpb and not phi_injective(WEAK_PB),
          "WEAK_PB must be BC-exact (weak pullback) yet NOT a strict pullback (phi non-injective)")
    check(phi_injective(IDENT), "IDENT must be a strict pullback (phi injective)")
    print(f"\nlibrary taxonomy ({len(SQUARES)} squares): "
          f"exact={[n for n,v in verdicts.items() if v=='exact']}, "
          f"defective={[n for n,v in verdicts.items() if v=='defective']}; "
          f"WEAK_PB is a general-function weak-not-strict control outside NestedSub; "
          f"the NestedSub comparison is injective.")

    # Proposition 12.1d random confirmation: BC-exact <=> phi-surjective on a deterministic
    # (seeded) sweep of general COMMUTING singleton-path squares, not a NestedSub sweep.
    import random
    random.seed(20260620)
    rs = lambda n: [f"x{k}" for k in range(n)]
    tested = mismatches = 0
    while tested < 2000:
        Si_, S_, Sip_, Sp_ = (rs(random.randint(1, 3)) for _ in range(4))
        nu  = {a: random.choice(S_)   for a in Si_}
        fS  = {s: random.choice(Sp_)  for s in S_}
        fi  = {a: random.choice(Sip_) for a in Si_}
        nup = {y: random.choice(Sp_)  for y in Sip_}
        if any(nup[fi[a]] != fS[nu[a]] for a in Si_):    # keep only commuting squares
            continue
        sq = dict(Si=[(a,) for a in Si_], S=[(s,) for s in S_],
                  Sip=[(y,) for y in Sip_], Sp=[(p,) for p in Sp_],
                  nu=nu, fS=fS, fi=fi, nup=nup)
        _, _, Dp, Dm, _ = analyse(sq)
        surj, _ = phi_surjective(sq)
        if ((not Dp) and (not Dm)) != surj:
            mismatches += 1
        tested += 1
    check(tested == 2000, f"Prop 12.1d random sweep must run 2000 squares, ran only {tested} "
          f"(vacuous-on-empty guard: mismatches==0 would pass trivially if no squares were tested)")
    check(mismatches == 0, f"Prop 12.1d random sweep: {mismatches} mismatches (characterisation broken)")
    print(f"\nProp 12.1d random sweep: {tested} general commuting squares, {mismatches} mismatches "
          f"(BC-exact <=> phi-surjective confirmed).")
    print("Beck-Chevalley witness: both lax inclusions hold on every square (theorem); "
          "identity is BC-exact; the monic merge is BC-DEFECTIVE on BOTH sides "
          "(D+ false-positive, D- false-negative); and Proposition 12.1d is confirmed — "
          "BC-exact iff the comparison map to the pullback is surjective (weak pullback). "
          "Defect-controlled partial law, not BC-exactness in general (stdlib only, survives -O).")
