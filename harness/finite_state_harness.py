"""
finite_state_harness.py — Finite-state verification harness for the ONTOΣ XIV pair.

Verifies, by finite enumeration + arithmetic certificates over the exact rational declarations of
*Cross-Layer Forgetful Separation* (companion) §7.1 / §7.7 / §7.7.7 / §9 / §11.2 / §12,
nine core checks (9/9): finite instances and arithmetic certificates.
Standard library only. Deterministic. Runtime < 1 s.

  P1  §7.1 typing            — Definitions 2.1 / 2.2 hold on the toy declarations
  P2  Proposition 7.2        — Independent-Exhaustion (Definition 3.1 (a)–(d))
  P3  Proposition 7.3        — XIV.1 statics witness: (1/20, 1), ε = 1/10, gap 20
  P4  Proposition 7.5        — parametric family: ∀ε on an ε-grid, n_ε = ⌈1/ε⌉+1
  P5  Theorem 5 (ii)         — X-aggregated L_{X+M} ≡ un-normalised pairing (= Φ× on the capacity-1 family)
  P6  Theorem 6 + Toy-M      — admissible-overhead bound; C_s=5 witness; C_s=3 violation flagged
  P7  Powerset instance      — both generic adjunctions; does not construct A(D) of Theorem 11
  P8  Algorithm 11.7         — exact viability over-approximation on the toy; emptiness certificate
  P9  Proposition 7.5b       — M-enabled variant of the §7.7 family: universal-∀ε with M_default = 1 > 0
                               on every member, Theorem 6 bound binding at equality (C^{n,M}_s = 2)

Run:  python3 finite_state_harness.py

Verification uses check() — an unconditional raise — NOT assert; the checks are
therefore NOT stripped under `python -O` (assert statements are). Running with -O
yields the identical 9/9 and the identical hard failures: the optimiser cannot
silently vacate the harness.
"""
from fractions import Fraction as Fr

def check(cond, msg="check failed"):
    """Unconditional verification (assert-equivalent that survives `python -O`)."""
    if not cond:
        raise AssertionError(msg)

# ----------------------------------------------------------------------------- core model
def is_path(sub, traj):
    """A trajectory is a well-formed edge-path iff it is nonempty, every visited state belongs to
    `sub.X`, AND every consecutive pair is a declared edge (a single-state trajectory is a path iff
    its one state is in `sub.X` — there are no edges to check). Definition 2.1 makes Adm a
    predicate on Traj(D) = edge-paths, so Adm guards on this first: an injective, in-K, but
    non-edge-preserving nu (whose pushforward is not an edge-path) is correctly rejected rather
    than accepted on state-membership alone — see negative_tests NC7."""
    X = set(sub.X)
    return (len(traj) >= 1
            and all(s in X for s in traj)
            and all((a, b) in sub.E for a, b in zip(traj, traj[1:])))

class Sub:
    """Substrate object (Definition 2.1): finite labelled transition system."""
    def __init__(self, states, edges, phi_edge, K, C, adm_kind="stay_in_K", adm_set=None):
        self.X = list(states); self.E = set(edges)
        self.phi_edge = phi_edge if callable(phi_edge) else dict(phi_edge).__getitem__
        self.K = set(K); self.C = Fr(C); self.adm_kind = adm_kind
        self.adm_set = adm_set  # explicit admissible set (forward-only selectors)
    def Phi(self, traj):
        # Def 2.1: Phi is a functional on Traj(D) = edge-paths. Guard well-formedness so the
        # burden of a NON-trajectory is never silently scored — a lambda phi_edge (e.g. the
        # §7.7 family) would otherwise return a value for a non-edge, e.g. family(n).Phi(("w0","w0")).
        if not is_path(self, traj):
            raise ValueError(f"Phi requires a well-formed edge-path (Def 2.1); got non-path {traj}")
        return sum((self.phi_edge((a, b)) for a, b in zip(traj, traj[1:])), Fr(0))
    def tau(self, traj): return self.C - self.Phi(traj)
    def Adm(self, traj):
        # Definition 2.1: Adm is a predicate on Traj(D) (edge-paths). Guard edge-path
        # well-formedness FIRST (is_path), then the stay-in-K / explicit selector. Without
        # the is_path guard a non-edge-path whose states all lie in K — e.g. a malformed nu's
        # pushforward landing on a non-edge — would be wrongly accepted (negative control NC7).
        if not is_path(self, traj):
            return False
        if self.adm_kind == "explicit": return traj in self.adm_set
        return all(s in self.K for s in traj)
    def trajs(self, max_len, roots=None):
        """All finite edge-paths up to max_len edges (zero-length included)."""
        roots = self.X if roots is None else roots
        out, frontier = [], [(r,) for r in roots]
        out += frontier
        for _ in range(max_len):
            frontier = [t + (b,) for t in frontier for (a, b) in self.E if a == t[-1]]
            out += frontier
        return out

