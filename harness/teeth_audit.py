r"""
teeth_audit.py — mutation/teeth audit for the ONTOΣ XIV finite-state core (anti-crutch gate).

A self-written test suite can pass a VACUOUS check — `x == x`, a hardcoded literal like `Fr(1,1)==1`,
or a generic fact dressed as a theorem — and a green run then certifies nothing. This file is the
mechanical guard against that class: it MUTATES one declared quantity in memory and asserts that ≥1
proposition RAISES. A mutation that SURVIVES every proposition would mean a check does not depend on
what it claims to verify (a crutch). Each registry row is (description, mutate, proposition-that-must-red).

The guard is value-level: each registry row mutates one declared quantity in memory and asserts that
≥1 proposition RED-s. A check that does not depend on what it claims to verify would survive every
mutation (a vacuum certifying nothing); this file rejects that class for the registered propositions,
and `check_bundle_consistency.py` C7 statically rejects any check() whose boolean constant-folds. P4 and
P9 must red under a §7.7-family mutation — they read the lower saturation and the X+M saturation from
materialised family values, not from constants, so a substrate change that breaks the claim is caught.

NOT in the registry, BY DESIGN: a generically-true structural check that is mutation-insensitive because
it holds for ALL inputs — P7 is the standard image/preimage Galois connection ∃_ν ⊣ ν^# ⊣ ∀_ν, true for
any function; its honesty is a labelling concern (see P7's own note in finite_state_harness), not a
mutation-teeth concern. Forcing such a check into the registry would be metric-gaming, not truth-tracking.

check()-based (survives `python -O`), deterministic, standard library only. In-memory only (the bundle
files are never modified — each row reloads a fresh module, mutates the in-memory objects, runs the prop).
Run:  PYTHONIOENCODING=utf-8 python3 teeth_audit.py
"""
import os, sys, importlib
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
import finite_state_harness as fsh
from finite_state_harness import check


def _reds(fn):
    """True iff fn() raises — i.e. the mutation is CAUGHT by the proposition."""
    try:
        fn()
        return False
    except Exception:
        return True


def _fresh():
    """A pristine, reloaded module (so each mutation starts from the unmutated declarations)."""
    importlib.reload(fsh)
    return fsh


def _prop(m, short):
    """Resolve a short proposition name ('P4') to its function (PROPS keys are 'P4 Prop 7.5 family')."""
    return {name.split()[0]: fn for name, fn in m.PROPS}[short]


# --- mutators: each rewrites one declared quantity on the fresh module in place -----------------
def _mut_WC(m):                                                          # upper capacity 20 -> 1
    m.W = m.Sub(m.W.X, list(m.W.E), {e: m.W.phi_edge(e) for e in m.W.E}, m.W.K, 1)

def _mut_SC(m):                                                          # lower capacity 3 -> 1
    m.S = m.Sub(m.S.X, list(m.S.E), {e: m.S.phi_edge(e) for e in m.S.E}, m.S.K, 1)

def _mut_phi(m):                                                         # upper burden phi(w0,w1) 1 -> 5
    ph = {e: m.W.phi_edge(e) for e in m.W.E}; ph[("w0", "w1")] = Fr(5)
    m.W = m.Sub(m.W.X, list(m.W.E), ph, m.W.K, m.W.C)

def _mut_NU(m):                                                          # nesting map made non-injective
    m.NU = {"s0": "w0", "s1": "w0"}

def _mut_family(m):                                                      # §7.7 family lower burden phi_s 1 -> 2
    orig = m.family                                                      # (breaks lower saturation φ_s/C_s = 1)
    def mutated(n):
        Wn, Sn, nu = orig(n)
        Sn2 = m.Sub(Sn.X, list(Sn.E), (lambda e: Fr(2) if e[0] == "s0" else Fr(0)), Sn.K, Sn.C)
        return Wn, Sn2, nu
    m.family = mutated


# --- registry: (description, mutator, proposition that MUST red) ---------------------------------
REGISTRY = [
    ("W.C 20->1 must red P3 (XIV.1 statics ratio)",                      _mut_WC,     "P3"),
    ("S.C 3->1 must red P2 (IE witness saturation tau_s=0)",            _mut_SC,     "P2"),
    ("phi(w0,w1) 1->5 must red P3 (upper normalised ratio)",            _mut_phi,    "P3"),
    ("NU non-injective must red P1 (Def 2.2 monic, shared with NC1)",   _mut_NU,     "P1"),
    ("S.C 3->1 must red P5 (normalised cross-pair value)",             _mut_SC,     "P5"),
    ("family phi_s 1->2 must red P4 (lower saturation is NOT a literal)", _mut_family, "P4"),
    ("family phi_s 1->2 must red P9 (X+M saturation is NOT 2==2)",        _mut_family, "P9"),
]


def run():
    survived = []
    for desc, mut, prop in REGISTRY:
        m = _fresh(); mut(m)
        if not _reds(_prop(m, prop)):
            survived.append((prop, desc))
    return survived


def selftest():
    # The audit must itself be non-vacuous: an UNMUTATED proposition must NOT red (else _reds is broken),
    # and the family mutation MUST red P4 and P9 (else the audit cannot catch the literal-crutch class).
    m = _fresh()
    check(not _reds(_prop(m, "P4")), "selftest: unmutated P4 must pass (else _reds() is broken)")
    for prop in ("P4", "P9"):
        m = _fresh(); _mut_family(m)
        check(_reds(_prop(m, prop)),
              f"selftest: mutated family MUST red {prop} (P4/P9 must be mutation-sensitive, not constant)")
    print(f"selftest: teeth audit is non-vacuous (unmutated passes; family mutation reds P4 and P9); "
          f"{len(REGISTRY)} registry rows.")


if __name__ == "__main__":
    selftest()
    survived = run()
    if survived:
        print(f"\nVACUOUS CHECK(S) DETECTED ({len(survived)}):")
        for prop, desc in survived:
            print(f"  - {prop} did NOT red under: {desc}")
        sys.exit(1)
    print(f"teeth audit: OK — all {len(REGISTRY)} declared-value mutations are CAUGHT by their "
          f"proposition (no vacuous/literal check survives; stdlib only, survives -O).")
