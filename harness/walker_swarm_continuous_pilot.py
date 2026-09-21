"""
walker_swarm_continuous_pilot.py — companion §11.3 pilot in code.

Numerically realises the continuous-domain walker+swarm with biomechanically-styled
declarations: upper substrate (walker) carrying kinetic + posture cost; lower
substrate (swarm) carrying coherence-loss cost with vortex-onset step function in
hand-speed |q̇|. Scans a range of hand-speeds and durations and reports the
normalised cross-layer cost pair (Φ_w/C_w, Φ_s/C_s), the X+M law in separated
mode for sub-saturating events (where non-zero M is admissible per Remark 7.7b),
and an illustrative §6.7.1 checklist at the Model-witness layer. The code checks
budget inequalities; nesting and admissibility are supplied by the analytical
model of companion §11.3, not constructed or validated here.

First-crossing discipline (Definition 3.1): Φ is never capped at C — burden is
monotone irreversible (Def 2.1) and sealed (Def 2.6 / Remark 2.7). The saturating
witness is taken at Δt = C_s/D_max exactly; a Δt past first crossing is displayed
with raw Φ_s and marked out of scope.

Standard library only. Deterministic. All declarations are mathematical
(no physical measurement), so scope per §6.7.6 = *Model witness* — NOT a
Deployment witness. Upgrade to Deployment candidate / Deployment witness
requires sealing the declarations against measurement on a physical instance,
plus channel-completeness audit and fixed-action protocol on the upper action.

Runs in < 1 s. Output: structured table + IE budget-check block + §6.7 checklist.
"""
import sys
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass
from fractions import Fraction as Fr

BAR = "-" * 84
def title(s): print(f"\n{BAR}\n{s}\n{BAR}")

# ----------------------------------------------------------------------------- §11.3 sealed declarations
# All values are declarative (mathematical-class instance, not measured); they are
# pre-event constants per Definition 2.6 and not adjusted retroactively.
v_crit  = Fr(2)        # vortex-onset speed threshold
D_max   = Fr(10)       # maximum decoherence rate above threshold (per unit time)
mu_post = Fr(1)        # walker posture cost (per unit time)
C_w     = Fr(100)      # walker metabolic budget
C_s     = Fr(5)        # swarm coherence threshold

def D_coh(v):
    """Decoherence rate at hand-speed v: D_max at or above v_crit, 0 below (the boundary
    case v = v_crit counts as decoherence-on, matching the 'at threshold' event below)."""
    return D_max if v >= v_crit else Fr(0)

def Phi_w(v, dt):
    """Upper energetic burden: kinetic (½|q̇|²Δt) + posture (μ_post Δt)."""
    return Fr(1, 2) * v * v * dt + mu_post * dt

def Phi_s(v, dt):
    """Lower energetic burden: ∫ D_coh(v) dt for constant v over [0, Δt].
    Raw, uncapped: Φ is monotone irreversible (Definition 2.1) and sealed
    (Definition 2.6 / Remark 2.7) — no capping at C_s. Events past first
    crossing (raw > C_s) are out of Definition 3.1 scope and are displayed
    as such in the scan table."""
    return D_coh(v) * dt

# ----------------------------------------------------------------------------- pre-registered events
# Fixed-action protocol per §6.7.1 condition (5): each (v, Δt) pair below is
# declared *before* the run and not adjusted to any observation in the lower
# substrate during the event.
events = [
    # (label,                    |q̇|,        Δt)
    ("below threshold",          Fr(1),       Fr(1, 2)),   # below v_crit -> no vortex, no decoherence
    ("at threshold",             Fr(2),       Fr(1, 5)),   # at v_crit, short Δt, sub-saturating
    ("above, sub-saturating",    Fr(3),       Fr(1, 10)),  # above, short Δt
    ("above, near-saturating",   Fr(3),       Fr(2, 5)),   # above, Δt < C_s/D_max
    ("above, saturating",        Fr(3),       Fr(1, 2)),   # Δt = C_s/D_max exactly: first crossing
    ("fast hand, saturating",    Fr(7),       Fr(1, 2)),   # first crossing, heavy walker spend
    ("above, past 1st crossing", Fr(3),       Fr(1)),      # Δt > C_s/D_max: out of Def 3.1 scope
]