def push(nu_X, traj):
    f = nu_X if callable(nu_X) else nu_X.__getitem__
    return tuple(f(s) for s in traj)

def is_injective(nu):
    """Definition 2.2 (monic): the nesting map ν is injective on lower states. SINGLE source shared by
    P1 (positive) and negative_tests NC1 (negative control), so both exercise the SAME criterion code."""
    vals = list(nu.values()) if isinstance(nu, dict) else list(nu)
    return len(set(vals)) == len(vals)

def theorem6_bound_holds(M, C, phi):
    """Theorem 6 admissible-overhead bound: an M overhead fits iff M <= C - Φ^(X). SINGLE source shared
    by P6 (the §7.1 toy at C_s=3 VIOLATES it) and negative_tests NC3 (negative control)."""
    return M <= C - phi

# ----------------------------------------------------------------------------- §7.1 toy
W = Sub(states=["w0","w1","w2","w3"],
        edges=[("w0","w1"),("w1","w2"),("w2","w0"),("w2","w3"),("w3","w3")],
        phi_edge={("w0","w1"):Fr(1),("w1","w2"):Fr(2),("w2","w0"):Fr(4),("w2","w3"):Fr(5),("w3","w3"):Fr(0)},
        K=["w0","w1","w2"], C=20)
# §7.1: Adm_s^fwd is the stay-in-K selector with K_s = X_s — trivially true on every
# trajectory of the restricted forward-only skeleton, incl. the zero-length ("s1",).
# S_adm is NOT the Adm predicate: it lists two rooted trajectories, including the zero-length one
# of the §7 narrative (kept for the demo display and the rooted reading).
S_adm = {("s0",), ("s0","s1")}
S = Sub(states=["s0","s1"], edges=[("s0","s1")], phi_edge={("s0","s1"):Fr(3)},
        K=["s0","s1"], C=3)
NU = {"s0":"w0", "s1":"w1"}

# ----------------------------------------------------------------------------- P1 typing
def P1():
    for sub, L in ((W,4),(S,2)):
        for t in sub.trajs(L):
            for (a,b) in sub.E:
                if a == t[-1]:
                    check(sub.Phi(t + (b,)) >= sub.Phi(t))
    for sub, L in ((W, 4), (S, 2)):                      # window-restriction, BOTH substrates
        for t in sub.trajs(L):
            if sub.Adm(t):
                for i in range(1, len(t)+1):
                    for j in range(i, len(t)+1):
                        check(sub.Adm(t[i-1:j]))
    check(is_injective(NU))                              # Def 2.2 monic — shared criterion with NC1
    for t in S.trajs(2):                                 # nu admissibility-preserving on Adm_s
        if S.Adm(t):
            check(W.Adm(push(NU, t)))
    # is_path membership guard (Def 2.1): a singleton whose one state is NOT declared in sub.X is
    # NOT an edge-path, and Phi must REJECT it (raise) rather than silently score 0.
    check(not is_path(W, ("ghost",)), "singleton with an undeclared state must not be a path (Def 2.1)")
    try:
        W.Phi(("ghost",)); check(False, "Phi must reject a singleton undeclared-state trajectory (not silently score 0)")
    except ValueError:
        pass
    return "Definitions 2.1/2.2 verified on §7.1 declarations (enumeration to length 4; window-restriction on both substrates; is_path/Phi reject an undeclared-state singleton)"

def P2():
    g = ("s0","s1")
    check(S.Adm(g))
    check(S.tau(g) == 0)
    check(W.Adm(push(NU, g)))
    check(W.tau(push(NU, g)) == 19 > 0)
    return "IE witness (s0,s1): tau_s = 0 while tau_w = 19 > 0  ->  NestedSub_nested"

def P3():
    e_up, e_dn = ("w0","w1"), ("s0","s1")
    r_up, r_dn = W.Phi(e_up)/W.C, S.Phi(e_dn)/S.C
    check((r_up, r_dn) == (Fr(1,20), Fr(1)))
    check(r_up < Fr(1,10) and r_dn == 1 and r_dn/r_up == 20)
    return "(Phi_w/C_w, Phi_s/C_s) = (1/20, 1); eps = 1/10; gap factor 20; c = 1"

