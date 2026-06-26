"""
walker_swarm_demo.py — Illustrative companion to finite_state_harness.py.

Prints the §7.1 declarations, the Independent-Exhaustion witness, the XIV.1
statics ratios, the X+M law in its three sealing modes (§9.4 incl. the Toy-M
variant), the temporal expenditure measure mu^i_e with the normalised
temporal-concentration parameter kappa (Definitions 7.8 / 12.3), and the
Discriminator 7.12a meet/join reading on the toy. Standard library only.
Verification itself lives in finite_state_harness.py (9/9); this file is a
readable walk-through, not a proof artefact.
"""
from fractions import Fraction as Fr
from finite_state_harness import W, S, S_adm, NU, push, Phi_cross_X_plus_M, Sub, viab_hat

BAR = "-" * 72
def title(s): print(f"\n{BAR}\n{s}\n{BAR}")

def main():
    title("§7.1 declarations")
    print("walker: states", W.X, "| K =", sorted(W.K), "| C =", W.C)
    for e in sorted(W.E): print(f"   phi_w{e} = {W.phi_edge(e)}")
    print("swarm : states", S.X, "| C =", S.C, "| Adm = stay-in-K (K = X_s, trivially true)")
    print("   burden-carrying rooted trajs:", sorted(S_adm))
    print("   phi_s(s0,s1) = 3")
    print("nesting nu: s0->w0, s1->w1")

    title("Independent-Exhaustion witness (Definition 3.1, Proposition 7.2)")
    g = ("s0", "s1"); pg = push(NU, g)
    print(f"gamma_i = {g}: tau_s = {S.tau(g)} (exhausted) | nu*gamma = {pg}: tau_w = {W.tau(pg)} > 0")

    title("XIV.1 statics (Proposition 7.3)")
    e = (("w0","w1"), ("s0","s1"))
    print(f"Phi_w/C_w = {W.Phi(e[0])}/{W.C} = {W.Phi(e[0])/W.C}   Phi_s/C_s = {S.Phi(e[1])}/{S.C} = {S.Phi(e[1])/S.C}")
    print("eps = 1/10; ratio gap factor = 20; class constant c = 1")

    title("X+M structural law (§9, Definition 9.1) — three sealing modes")
    Lx = Phi_cross_X_plus_M(W, S, NU, e, 0, 0)
    print(f"X-aggregated (alpha=0):        L = ({Lx[0]}, {Lx[1]})   == un-normalised pairing (Phi-cross after normalisation)")
    M = Fr(1)
    Ld = Phi_cross_X_plus_M(W, S, NU, e, 0, 1)
    print(f"default-M on C_s=3 sealing:    L = ({Ld[0]}, {Ld[1]})  -> M={M} > C_s-Phi_X={S.C-S.Phi(e[1])}: "
          "Theorem 6 bound VIOLATED, sealing must run X-only")
    S5 = Sub(S.X, S.E, {("s0","s1"): Fr(3)}, S.K, 5)   # §9.4 Toy-M: Adm as before (stay-in-K)
    L5 = Phi_cross_X_plus_M(W, S5, NU, e, 0, 1)
    print(f"Toy-M variant (C_s:=5):        L = ({L5[0]}, {L5[1]})  -> M=1 <= {S5.C - S5.Phi(e[1])}: bound holds; a2/C_s = {L5[1]/S5.C} (normalised lower coord; L=(a1,a2) un-normalised)")

    title("Temporal expenditure measure and kappa (Definitions 7.8, 12.3)")
    print("mu^i_e on the toy event: single Dirac atom of mass 3 at t1 (discrete case)")
    mass, atom = Fr(3), Fr(3)
    print(f"kappa(e) = sup-atom/total = {atom}/{mass} = {atom/mass}  (single full-mass atom -> Snap reading;")
    print("discrete-time scope: the atomless/atomic dichotomy is vacuous here — the")
    print("algebraic Discriminator 7.12a carries the discrete classification, below)")

    title("Discriminator 7.12a — meet vs join on the toy fiber lattice")
    print("meet (Drain side):  Adm_s and nu#(stay-in-K_w)  stays in the stay-in-K selector class")
    print("   nu#({adm walker trajs within K_w}) >= Adm_s: the imposed constraint contracts within the interior")
    print("join (Snap side):   Adm_s or (imposed exit)    generically leaves the selector class:")
    Vh = viab_hat(W, edges={ed for ed in W.E if set(ed) <= W.K and ed != ("w2","w0")})
    print(f"   severing (w2,w0): Viab cap K = {sorted(Vh) if Vh else 'empty'} -> interior closed in one act (Lemma 11.6 certificate)")

    print(f"\nFor verification proper run: python3 finite_state_harness.py  (9/9 expected)")


if __name__ == "__main__":
    main()
