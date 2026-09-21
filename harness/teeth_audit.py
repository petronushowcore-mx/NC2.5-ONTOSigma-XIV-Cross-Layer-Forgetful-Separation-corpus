r"""
teeth_audit.py — mutation/teeth audit for the ONTOΣ XIV finite-state core (anti-crutch gate).

A self-written test suite can pass a VACUOUS check — `x == x`, a hardcoded literal like `Fr(1,1)==1`,
or a generic fact dressed as a theorem — and a green run then certifies nothing. This file is the
bounded mutation guard for registered claims. Seven rows mutate core declarations and require the
registered first failure (type, source, function, line and message). Four further rows mutate NC6 localisation data or its square predicate
and require the first failure to be its own named marker; compatible-square controls detect
over-rejection. A passing run covers these registered mutations, not every possible defect.

The core registry is value-level: each row mutates one declared quantity and requires its named
check to reject for its registered reason. Clean baselines cover every unique target before any mutation.
Both selftest() and the CLI use run(); classifier checks are counted separately from model mutations.
It detects insensitivity to those registered changes,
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
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
import finite_state_harness as fsh
from finite_state_harness import check


def _failure_signature(exc):
    # Only the known finite-state check wrapper belongs to its caller.
    # A foreign helper named check must retain its own source and failure site.
    frames = []
    tb = exc.__traceback__
    while tb is not None:
        frames.append((tb.tb_frame.f_code, tb.tb_lineno))
        tb = tb.tb_next
    site, line = frames[-1]
    if (len(frames) > 1 and site.co_name == "check"
            and Path(site.co_filename).resolve() == Path(check.__code__.co_filename).resolve()):
        site, line = frames[-2]
    return (type(exc), str(Path(site.co_filename).resolve()), site.co_name, line, str(exc))


def _matches_failure(actual, expected):
    if expected is None:
        return False
    kind, filename, function, line, message = expected
    return (actual[0] is kind
            and actual[1] == str(Path(__file__).with_name(filename).resolve())
            and actual[2:] == (function, line, message))


def _call_result(test, failure, matcher=None, signature=None):
    matcher = _matches_failure if matcher is None else matcher
    signature = _failure_signature if signature is None else signature
    try:
        test()
    except Exception as exc:
        actual = signature(exc)
        verdict = "RED" if matcher(actual, failure) else "ERROR"
        detail = "%s at %s:%s:%s: %s" % (actual[0].__name__, Path(actual[1]).name,
                                          actual[2], actual[3], actual[4])
        return verdict, detail
    return "SURVIVE", ""


def _classifier_fixture(kind):
    raise kind("fixture: declared failure")


def _classifier_foreign_wrapper():
    def check():
        raise AssertionError("fixture: declared failure")
    check()


def _classifier_checks(classify):
    sig = (AssertionError, "teeth_audit.py", "_classifier_fixture",
           _classifier_fixture.__code__.co_firstlineno + 1, "fixture: declared failure")
    failure = lambda: _classifier_fixture(AssertionError)
    cases = [
        ("A1 named assertion", failure, sig, "RED"),
        ("A2 unrelated exception", lambda: _classifier_fixture(NameError), sig, "ERROR"),
        ("A3 foreign source file", failure, (sig[0], "foreign.py", *sig[2:]), "ERROR"),
        ("A4 foreign function", failure, (*sig[:2], "foreign_function", *sig[3:]), "ERROR"),
        ("A5 different assertion line", failure, (*sig[:3], sig[3] + 1, sig[4]), "ERROR"),
        ("A6 different assertion message", failure, (*sig[:4], "other failure"), "ERROR"),
        ("A7 positive control crashes", failure, None, "ERROR"),
        ("A8 positive control passes", lambda: None, None, "SURVIVE"),
        ("A9 foreign check wrapper", _classifier_foreign_wrapper,
         (*sig[:2], "_classifier_foreign_wrapper",
          _classifier_foreign_wrapper.__code__.co_firstlineno + 3, sig[4]), "ERROR"),
    ]
    for name, call, expected, want in cases:
        got, detail = classify(call, expected)
        check(got == want, "%s: expected %s, got %s (%s)" % (name, want, got, detail))
    return [name for name, _, _, _ in cases]


def classifier_selftest():
    names = _classifier_checks(_call_result)
    # Drop one classifier condition at a time, including over-rejection of valid controls.
    def omit(index):
        def match(actual, expected):
            if expected is None:
                return False
            wanted = (expected[0], str(Path(__file__).with_name(expected[1]).resolve()), *expected[2:])
            return all(actual[i] == wanted[i] for i in range(5) if i != index)
        return match
    mutants = [
        ("A1 named assertion", lambda a, e: False),
        ("A2 unrelated exception", omit(0)),
        ("A3 foreign source file", omit(1)),
        ("A4 foreign function", omit(2)),
        ("A5 different assertion line", omit(3)),
        ("A6 different assertion message", omit(4)),
        ("A7 positive control crashes", lambda a, e: e is None or _matches_failure(a, e)),
    ]
    classifiers = [(name, lambda call, sig, match=match: _call_result(call, sig, match))
                   for name, match in mutants]
    def reject_pass(call, sig):
        got, detail = _call_result(call, sig)
        return ("ERROR" if got == "SURVIVE" else got), detail
    classifiers.append(("A8 positive control passes", reject_pass))
    def any_check_wrapper(exc):
        frames = []
        tb = exc.__traceback__
        while tb is not None:
            frames.append((tb.tb_frame.f_code, tb.tb_lineno))
            tb = tb.tb_next
        site, line = frames[-2] if len(frames) > 1 and frames[-1][0].co_name == "check" else frames[-1]
        return (type(exc), str(Path(site.co_filename).resolve()), site.co_name, line, str(exc))
    classifiers.append(("A9 foreign check wrapper",
                        lambda call, sig: _call_result(call, sig, signature=any_check_wrapper)))
    for name, classify in classifiers:
        try:
            _classifier_checks(classify)
        except AssertionError as exc:
            check(str(exc).startswith(name + ":"),
                  "classifier counter-mutant failed at a foreign check: %s" % exc)
        else:
            raise AssertionError("classifier counter-mutant survived: " + name)
    return "classifier: %d checks and %d counter-mutants PASS (separate from model checks)" % (len(names), len(classifiers))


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


# --- registry: (description, mutator, proposition, expected first failure) ------------------------
# Generic "check failed" messages are disambiguated by their exact call line. A source-line move
# requires updating this explicit address after checking the new site; a mismatch is ERROR.
REGISTRY = [
    ("W.C 20->1 must red P3 (XIV.1 statics ratio)", _mut_WC, "P3",
     (AssertionError, "finite_state_harness.py", "P3", 147, "check failed")),
    ("S.C 3->1 must red P2 (IE witness saturation tau_s=0)", _mut_SC, "P2",
     (AssertionError, "finite_state_harness.py", "P2", 139, "check failed")),
    ("phi(w0,w1) 1->5 must red P3 (upper normalised ratio)", _mut_phi, "P3",
     (AssertionError, "finite_state_harness.py", "P3", 147, "check failed")),
    ("NU non-injective must red P1 (Def 2.2 monic, shared with NC1)", _mut_NU, "P1",
     (AssertionError, "finite_state_harness.py", "P1", 123, "check failed")),
    ("S.C 3->1 must red P5 (normalised cross-pair value)", _mut_SC, "P5",
     (AssertionError, "finite_state_harness.py", "P5", 259,
      "toy designated-event normalised Phi-cross must be (1/20, 1) per Prop 7.3")),
    ("family phi_s 1->2 must red P4 (lower saturation is NOT a literal)", _mut_family, "P4",
     (AssertionError, "finite_state_harness.py", "P4", 187, "check failed")),
    ("family phi_s 1->2 must red P9 (X+M saturation is NOT 2==2)", _mut_family, "P9",
     (AssertionError, "finite_state_harness.py", "P9", 350,
      "IE: X+M aggregate burden (φ^(X)+M_default) saturates the SEALED C^{n,M}_s=2")),
]


def run():
    for prop in dict.fromkeys(row[2] for row in REGISTRY):
        result, detail = _call_result(_prop(_fresh(), prop), None)
        check(result == "SURVIVE", "baseline FAILED for %s: %s" % (prop, detail))
    failures = []
    try:
        for desc, mut, prop, expected in REGISTRY:
            m = _fresh()
            mut(m)
            result, detail = _call_result(_prop(m, prop), expected)
            if result != "RED":
                failures.append((prop, desc, result, detail))
    finally:
        _fresh()
    return failures


# NC6 square mutations: demand the FIRST named rejection, not just any exception.
# Each reload isolates both localisation declarations and the square predicate.
def _nc6_red(module):
    try:
        module.NC6()
    except AssertionError as exc:
        return str(exc).split(":", 1)[0]
    return None


def _mut_equal_localisation(module):
    module._ELL_TARGET[("w0", "w1")] = "h1"


def _mut_square_always_true(module):
    module._localisation_square_commutes = lambda source, target, effects, internal: True


def _mut_square_always_false(module):
    module._localisation_square_commutes = lambda source, target, effects, internal: False


def _mut_square_only_equality(module):
    module._localisation_square_commutes = lambda source, target, effects, internal: source == target


NC6_MUTATIONS = [
    ("remove the localisation disagreement", _mut_equal_localisation, "NC6.identity-nonlift"),
    ("accept every square", _mut_square_always_true, "NC6.identity-nonlift"),
    ("reject every square", _mut_square_always_false, "NC6.identity-control"),
    ("replace square commutation by map equality", _mut_square_only_equality, "NC6.nonidentity-control"),
]


def check_nc6_mutations():
    import negative_tests as negative
    module = importlib.reload(negative)
    check(_nc6_red(module) is None, "NC6 baseline: unmutated witness and controls must pass")
    for description, mutate, expected in NC6_MUTATIONS:
        module = importlib.reload(negative)
        mutate(module)
        actual = _nc6_red(module)
        check(actual == expected,
              f"NC6 mutation {description}: expected first failure {expected}, got {actual}")
        print(f"[CAUGHT] NC6 {description} -> {actual}")
    importlib.reload(negative)


def selftest():
    print(classifier_selftest())
    failures = run()
    check(not failures, "core mutations FAILED: %s" % failures)
    check_nc6_mutations()
    print(f"teeth audit: OK — all {len(REGISTRY) + len(NC6_MUTATIONS)} mutations are CAUGHT "
          f"({len(REGISTRY)} core-value cases; {len(NC6_MUTATIONS)} NC6 first-failure cases; "
          f"stdlib only, survives -O).")


if __name__ == "__main__":
    selftest()