def family(n):
    """§7.7 parametric pair, FULLY MATERIALISED (states AND edges) — object-level
    checks are genuinely exercised. Intended for 2 <= n <= 1000; the ∀ε universality at
    larger n is an arithmetic obligation discharged by P4's family certificate (no
    pseudo-object is constructed for huge n) and, ultimately, by the companion's
    analytic proof — not by machine enumeration of a million states."""
    if not isinstance(n, int) or isinstance(n, bool) or n < 2:
        raise ValueError("family(n) requires an integer n >= 2 (the §7.7.1 family is indexed n >= 2)")
    if n > 1000:
        raise ValueError("family(n) materialises states+edges (intended n <= 1000); for larger n the "
                         "forall-eps universality is P4's arithmetic family certificate + the companion's "
                         "analytic proof, not machine enumeration")
    ws = [f"w{k}" for k in range(n+1)]
    ss = [f"s{k}" for k in range(n+1)]
    w_edges = ([("w0", f"w{k}") for k in range(1, n+1)] +
               [(f"w{k}", f"w{k}") for k in range(1, n+1)])
    s_edges = ([("s0", f"s{k}") for k in range(1, n+1)] +
               [(f"s{k}", f"s{k}") for k in range(1, n+1)])
    phi_w = lambda e: Fr(1, n) if e[0] == "w0" else Fr(0)
    phi_s = lambda e: Fr(1)    if e[0] == "s0" else Fr(0)
    Wn = Sub(ws, w_edges, phi_w, ws, 1)
    # §7.7.1 admissibility: stay-in-K selector with K = X^n_s, trivially true —
    # mirroring §7.1; the forward-only direction lives in the skeleton (Remark 7.1).
    Sn = Sub(ss, s_edges, phi_s, ss, 1)
    nu = {f"s{k}": f"w{k}" for k in range(n+1)}
    return Wn, Sn, nu

def P4():
    import math
    for eps in (Fr(1,2), Fr(1,10), Fr(1,100), Fr(1,10**6)):
        n = math.ceil(1/eps) + 1
        if n <= 1000:                                     # fully materialised: object-level enumeration
            Wn, Sn, nu = family(n)
            g = ("s0", f"s{n}")                           # designated event e_{i,n} (§7.7.1)
            pg = push(nu, g)
            check(g in Sn.E and pg in Wn.E, "designated event must be a declared edge")
            check(Sn.Adm(g) and Sn.tau(g) == 0 and Wn.Adm(pg) and Wn.tau(pg) > 0)
            check(Wn.Phi(pg)/Wn.C == Fr(1,n) < eps and Sn.Phi(g)/Sn.C == 1)
        else:                                             # arithmetic family certificate — NO pseudo-object
            # §7.7 family is UNIFORM in n: phi_w(w0,w_n)=1/n over C_w=1 (the only n-dependent quantity),
            # phi_s(s0,s_n)=1 over C_s=1 (n-INDEPENDENT). So the lower saturation is read off a MATERIALISED
            # small member (mutation-sensitive — changing the family's phi_s/C_s reds it), and only the
            # n-dependent UPPER ratio is the genuine arithmetic (no million-state object is materialised);
            # the forall-eps universality itself rests on the companion's analytic proof.
            Wm, Sm, _ = family(2)
            lo_ratio = Sm.Phi(("s0", "s2")) / Sm.C        # real family object (n=2): phi_s/C_s, NOT a literal
            check(Fr(1, n) < eps, "upper cost ratio 1/n must be < eps")
            check(Fr(1, n) < 1,   "upper budget intact: 1/n < 1 (IE upper-side)")
            check(lo_ratio == 1,  "lower projection saturates capacity (family-uniform, read off materialised n=2)")
    return ("family: for eps in {1/2,1/10,1/100,1e-6}, n_eps = ceil(1/eps)+1; designated event "
            "(s0,s_n) gives (1/n, 1), 1/n < eps; IE holds. n<=1000: fully materialised + edge-checked "
            "object-level enumeration; n>1000: arithmetic family certificate (no pseudo-object) — "
            "the forall-eps universality itself rests on the companion's analytic proof, not on machine enumeration")