# ----------------------------------------------------------------------------- main scan
def main():
    title("§11.3 continuous-domain walker–swarm pilot — XIV.1 asymmetric load scan")

    print(f"{'Event':<26} | {'|q̇|':>4} | {'Δt':>5} | {'Φ_w/C_w':>10} | {'Φ_s/C_s':>10} | regime")
    print("-" * 84)

    for label, v, dt in events:
        pw = Phi_w(v, dt)
        ps = Phi_s(v, dt)            # raw, uncapped
        r_w = pw / C_w
        r_s = ps / C_s

        if r_s == Fr(0):
            regime = "no event (below threshold)"
        elif r_s > Fr(1):
            regime = "out of scope: past first crossing"   # Definition 3.1, forward-only
        elif r_s == Fr(1) and r_w < Fr(1, 10):
            regime = "XIV.1 asymmetric load (witness)"
        elif r_s == Fr(1):
            regime = "XIV.1 + walker budget heavy"
        else:
            regime = "intermediate / sub-saturating"

        print(f"{label:<26} | {str(v):>4} | {str(dt):>5} | {str(r_w):>10} | {str(r_s):>10} | {regime}")

    # ----------------------------------------------------------------------------- IE budget conditions (§6.7.1 condition (1))
    title("Independent-Exhaustion budget check (§6.7.1 condition (1))")

    # Lower-exhaust-while-upper-positive witness: pick v >= v_crit and Δt = C_s / D_max
    v_ie, dt_ie = Fr(3), C_s / D_max   # Δt = 1/2 -> Φ_s(raw) = 10 * 0.5 = 5 = C_s
    ps_ie = Phi_s(v_ie, dt_ie)         # raw = C_s exactly (first crossing)
    pw_ie = Phi_w(v_ie, dt_ie)

    # These gates check the two budget conditions on the declared event. Nesting
    # and admissibility belong to the analytical model; no category admission is
    # certified here. Unconditional raises keep the budget checks active under -O.
    if not (ps_ie == C_s):
        raise AssertionError(f"IE budget check: lower must exhaust at first crossing, Phi_s={ps_ie} != C_s={C_s}")
    if not (pw_ie < C_w):
        raise AssertionError(f"IE budget check: upper budget must stay intact, Phi_w={pw_ie} not < C_w={C_w}")

    print(f"Declared IE budget event: |q̇| = {v_ie}, Δt = C_s/D_max = {dt_ie}")
    print(f"  Φ_s(γ_i) raw        = D_max · Δt = {D_max * dt_ie} = C_s = {C_s}: lower exhausted (τ_s = 0)")
    print(f"  Φ_w(ν*γ_i)          = {pw_ie} < C_w = {C_w}: upper budget intact (τ_w > 0)")
    print("  → IE budget conditions pass for the declared numerical event.")
    print("    Nesting and admissibility are supplied by the analytical model in companion §11.3.")

    # ----------------------------------------------------------------------------- §9 X+M law in separated mode (sub-saturating event)
    title("X+M law in separated mode on a sub-saturating event (declared one-unit M-kernel; cf. §9.2)")

    # Pick sub-saturating event so that bound has headroom for non-zero M.
    v_sub, dt_sub = Fr(3), Fr(1, 10)
    pw_sub = Phi_w(v_sub, dt_sub)
    ps_sub_X = Phi_s(v_sub, dt_sub)             # = D_max * dt_sub = 1 (sub-saturating: raw < C_s)
    # Declared one-unit M-kernel (sealed declaration). The §9.2 default kernel
    # |γ_i| - 1 is defined for FINITE-STATE pairs; on this continuous pilot the
    # one-unit value is a declared kernel consistent with that discrete reading.
    M_decl = Fr(1)
    bound_rhs = C_s - ps_sub_X
    # Unconditional raise (NOT assert) so the Theorem 6 bound check is not stripped under `python -O`,
    # matching the check() discipline of finite_state_harness.py / negative_tests.py.
    if not (M_decl <= bound_rhs):
        raise AssertionError(f"Theorem 6 bound violated: M={M_decl} > {bound_rhs}")

    L_X_only = (pw_sub, ps_sub_X)
    L_M_enabled = (pw_sub, ps_sub_X + M_decl)

    print(f"Sub-saturating event: |q̇| = {v_sub}, Δt = {dt_sub}, Φ^(X)_s = {ps_sub_X}, "
          f"declared M-kernel M = {M_decl}")
    print(f"  Theorem 6 bound: M = {M_decl} ≤ C_s − Φ^(X)_s = {bound_rhs} ✓")
    print(f"  X-aggregated (α=0):  L_X+M = ({L_X_only[0]}, {L_X_only[1]})")
    print(f"  separated (α_i=1):   L_X+M = ({L_M_enabled[0]}, {L_M_enabled[1]})  -> "
          f"asymmetric M-overhead = {M_decl}/{C_s} = {M_decl/C_s} of capacity")

    # ----------------------------------------------------------------------------- §6.7.1 audit and scope statement
    title("§6.7.1 deployment-realised-pair checklist (illustrative)")

    print("(1) IE budget conditions:       checked above; nesting/admissibility supplied analytically")
    print("(2) Fixed in-code declarations: v_crit, D_max, C_w, C_s, μ_post; no physical sealing")
    print("(3) X / M^cost-sensitivity:     witnessed on sub-saturating event above; the")
    print("                                 separated-mode L_X+M coordinates are stable under")
    print("                                 the declared (C_s, D_max) — sign of the XIV.1")
    print("                                 asymmetric inequality survives M-reallocation within")
    print("                                 the M ≤ C_s − Φ^(X)_s headroom.")
    print("(4) Channel-completeness audit: NOT APPLICABLE (no physical Y_i — this is a")
    print("                                 mathematical-class instance per §6.7.6 Model witness)")
    print("(5) Fixed-action protocol:      N/A per §6.7.6 (Model witness: conditions (4),(5)")
    print("                                 'not applicable rather than failed'; in-code analogue")
    print("                                 satisfied — events pre-registered, no adaptation)")
    print()
    print("Scope per §6.7.6: Model witness (mathematical-class instance / numerical pilot).")
    print("NOT a Deployment witness: condition (4) is structurally not applicable, and the")
    print("declarations are not sealed against any physical measurement.")
    print()
    print("Upgrade path:  Model witness → Deployment candidate requires sealing the")
    print("declarations against a physical or simulated walker+swarm instance with a")
    print("declared observation channel Y_s exhaustively enumerating the channels through")
    print("which source-localisation capacity varies; → Deployment witness then requires")
    print("the matched-pair protocol of §6.7.3 with independent reconstruction of the")
    print("imposed flow.  See companion §6.7.5 for the full criterion list.")

    print(f"\nFor finite-state verification proper run: python finite_state_harness.py  (9/9 expected)")


if __name__ == "__main__":
    main()