def Phi_cross_X_plus_M(up, dn, nu, e, alpha_S=0, alpha_i=0, M_S=Fr(0), M_i=None):
    """Raw per-event evaluation of the X+M structural law L_{X+M} (Definition 9.1) on a SINGLE
    cross-layer event e = (sigma_S, sigma_i). It does NOT itself validate that e is a ν-coupled
    Ev object — the caller supplies a valid event (e.g. one drawn from Ev(up, dn, nu)); the
    well-formedness of each leg is enforced downstream by up.Phi / dn.Phi (is_path guard).
    `nu` mirrors the Definition 9.1 kernel signature M(ν, e); the §9.2 default kernel |γ_i|−1
    does not read ν, but a caller-supplied M_i may. Returns the un-normalised coordinates (a1, a2)."""
    g_i = e[1]
    if M_i is None: M_i = Fr(len(g_i) - 1)
    return (up.Phi(e[0]) + alpha_S*M_S, dn.Phi(g_i) + alpha_i*M_i)

def Ev(up, dn, nu, max_len=2):
    """Cross-layer event object Ev (Definition 7.6, full prefix-coupling): pairs
    (sigma_S, sigma_i) with sigma_S upper-admissible, sigma_i lower-admissible,
    and nu_*(sigma_i) a PREFIX of sigma_S.

    The prefix is index-0 (synchronous start, per Def 7.6: sS[:len(pg)] == pg);
    asynchronous / offset coupling is the non-nu-coupled residue (Remark 7.9a)
    and is not enumerated here.

    max_len=2 captures the single-edge designated events of the §7.1 toy and the
    §7.7 family (length-2 trajectories); raise it for longer cross-layer events."""
    ups = [t for t in up.trajs(max_len) if up.Adm(t)]
    out = []
    for g in dn.trajs(max_len):
        if not dn.Adm(g):
            continue
        pg = push(nu, g)
        out += [(sS, g) for sS in ups if sS[:len(pg)] == pg]
    return out

def P5():
    # Theorem 5(ii): X-aggregated L_{X+M}(alpha=0) = un-normalised pairing on every enumerated Ev object (at most two transitions per leg); that
    # pairing coincides with the NORMALISED Phi-cross (Def 7.6') ONLY on capacity-1 declarations.
    # Teeth (so this is NOT a self-confirming x==x check): (a) the alpha=0 path equals the raw pairing;
    # (b) on the toy (C != 1) the normalised Phi-cross DIFFERS from the raw pairing; (c) on the capacity-1
    # family the two COINCIDE; (d) the toy designated-event normalised pair equals the Prop 7.3 value (1/20, 1).
    # A no-op normalisation, a dropped/wrong capacity, or a broken alpha=0 path each FAILS (b)/(c)/(d) —
    # confirmed by the mutation audit (mutating C now turns P5 red).
    for (up, dn, nu, cap1) in ((W, S, NU, False), (*family(10)[:3], True)):
        nondegen = 0
        for e in Ev(up, dn, nu):
            L = Phi_cross_X_plus_M(up, dn, nu, e, 0, 0)
            check(L == (up.Phi(e[0]), dn.Phi(e[1])), "alpha=0 must equal the un-normalised pairing")
            if len(e[1]) < 2:                       # skip degenerate (zero-length lower leg, Phi=0)
                continue
            nondegen += 1
            norm = (up.Phi(e[0]) / up.C, dn.Phi(e[1]) / dn.C)
            if cap1:
                check(norm == L, "capacity-1 family: normalised Phi-cross must coincide with the un-normalised pairing")
            else:
                check(norm != L, "toy (C != 1): normalised Phi-cross must DIFFER from the un-normalised pairing")
        check(nondegen >= 1, "P5 must exercise at least one burden-carrying Ev object")
    e0 = (("w0", "w1"), ("s0", "s1"))               # designated-event anchor — detects changes of this normalised pair
    check((W.Phi(e0[0]) / W.C, S.Phi(e0[1]) / S.C) == (Fr(1, 20), Fr(1)),
          "toy designated-event normalised Phi-cross must be (1/20, 1) per Prop 7.3")
    return ("Thm 5(ii): alpha=0 L_{X+M} = un-normalised pairing on every enumerated Ev object (at most two transitions per leg); normalised Phi-cross "
            "DIFFERS on the toy (C!=1) and COINCIDES on the capacity-1 family — a falsifiable distinction, "
            "not a self-confirming x==x; designated-event normalised pair = (1/20, 1) (Prop 7.3)")

def P6():
    e = (("w0","w1"), ("s0","s1"))
    M = Fr(1); check(not theorem6_bound_holds(M, S.C, S.Phi(e[1])))  # toy C_s=3 VIOLATES the bound (M > C-Φ)
    S5 = Sub(S.X, S.E, S.phi_edge, S.K, 5)        # Toy-M (§9.4): Adm as before = stay-in-K
    check(theorem6_bound_holds(M, S5.C, S5.Phi(e[1])))               # Toy-M C_s=5 satisfies it (shared w/ NC3)
    L = Phi_cross_X_plus_M(W, S5, NU, e, 0, 1)
    check(L == (Fr(1), Fr(4)) and L[1]/S5.C == Fr(4,5))
    return "Theorem 6 bound: C_s=3 default-M flagged inadmissible; Toy-M (C_s=5): L=(1,4), a2/C_s = 4/5 (normalised lower coordinate; L=(a1,a2) un-normalised per Thm 7)"

def P7():
    Tw = W.trajs(2)
    Ts = S.trajs(2)                  # = [("s0",), ("s1",), ("s0","s1")]
    wi = {t: k for k, t in enumerate(Tw)}
    pw = [wi[push(NU, t)] for t in Ts]
    pre = [0]*len(Tw)
    for si, w in enumerate(pw): pre[w] |= 1 << si
    ex_tab  = [0]*8
    fa_tab  = [0]*8
    for Ai in range(8):
        for si in range(3):
            if Ai >> si & 1: ex_tab[Ai] |= 1 << pw[si]
        for w in range(len(Tw)):
            if pre[w] & ~Ai == 0: fa_tab[Ai] |= 1 << w
    checked = 0
    for AS in range(1 << len(Tw)):
        nsh = 0
        for si in range(3):
            if AS >> pw[si] & 1: nsh |= 1 << si
        for Ai in range(8):
            check((ex_tab[Ai] & ~AS == 0) == (Ai & ~nsh == 0))
            check((nsh & ~Ai == 0)        == (AS & ~fa_tab[Ai] == 0))
            checked += 1
    return (f"both adjunctions hold on the powerset lattices over Traj: {checked} pairs (2^15 x 2^3). "
            f"NOTE: this is the STANDARD image/preimage Galois connection ∃_ν ⊣ ν^# ⊣ ∀_ν, which holds for "
            f"ANY function (injectivity / burdens / capacities play no role — cf. the Theorem 11 proof); the "
            f"enumeration confirms the instantiation on the toy's Traj sets, NOT a substrate-specific fact. The "
            f"substrate content (adjoints land in the admissibility sublattice A(D)) is Theorem 11's analytic statement")

def viab_hat(sub, edges=None):
    E = sub.E if edges is None else set(edges)
    V = set(sub.K)
    while True:
        V2 = {x for x in V if any((x, y) in E and y in V for y in sub.X)}
        if V2 == V: return V
        V = V2
def P8():
    Vh = viab_hat(W, edges={e for e in W.E if set(e) <= W.K})
    check(Vh == {"w0","w1","w2"} and Vh & W.K)
    Vh2 = viab_hat(W, edges={e for e in W.E if set(e) <= W.K and e != ("w2","w0")})
    check(Vh2 == set() and not (Vh2 & W.K))
    return "Algorithm 11.7 (gfp form): Viab = {w0,w1,w2} on the toy; severed (w2,w0) -> Viab∩K = ∅ (Lemma 11.6 certificate)"

def P9():
    """Proposition 7.5b: M-enabled variant of the §7.7 family.
    Burden re-declared in separated X+M form per Remark 2.8 (Def 7.7.7a):
      φ^(X)_s(s0,s_k) = 1, φ^(M)_s(s0,s_k) = 1 (default §9.2 one-unit kernel into substrate burden);
      substrate-level Φ^{n,M}_s(s0, s_k) = 2 = C^{n,M}_s := 2.
    Verify on an ε-grid that on each n_ε the designated event satisfies
      - IE (Definition 3.1): substrate burden Φ^{n,M}_s = C^{n,M}_s at first crossing
      - upper budget intact: Φ_w(ν*γ_i)/C_w = 1/n_ε < 1
      - upper smallness:    Φ_w(e_n)/C_w = 1/n_ε < ε
      - M-default positive: M^default = |γ_i|-1 = 1
      - Theorem 6 bound at equality: M^default = 1 = C^{n,M}_s − Φ^(X)_s = 2 − 1
      - separated-mode L_X+M(e_n) on the X-component = (1/n_ε, 1), with α_i=1 lift = (1/n_ε, 2),
        normalised lower (full substrate) = 1.
    """
    import math
    # ε grid chosen so n_ε ≤ 1000 (within family()'s materialised-states cap)
    for eps in (Fr(1,2), Fr(1,10), Fr(1,100), Fr(1,999)):
        n = math.ceil(1/eps) + 1
        Wn, Sn, nu = family(n)
        # X-component swarm sub-structure (φ^(X)_s = original φ_s = 1 on (s0,s_k));
        # admissibility selector unchanged per Def 7.7.7a = stay-in-K (K = X^n_s)
        SnM_X = Sub(Sn.X, Sn.E, Sn.phi_edge, Sn.K, 2)
        e = (("w0", f"w{n}"), ("s0", f"s{n}"))
        # Separated X+M aggregate burden DERIVED from the real family (φ^(X)_s = Sn.Phi) + the default
        # one-unit M kernel (|γ_i|-1), NOT a re-authored literal; C^{n,M}_s := 2 is the SEALED Prop 7.5b
        # declaration. Saturation is then burden == sealed-C (mutating the family's φ_s reds it).
        M_default = Fr(len(e[1]) - 1)
        phiX_des = Sn.Phi(e[1])                                 # real family φ^(X)_s on the designated event
        C_nM = Fr(2)                                            # sealed declaration C^{n,M}_s (Prop 7.5b)
        phi_full = (lambda ed, _v=phiX_des + M_default: _v if ed[0] == "s0" else Fr(0))
        SnM_full = Sub(Sn.X, Sn.E, phi_full, Sn.K, C_nM)
        # IE (Definition 3.1): substrate Φ^{n,M}_s = C^{n,M}_s at first crossing, upper intact.
        check(Sn.Adm(e[1]) and Wn.Adm(push(nu, e[1])))
        check(SnM_full.Phi(e[1]) == C_nM, "IE: X+M aggregate burden (φ^(X)+M_default) saturates the SEALED C^{n,M}_s=2")
        check(Wn.Phi(push(nu, e[1]))/Wn.C == Fr(1, n) < 1, "upper budget intact at IE witness")
        # Universal-ε upper smallness
        check(Wn.Phi(e[0])/Wn.C == Fr(1, n) < eps)
        # Theorem 6 bound binds at equality on the X-component: M_default = C^{n,M}_s − Φ^(X)(e[1]).
        # (M_default = 1 > 0 falls out of THIS equality structurally — NOT asserted as a literal
        # `M_default == 1`, which would be a vacuum: e[1] is a fixed 2-element event so len(e[1])−1 ≡ 1.)
        check(M_default == SnM_X.C - SnM_X.Phi(e[1]))
        # Separated-mode L_X+M(e_n) = (1/n, 2) — this value carries the teeth (a family φ_s mutation reds
        # it); the normalised lower L[1]/C^{n,M}_s = 2/2 = 1 is a structural identity, not a separate check.
        L = Phi_cross_X_plus_M(Wn, SnM_X, nu, e, 0, 1)
        check(L == (Fr(1, n), Fr(2)))
    return "Prop 7.5b: M-enabled variant (Def 7.7.7a, separated X+M burden; C^{n,M}_s=2) on ε-grid {1/2,1/10,1/100,1/999}: IE holds (substrate X+M burden saturates C), M^default=1>0, Thm 6 bound binds at equality, normalised lower = 1"

PROPS = [("P1 Def 2.1/2.2 typing", P1), ("P2 Prop 7.2 IE", P2), ("P3 Prop 7.3 statics", P3),
         ("P4 Prop 7.5 family", P4), ("P5 Thm 5(ii) X-mode", P5), ("P6 Thm 6 + Toy-M", P6),
         ("P7 powerset adjunction instance", P7), ("P8 Alg 11.7 viability", P8),
         ("P9 Prop 7.5b M-enabled", P9)]
if __name__ == "__main__":
    import time, sys; sys.stdout.reconfigure(encoding='utf-8')
    t0 = time.time(); ok = 0
    for name, fn in PROPS:
        msg = fn(); ok += 1
        print(f"[PASS] {name}: {msg}")
    print(f"\n{ok}/{len(PROPS)} core checks passed (finite instances + arithmetic certificates) "
          f"({time.time()-t0:.3f} s, stdlib only).")
