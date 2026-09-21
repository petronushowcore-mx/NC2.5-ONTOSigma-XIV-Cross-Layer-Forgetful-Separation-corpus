r"""
deploy_score.py — Deployment-candidate admission gate + scorer for nested substrates.

NEW deployment-side node (NOT part of the sealed XIV bundle core). It operationalises the prose
deployment discipline of the formal companion as a runnable gate. The scored substrate is BUILT FROM
the sealed declaration — every scored quantity (states, edges, burden, capacities, coupling ν, IE
horizon max_len) is taken from the declaration and well-formedness-checked, so nothing scored is a
decoration decoupled from the declaration. Validation requires the image of lower.K to lie in upper.K.
On valid declarations, numerical IE scoring reads the UPPER substrate through its survival margin
(τ = C − Φ) and trajectory-membership; changing upper.K while preserving validation does not change
the score. The LOWER K selects admissible exhaustion trajectories and can change the score.
Existing checks exercise both K-preservation rejection and upper.K scoring invariance.

    sealed declaration (carries the FULL substrate + sealing provenance)
        -> validate()        (strict substrate WELL-FORMEDNESS gate; never crashes; no decoration)
        -> build the upper/lower Sub + ν + max_len  *from the declaration*
        -> IE admission gate ("No IE, no XIV deployment claim")  [this is the IE-STAGE only]
        -> full_admission()  COMBINES the IE-stage with caller-supplied stress + BC audit results

It REUSES the verified m_IE (robustness companion) and Sub (finite_state_harness) — no
re-implementation, so the IE numbers are exactly the battery's machinery applied to the declared
substrate.

Honest scope:
  * `validate()` is a strict WELL-FORMEDNESS gate (types, membership, uniqueness, edge/burden
    consistency, totality of ν, non-negativity, bounded horizon, no unknown/decoration fields). It is
    NOT a semantic completeness audit: true channel-completeness (no undeclared side-channel) and the
    *content* of the event protocol are deployment-side disciplines, not decidable from the declaration.
  * `admit_and_score()` is the IE-STAGE; it never raises (a malformed input is a named rejection).
  * `full_admission()` COMBINES the IE-stage verdict with the cross-observable-stress and BC-audit
    results the CALLER supplies (the caller must have run ledger_family_harness + bc_portability_audit
    on the pair's deployment squares). It does NOT itself run those harnesses — it is a combinator, and
    it trusts the caller-supplied audit artifacts (shaped dicts with artifact_status=='ACCEPTED' + a recorded
    audit_outcome, not bare booleans; "ACCEPTED" is the audit's pass on ITS policy, not a stability claim).

Requires the sibling bundle (`../../harness`, `../../robustness-companion/harness`); not runnable from
this file alone. Uses check() (survives `python -O`). Deterministic. Standard library only.

Run:  PYTHONIOENCODING=utf-8 python3 deploy_score.py
"""
import os, sys, json, hashlib, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "harness"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "robustness-companion", "harness"))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
from fractions import Fraction as Fr
from finite_state_harness import check, Sub
from robustness_harness import m_IE, in_reduction_class, nesting_respects_zero_loops

REQUIRED_LEDGER = ("Phi_S", "C_S", "Phi_i", "C_i", "Adm_i", "nu", "M_i")
LEDGER_FIELDS = {"measured_by", "unit", "frozen_before_event", "sampling_rate", "failure_threshold"}
MAX_HORIZON = 10000     # upper bound on the max_len LENGTH (the sealed IE horizon)
TRAJ_BUDGET = 100_000   # DoS guard: reject if branching**max_len could enumerate more than this — bounds
                        # branching×length, not just length (m_IE materialises every edge-path up to max_len)
# Input-size caps (T2-6): a NAMED rejection — never an OOM/crash — on a pathological declaration, applied
# BEFORE the substrate is built. TRAJ_BUDGET bounds enumeration AFTER build; these bound the RAW declaration.
MAX_STATES, MAX_EDGES, MAX_CHANNELS, MAX_EVENT_KEYS, MAX_STR_LEN = 10_000, 50_000, 1_000, 1_000, 10_000
_SIDE_KEYS = ("states", "edges", "burden", "K", "C")  # substrate-side allow-set — SINGLE source shared by
                        # _validate_side (unknown-field reject) and _meta_invariants (self-closing coverage)
_TOP_KEYS = ("pair_id", "sealed_before_event", "ledger", "substrate", "event", "observation_channels")
_SUB_KEYS = ("lower", "upper", "nu", "max_len")
# EVERY allow-set above (_TOP_KEYS / _SUB_KEYS / _SIDE_KEYS / LEDGER_FIELDS / REQUIRED_LEDGER) is the SINGLE
# source for both validate()'s unknown-field reject AND _meta_invariants()'s self-closing classification —
# so a new field at ANY level fails a CLOSURE check until it is classified (no silent decoration / divergence).


# ----------------------------------------------------------------- strict primitives
def _num(x):
    """Strict numeric: int / rational-string / Fraction only. Rejects bool (True==1 trap) and float
       (3.0==Fraction(3) trap). Any string Python's Fraction accepts is allowed (e.g. '5', '5/3',
       '3.0', '1e-3') — see schema note; sign / zero are checked by the caller."""
    if isinstance(x, bool):
        raise TypeError("boolean is not a valid numeric value")
    if isinstance(x, int):
        return Fr(x)
    if isinstance(x, Fr):
        return x
    if isinstance(x, str) and x.strip():
        return Fr(x)
    raise TypeError(f"expected int / rational-string / Fraction, got {type(x).__name__}={x!r}")


def _meaningful_str(x):
    """A usable identifier string: a str that (a) contains NO control / format character ANYWHERE (Cc / Cf —
       so an embedded zero-width space cannot disguise one identifier as another, e.g. 's<zero-width>0'
       passing as 's0'), (b) has NO leading / trailing whitespace (so 's0' and 's0 ' cannot be two distinct
       identifiers — whitespace spoofing), and (c) is non-empty. '', '   ', a lone zero-width char,
       'real<zero-width>text', and ' padded ' are all rejected; ordinary internal spaces are allowed."""
    if not isinstance(x, str):
        return False
    if any(unicodedata.category(ch) in ("Cc", "Cf") for ch in x):
        return False
    return bool(x) and x == x.strip()


def _build_sub(spec):
    """Build a verified Sub from the declared side-spec (states, edges, burden, K, C). Assumes the
       spec already passed _validate_side; admit_and_score additionally guards with try/except."""
    states = list(spec["states"])
    edges = [tuple(e) for e in spec["edges"]]
    burden = {tuple(k): _num(v) for k, v in spec["burden"]}
    return Sub(states, edges, burden, list(spec["K"]), _num(spec["C"]))


# ----------------------------------------------------------------- substrate well-formedness
def _max_out_degree(side_spec):
    """Largest out-degree over the declared edges of a side (the branching factor of trajectory
       enumeration). Defensive: returns 0 for any malformed shape (flagged elsewhere)."""
    if not isinstance(side_spec, dict) or not isinstance(side_spec.get("edges"), list):
        return 0
    counts = {}
    for e in side_spec["edges"]:
        if isinstance(e, list) and len(e) == 2 and isinstance(e[0], str):
            counts[e[0]] = counts.get(e[0], 0) + 1
    return max(counts.values(), default=0)


def _path_upper_bound(n_states, branching, max_len, cap):
    """Upper bound on the number of lower edge-paths of length 0..max_len that Sub.trajs materialises
       (n_states roots, each step <= branching successors): sum_{k=0..L} n_states * branching**k. Computed
       iteratively with EARLY EXIT at cap+1 — no big-int, no enumeration. This covers ALL branching regimes:
       n_states for B==0, the LINEAR n_states*(L+1) for B==1 (which a branching**length guard misses), and
       the exponential geometric sum for B>=2."""
    total = layer = max(n_states, 0)
    for _ in range(max(max_len, 0)):
        layer *= branching
        total += layer
        if total > cap:
            return cap + 1
    return total


def _validate_side(spec, side):
    r = []
    if not isinstance(spec, dict):
        return [f"substrate.{side} must be an object"]
    extra = set(spec) - set(_SIDE_KEYS)
    if extra:
        r.append(f"substrate.{side} has unknown field(s) {sorted(extra)} (no decoration permitted)")

    states = spec.get("states")
    if not isinstance(states, list) or not states or not all(_meaningful_str(s) for s in states):
        r.append(f"substrate.{side}.states must be a non-empty list of non-blank strings")
        states = []
    elif len(set(states)) != len(states):
        r.append(f"substrate.{side}.states has duplicate states")
    state_set = {s for s in states if isinstance(s, str)}

    edges, edge_set = spec.get("edges"), set()
    if not isinstance(edges, list) or not all(
            isinstance(e, list) and len(e) == 2 and all(_meaningful_str(x) for x in e) for e in (edges or [])):
        r.append(f"substrate.{side}.edges must be a list of [a, b] string-pairs")
    else:
        for a, b in edges:
            if a not in state_set or b not in state_set:
                r.append(f"substrate.{side}.edge [{a}, {b}] has an endpoint not in states"); break
            if (a, b) in edge_set:
                r.append(f"substrate.{side}.edges has a duplicate edge [{a}, {b}] (silent set-collapse forbidden)"); break
            edge_set.add((a, b))

    K = spec.get("K")
    if not isinstance(K, list) or not K or not all(_meaningful_str(s) for s in K) or not set(K) <= state_set:
        r.append(f"substrate.{side}.K must be a non-empty list of declared states (subset of states)")
    elif len(set(K)) != len(K):
        r.append(f"substrate.{side}.K has duplicate states (silent set-collapse forbidden)")

    try:
        if _num(spec.get("C")) <= 0:
            r.append(f"substrate.{side}.C must be a positive capacity")
    except (TypeError, ValueError, ZeroDivisionError):
        r.append(f"substrate.{side}.C must be a strict positive numeric (int / rational-string), not bool/float")

    burden = spec.get("burden")
    if not isinstance(burden, list):
        r.append(f"substrate.{side}.burden must be a list of [edge, value] pairs")
    else:
        seen_burden = set()
        for item in burden:
            if not (isinstance(item, list) and len(item) == 2 and isinstance(item[0], list)
                    and len(item[0]) == 2 and all(_meaningful_str(x) for x in item[0])):
                r.append(f"substrate.{side}.burden item must be [[a, b], value] with string endpoints"); break
            e = tuple(item[0])
            if e not in edge_set:
                r.append(f"substrate.{side}.burden declares an entry for non-edge {item[0]}"); break
            if e in seen_burden:
                r.append(f"substrate.{side}.burden has a duplicate entry for edge {item[0]} "
                         f"(silent dict-collapse forbidden — last value would win, order-dependent)"); break
            seen_burden.add(e)
            try:
                if _num(item[1]) < 0:
                    r.append(f"substrate.{side}.burden value must be >= 0"); break
            except (TypeError, ValueError, ZeroDivisionError):
                r.append(f"substrate.{side}.burden has a non-strict-numeric value"); break
        else:
            # for/else: only when the burden list is fully well-formed (no break) — require TOTAL
            # coverage so a declared edge cannot lack a burden (a missing burden is not an implicit
            # zero — Sub.phi_edge is a strict dict lookup → it would KeyError on traversal, breaking
            # "declared == scored"; an intended zero-burden edge must be declared explicitly as "0").
            missing = edge_set - seen_burden
            if missing:
                r.append(f"substrate.{side}.burden has no value for declared edge(s) "
                         f"{sorted(map(list, missing))} — every declared edge must declare a burden "
                         f"(total coverage; no implicit-zero edge)")
    return r


def _input_caps(decl):
    """Hard input-size caps (T2-6): a NAMED rejection (never an OOM/crash) on a pathological declaration,
       checked BEFORE the substrate is built. Every read is guarded so this never raises on malformed input;
       the string walk is iterative and bounded (no recursion-depth / unbounded-stack risk)."""
    r = []
    if not isinstance(decl, dict):
        return r
    sub = decl.get("substrate")
    if isinstance(sub, dict):
        for side in ("lower", "upper"):
            sd = sub.get(side)
            if isinstance(sd, dict):
                st, ed = sd.get("states"), sd.get("edges")
                if isinstance(st, list) and len(st) > MAX_STATES:
                    r.append(f"substrate.{side}.states ({len(st)}) exceeds MAX_STATES={MAX_STATES} (input-size cap)")
                if isinstance(ed, list) and len(ed) > MAX_EDGES:
                    r.append(f"substrate.{side}.edges ({len(ed)}) exceeds MAX_EDGES={MAX_EDGES} (input-size cap)")
        nu = sub.get("nu")
        if isinstance(nu, list) and len(nu) > 2 * MAX_STATES:
            r.append(f"substrate.nu ({len(nu)}) exceeds cap {2 * MAX_STATES} (input-size cap)")
    ch = decl.get("observation_channels")
    if isinstance(ch, list) and len(ch) > MAX_CHANNELS:
        r.append(f"observation_channels ({len(ch)}) exceeds MAX_CHANNELS={MAX_CHANNELS} (input-size cap)")
    ev = decl.get("event")
    if isinstance(ev, dict) and len(ev) > MAX_EVENT_KEYS:
        r.append(f"event has more than MAX_EVENT_KEYS={MAX_EVENT_KEYS} keys (input-size cap)")
    # any oversized declared string OR list anywhere — iterative, bounded (one named reason, then stop).
    # An oversized list is REJECTED (not silently skipped): otherwise an over-MAX_STR_LEN string could hide
    # inside a list longer than _bound and escape the string cap (the cap claims "any oversized string anywhere").
    stack, seen, _bound = [decl], 0, MAX_EDGES + MAX_STATES + 8
    while stack and seen < 5_000_000:
        o = stack.pop(); seen += 1
        if isinstance(o, str):
            if len(o) > MAX_STR_LEN:
                r.append(f"a declared string exceeds MAX_STR_LEN={MAX_STR_LEN} (input-size cap)"); break
        elif isinstance(o, list):
            if len(o) > _bound:
                r.append(f"a declared list ({len(o)}) exceeds the input-size cap {_bound} (input-size cap)"); break
            stack.extend(o)
        elif isinstance(o, dict):
            for k, v in o.items():
                stack.append(k); stack.append(v)
    return r


def validate(decl):
    """Strict well-formedness gate. Returns (ok, reasons). NEVER crashes (a non-object declaration is
       named, not raised). Every failure is named. Rejects unknown/decoration fields at every level, so
       a declaration cannot carry a sealed claim that never reaches scoring."""
    if not isinstance(decl, dict):
        return (False, ["declaration must be a JSON object"])
    _caps = _input_caps(decl)
    if _caps:
        return (False, _caps)        # T2-6: input-size caps — named rejection BEFORE build (never OOM/crash)
    reasons = []
    extra_top = set(decl) - set(_TOP_KEYS)
    if extra_top:
        reasons.append(f"unknown top-level field(s) {sorted(extra_top)} (no decoration permitted)")
    if decl.get("sealed_before_event") is not True:
        reasons.append("sealed_before_event must be boolean true (not merely truthy)")
    if not _meaningful_str(decl.get("pair_id")):
        reasons.append("pair_id must be a non-blank string")

    ledger = decl.get("ledger")
    if not isinstance(ledger, dict):
        reasons.append("ledger must be an object")
        ledger = {}
    else:
        extra_l = set(ledger) - set(REQUIRED_LEDGER)
        if extra_l:
            reasons.append(f"ledger has unknown entr(ies) {sorted(extra_l)} (post-hoc decoration forbidden)")
    for key in REQUIRED_LEDGER:
        entry = ledger.get(key)
        if not isinstance(entry, dict):
            reasons.append(f"ledger '{key}' must be an object")
            continue
        extra_f = set(entry) - LEDGER_FIELDS
        if extra_f:
            reasons.append(f"ledger '{key}' has unknown field(s) {sorted(extra_f)} (post-hoc / extra fields forbidden)")
        if entry.get("frozen_before_event") is not True:
            reasons.append(f"ledger '{key}' not frozen before event (must be boolean true)")
        if not _meaningful_str(entry.get("measured_by")):
            reasons.append(f"ledger '{key}' measured_by must be a non-blank string")
        if not _meaningful_str(entry.get("unit")):
            reasons.append(f"ledger '{key}' unit must be a non-blank string")
        # optional provenance fields — content-checked WHEN PRESENT, matching the schema, so the runtime
        # stays >= schema-strict (no looser-than-schema gap on sampling_rate / failure_threshold):
        if "sampling_rate" in entry and not _meaningful_str(entry.get("sampling_rate")):
            reasons.append(f"ledger '{key}' sampling_rate, if present, must be a non-blank string (schema: string)")
        if "failure_threshold" in entry:
            ft = entry.get("failure_threshold")
            if not ((isinstance(ft, int) and not isinstance(ft, bool)) or _meaningful_str(ft)):
                reasons.append(f"ledger '{key}' failure_threshold, if present, must be an int or non-blank string "
                               f"(schema: [string, integer]) — not bool/float/null/list")

    sub = decl.get("substrate")
    if not isinstance(sub, dict):
        reasons.append("substrate must be an object (the single source of the scored dynamics)")
    else:
        extra_s = set(sub) - set(_SUB_KEYS)
        if extra_s:
            reasons.append(f"substrate has unknown field(s) {sorted(extra_s)} (no decoration permitted)")
        side_reasons = (_validate_side(sub.get("lower"), "lower")
                        + _validate_side(sub.get("upper"), "upper"))
        reasons += side_reasons
        if side_reasons:
            return False, reasons  # Later state/edge/K reads require well-formed sides.
        lo_states = {s for s in ((sub.get("lower") or {}).get("states", []) if isinstance(sub.get("lower"), dict) else []) if isinstance(s, str)}
        up_states = {s for s in ((sub.get("upper") or {}).get("states", []) if isinstance(sub.get("upper"), dict) else []) if isinstance(s, str)}
        nu = sub.get("nu")
        if not isinstance(nu, list) or not nu or not all(
                isinstance(p, list) and len(p) == 2 and all(_meaningful_str(x) for x in p) for p in nu):
            reasons.append("substrate.nu must be a non-empty list of [lower_state, upper_state] string-pairs")
        else:
            lowers = [p[0] for p in nu]
            uppers = [p[1] for p in nu]
            if len(set(lowers)) != len(lowers):
                reasons.append("substrate.nu has duplicate lower-state mappings (silent dict-collapse forbidden)")
            # H1 — ν must be INJECTIVE (a monic AdmDyn-morphism, Def 2.2): distinct lower states must map
            # to distinct upper states. The core harness enforces this (NC1); the gate must too — a
            # non-injective ν collapses lower identity into one upper state.
            if len(set(uppers)) != len(uppers):
                reasons.append("substrate.nu must be injective / monic (Def 2.2): distinct lower states "
                               "must map to distinct upper states (non-injective ν collapses identity)")
            bad = False
            for lo, up in nu:
                if lo not in lo_states:
                    reasons.append(f"substrate.nu maps an unknown lower state '{lo}'"); bad = True; break
                if up not in up_states:
                    reasons.append(f"substrate.nu maps to an unknown upper state '{up}'"); bad = True; break
            if not bad and lo_states and set(lowers) != lo_states:
                reasons.append("substrate.nu must map every lower state exactly once (total coupling)")
            # H2 / H2b — when ν is well-typed, total, and key-unique, it must be an AdmDyn-morphism (Def 2.2):
            # EDGE-PRESERVING (every declared lower edge maps to a declared upper edge) and ADMISSIBILITY-
            # PRESERVING (every lower.K state maps into upper.K). Edge-level suffices: the pushforward is
            # state-wise and the property is closed under concatenation, so it is horizon-independent (no
            # trajectory / max_len loop needed). Guarded so validate() never crashes on a malformed side —
            # those errors are already named above; here we only read clean, total, key-unique data.
            if not bad and len(set(lowers)) == len(lowers) and lo_states and set(lowers) == lo_states:
                numap = {lo: up for lo, up in nu}
                lo_edges = (sub.get("lower") or {}).get("edges")
                up_edges = (sub.get("upper") or {}).get("edges")
                _wf = lambda es: isinstance(es, list) and all(
                    isinstance(e, list) and len(e) == 2 and all(isinstance(x, str) for x in e) for e in es)
                if _wf(lo_edges) and _wf(up_edges):
                    up_edge_set = {tuple(e) for e in up_edges}
                    for a, b in lo_edges:
                        if a in numap and b in numap and (numap[a], numap[b]) not in up_edge_set:
                            reasons.append(f"substrate.nu is not edge-preserving (Def 2.2 AdmDyn-morphism): "
                                           f"lower edge [{a}, {b}] maps to [{numap[a]}, {numap[b]}], not a "
                                           f"declared upper edge"); break
                lo_K = (sub.get("lower") or {}).get("K")
                up_K = (sub.get("upper") or {}).get("K")
                if isinstance(lo_K, list) and isinstance(up_K, list):
                    up_K_set = {s for s in up_K if isinstance(s, str)}
                    for s in lo_K:
                        if isinstance(s, str) and s in numap and numap[s] not in up_K_set:
                            reasons.append(f"substrate.nu is not admissibility-preserving (Def 2.2): "
                                           f"lower.K state '{s}' maps to '{numap[s]}' outside upper.K"); break
        ml = sub.get("max_len")
        if isinstance(ml, bool) or not isinstance(ml, int) or ml < 1 or ml > MAX_HORIZON:
            reasons.append(f"substrate.max_len must be an integer in [1, {MAX_HORIZON}] (the SEALED IE horizon)")
        else:
            # DoS guard: m_IE materialises EVERY lower edge-path up to max_len (Sub.trajs enumerates from
            # every state). The path count is bounded by N*(1 + B + ... + B**L): exponential for B>=2 but
            # LINEAR N*(L+1) for B==1 and N for B==0 — so a guard on B**L alone misses a B==1 blow-up (many
            # states × long horizon). Bound the TOTAL lower path count (early-exit, no big-int) and refuse
            # past the budget. LOWER only: the upper is touched via push + is_path, never enumerated, so
            # upper branching does NOT drive cost (bounding on it would falsely reject a low-lower pair).
            N = len(lo_states)
            B = _max_out_degree(sub.get("lower"))
            if _path_upper_bound(N, B, ml, TRAJ_BUDGET) > TRAJ_BUDGET:
                reasons.append(f"declared LOWER substrate would enumerate > {TRAJ_BUDGET} trajectories "
                               f"(states={N}, branching={B}, horizon={ml}) — refused (enumeration / DoS guard "
                               f"bounds TOTAL lower paths N*(1+B+...+B**L), not just branching**length)")

    ev = decl.get("event")
    if not isinstance(ev, dict) or not ev:
        reasons.append("event protocol must be a non-empty object (presence enforced; content is deployment-semantic)")

    chans = decl.get("observation_channels")
    if not isinstance(chans, list) or not chans or not all(_meaningful_str(c) for c in chans):
        reasons.append("observation_channels must be a non-empty list of non-blank strings (declaration check, not semantic completeness)")
    return (len(reasons) == 0, reasons)


# ----------------------------------------------------------------- admission (IE-stage) + full
def _positive_path_bound(lower):
    """Longest admissible positive path in EDGES, after the reduction DAG check.

    The declaration builder uses stay-in-K; zero self-loops are removed. This
    helper is only called on that validated, recognized finite-reduction class.
    """
    outgoing = {x: [] for x in lower.K}
    incoming = {x: 0 for x in lower.K}
    for a, b in lower.E:
        if a in lower.K and b in lower.K and lower.phi_edge((a, b)) > 0:
            outgoing[a].append(b)
            incoming[b] += 1
    ready = [x for x in incoming if incoming[x] == 0]
    distance = {x: 0 for x in lower.K}
    while ready:
        a = ready.pop()
        for b in outgoing[a]:
            distance[b] = max(distance[b], distance[a] + 1)
            incoming[b] -= 1
            if incoming[b] == 0:
                ready.append(b)
    return max(distance.values(), default=0)


def admit_and_score(decl):
    """IE-STAGE. Builds the scored substrate FROM the declaration (declared == scored) and classifies
       by Independent-Exhaustion. NEVER raises: a malformed declaration that slips past validation is
       a named rejection, not a crash. NOT a full deployment-candidate admission — see full_admission()."""
    ok, reasons = validate(decl)
    if not ok:
        return {"verdict": "REJECTED (under-declared)", "reasons": reasons, "ie_admitted": False, "stage": "validation"}
    certified_role_bound = False
    reduction_horizon = None
    try:
        sub = decl["substrate"]
        upper, lower = _build_sub(sub["upper"]), _build_sub(sub["lower"])
        nu = {a: b for a, b in sub["nu"]}
        m = m_IE(upper, lower, nu, sub["max_len"])
        if m is None:
            # The recognizers establish the supported reduction assumptions; the
            # sealed enumeration must ALSO cover the longest positive path in edges.
            if in_reduction_class(lower) and nesting_respects_zero_loops(upper, lower, nu):
                reduction_horizon = _positive_path_bound(lower)
                certified_role_bound = sub["max_len"] >= reduction_horizon
    except Exception as e:                                       # belt-and-suspenders: gate never crashes
        return {"verdict": f"REJECTED (build/score error: {type(e).__name__})", "reasons": [str(e)],
                "ie_admitted": False, "stage": "build"}
    if m is None:
        if certified_role_bound:
            return {"verdict": "ROLE-BOUND / out-of-scope — CERTIFIED (no IE in the finite-reduction class, Theorem R)",
                    "m_IE": None, "ie_admitted": False, "role_bound_certified": True, "stage": "IE",
                    "reduction_horizon": reduction_horizon,
                    "note": "No IE witness up to the sealed horizon, the pair meets the supported finite-reduction "
                            "assumptions, AND max_len covers the positive-path bound in edges (Theorem R). "
                            "This certifies global no-IE on that declared class. No XIV deployment claim."}
        gap = ("finite-reduction assumptions not established" if reduction_horizon is None else
               f"sealed horizon {sub['max_len']} is below the required {reduction_horizon} edges")
        return {"verdict": "NO_IE_WITNESS_WITHIN_SEALED_HORIZON (role-bound NOT certified)",
                "m_IE": None, "ie_admitted": False, "role_bound_certified": False, "stage": "IE",
                "reduction_horizon": reduction_horizon,
                "note": "No IE witness up to the sealed horizon; " + gap + ". Absence within this horizon "
                        "does not certify global no-IE. Truncated result, not a ROLE-BOUND certificate."}
    band = "ROBUST" if m > 0 else "BOUNDARY-FRAGILE"
    return {"verdict": f"IE-ADMITTED — {band}", "m_IE": m, "ie_admitted": True, "stage": "IE",
            "note": "IE-stage only; a complete candidate packet also needs cross-observable stress + BC audit (full_admission).",
            "falsifiers": [
                "with skeleton and admissibility fixed, an IE-losing perturbation smaller than m_IE in each "
                "margin coordinate (u, ell), or smaller than m_IE/2 in the four-scalar sup norm, would refute "
                "FD-1; perturbations outside these strict bounds need not flip the verdict",
                "a preregistered adequate survey finds no asymmetric load event on this pair",
                "the imposed cross-layer effect varies under a matched-pair source-localisation change (kills XIV.2)",
            ]}


def declaration_sha256(decl):
    """Canonical SHA-256 of a declaration (sorted-key, compact JSON). A bound audit artifact carries this
       digest plus the pair_id, so it cannot be replayed against a DIFFERENT declaration (anti-reuse).
       `default=str` canonicalises any non-JSON numeric the gate accepts (e.g. a Fraction passed in via
       `_num`) to its string form, so a Fraction-valued declaration hashes deterministically instead of
       raising — keeping declaration_sha256 consistent with what validate() admits (no crash path). NOTE (future work):
       this is sorted-key + `default=str`, NOT a fully canonical numeric normalisation — two semantically-equal
       declarations (e.g. int 3 vs Fraction(3,1)) may differ in digest; canonical numeric normalisation is deferred."""
    canon = json.dumps(decl, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()


# Per-kind ACCEPTED audit-outcome allowlist (the outcome is GATED per slot, NOT "any non-blank string").
# The BC slot is pass/fail: the deployment rule is "portability holds IFF the model-change square is
# BC-exact", so a NOT_PORTABLE / DEFECTIVE / INCONCLUSIVE BC outcome must NOT complete a candidate packet,
# even when the artifact's own artifact_status is "ACCEPTED". The cross-observable-stress slot is a
# disclosure audit whose honest narrow-negative outcome SPLIT_DISCLOSED is admissible (not relabelled a
# stability pass). An out-of-allowlist outcome — or an unknown audit_kind — fails the slot.
_OUTCOME_ALLOW = {
    "bc_portability":           frozenset({"PORTABLE", "BC_EXACT"}),
    "cross_observable_stress":  frozenset({"SPLIT_DISCLOSED"}),   # the stress audit's only emitted outcome is the disclosed narrow-negative
}

def _audit_pass(artifact, decl, expected_kind):
    """VALIDITY + OUTCOME-PRESENCE + BINDING + KIND check on a caller-supplied audit RESULT — a dict that
       (a) carries `artifact_status == "ACCEPTED"` — the audit's own pass/fail on ITS declared policy (NOT a
       claim of stability / observable-freeness); a `"REJECTED"` audit, or no status, fails here; (b) carries an `audit_outcome`
       ADMISSIBLE FOR ITS SLOT (`_OUTCOME_ALLOW[expected_kind]`): the BC slot requires PORTABLE / BC_EXACT — a
       NOT_PORTABLE / DEFECTIVE BC outcome does NOT complete a packet (deployment rule: portability holds IFF
       BC-exact); the cross-observable-stress slot admits only the honest disclosure outcome SPLIT_DISCLOSED; an out-of-allowlist outcome fails; (c) is bound to
       THIS declaration (matching pair_id + declaration_sha256, anti-replay); (d) is TYPED to the slot it fills
       (audit_kind == expected_kind — a cross-observable artifact cannot satisfy the BC slot or vice-versa; one
       artifact cannot fill both slots); (e) carries provenance: a non-blank `producer`, a 64-hex
       `evidence_sha256` (hash of the audit's examined evidence), a non-blank `artifact_version`, and a non-blank
       `result_summary`. A bare True / None / unbound / untyped / status-less artifact is rejected. The split of
       `artifact_status` (validity — did the audit accept, per its OWN policy, which per §6 MAY accept a disclosed
       observable split) from `audit_outcome` (the descriptive result) is deliberate; the OUTCOME VALUE is
       additionally slot-gated (above) — a documented narrow-negative `SPLIT_DISCLOSED` is admitted for the stress
       slot and not relabelled a stability "pass", while a NOT_PORTABLE BC outcome is REFUSED rather than
       recorded-and-passed. It does NOT re-verify the evidence CONTENT behind an admitted outcome — the trust in
       the audit's status is disclosed, not removed; `evidence_sha256` is shape-checked (64-hex),
       not recomputed (content re-verification is producer-coupled future work)."""
    return (isinstance(artifact, dict)
            and artifact.get("artifact_status") == "ACCEPTED"
            and isinstance(artifact.get("audit_outcome"), str)
            and artifact.get("audit_outcome") in _OUTCOME_ALLOW.get(expected_kind, frozenset())
            and artifact.get("pair_id") == decl.get("pair_id")
            and artifact.get("declaration_sha256") == declaration_sha256(decl)
            and artifact.get("audit_kind") == expected_kind
            and isinstance(artifact.get("producer"), str) and artifact["producer"].strip() != ""
            and isinstance(artifact.get("evidence_sha256"), str) and len(artifact["evidence_sha256"]) == 64
            and set(artifact["evidence_sha256"].lower()) <= set("0123456789abcdef")
            and isinstance(artifact.get("artifact_version"), str) and artifact["artifact_version"].strip() != ""
            and isinstance(artifact.get("result_summary"), str) and artifact["result_summary"].strip() != "")


def full_admission(decl, observable_audit=None, bc_audit=None):
    """Records the CONJUNCTION of the IE-stage verdict with caller-supplied audit ARTIFACTS (not bare
       booleans): `observable_audit` (e.g. from the cross-observable stress audit `ledger_family_harness.py`, audit_kind 'cross_observable_stress')
       and `bc_audit` (from the BC portability audit, audit_kind 'bc_portability'). Each must be an ACCEPTED
       audit artifact — `artifact_status == "ACCEPTED"` (the audit's own pass on ITS policy) with a recorded
       `audit_outcome` — bound to THIS declaration (pair_id + declaration_sha256, anti-replay) AND TYPED to its
       slot (audit_kind) with provenance (producer / evidence_sha256 / artifact_version / result_summary) — see
       `_audit_pass`. A single artifact CANNOT satisfy both slots (kind typing); a bare `True` / unbound / untyped
       / status-less artifact is rejected. It is **NOT a verifier and NOT an audit runner** — a recorded
       conjunction; it checks each artifact's status + outcome-admissibility (slot-gated) + binding + kind + provenance shape, it
       does NOT re-run the audits or re-verify their evidence content. Split-policy (F4): the cross-observable
       stress is a documented NARROW NEGATIVE result that legitimately SPLITS across observables (it is not
       observable-free); the audit records that as `audit_outcome == "SPLIT_DISCLOSED"` and still sets
       `artifact_status == "ACCEPTED"` per its own policy — the descriptive split is NOT relabelled a stability
       pass, and the gate trusts the audit's status, it does not re-adjudicate stability. The BC slot, by
       contrast, is OUTCOME-GATED: only a PORTABLE / BC_EXACT BC outcome completes a packet — a NOT_PORTABLE /
       DEFECTIVE BC result is refused (deployment rule: portability holds IFF BC-exact). Therefore
       `candidate_packet_complete=True` is a recorded conjunction of typed, declaration-bound ACCEPTED audit artifacts, NOT
       an independently-verified deployment verdict (and never a physical-witness verdict)."""
    r = admit_and_score(decl)
    if not r["ie_admitted"]:
        return {**r, "candidate_packet_complete": False}
    missing = [n for n, a, kind in (("cross-observable-stress", observable_audit, "cross_observable_stress"),
                                    ("bc-portability-audit", bc_audit, "bc_portability")) if not _audit_pass(a, decl, kind)]
    if missing:
        return {**r, "candidate_packet_complete": False,
                "verdict": r["verdict"] + " — NOT a complete candidate packet (no accepted audit artifact for: " + ", ".join(missing) + ")"}
    return {**r, "candidate_packet_complete": True,
            "verdict": r["verdict"] + " + deployment-candidate (recorded combination of completed, declaration-bound "
                                      "ACCEPTED audit artifacts: cross-observable stress + BC audit — a recorded "
                                      "combination, NOT a verifier, NOT a stability pass, NOT independently verified here)"}


# ----------------------------------------------------------------- teeth / mutation selftest
def _decl(sealed=True, frozen=True, channels=("video", "trajectory"), drop=None,
          lower_burden="5", c_i=3, c_s=20, max_len=3, event=True):
    """Self-contained declaration carrying the FULL substrate. Defaults give a robust overshoot
       (lower burden 5 > C_i 3, cheap upper) -> m_IE = 2. Flags break one invariant at a time."""
    ledger = {k: {"measured_by": f"procedure::{k}", "unit": "declared-unit", "frozen_before_event": frozen}
              for k in REQUIRED_LEDGER}
    if drop:
        del ledger[drop]
    d = {"pair_id": "toy-pair", "sealed_before_event": sealed, "ledger": ledger,
         "substrate": {
             "lower": {"states": ["s0", "s1"], "edges": [["s0", "s1"]],
                       "burden": [[["s0", "s1"], lower_burden]], "K": ["s0", "s1"], "C": c_i},
             "upper": {"states": ["w0", "w1"], "edges": [["w0", "w1"]],
                       "burden": [[["w0", "w1"], "1"]], "K": ["w0", "w1"], "C": c_s},
             "nu": [["s0", "w0"], ["s1", "w1"]], "max_len": max_len},
         "observation_channels": list(channels)}
    if event:
        d["event"] = {"upper_action": "declared-gesture", "held_fixed": True, "same_event": "declared-criterion"}
    return d


def _meta_invariants():
    """The 'declared≠scored forever' layer — SELF-CLOSING invariants quantified over the SAME allow-sets
       validate() enforces, so a NEW field cannot silently become a decorative/collapsing divergence:
         (1) no-collapse, DERIVED — every list-valued substrate field rejects a duplicate variant
             (map-valued nu/burden: dup key with a DIVERGENT value; set-valued states/edges/K: dup element),
             with a CLOSURE check that the dup-tooth set covers every list-valued side key in _SIDE_KEYS.
         (2) permutation invariance — reordering set-like fields leaves (m_IE, ie_admitted, verdict) identical.
         (3) purity — admit_and_score is a pure function of the declaration (no in-place mutation; deepcopy-equal).
         (4) classification completeness — every (side, key) in _SIDE_KEYS is tagged scored / inert / anchor,
             FAILING if any is unclassified, with representative teeth that the three behaviours hold.
       check()-based (-O-safe); compares lengths/values, not iteration order (deterministic)."""
    import copy as _copy

    def _m(path, v):
        d = _decl(); cur = d
        for k in path[:-1]:
            cur = cur[k]
        cur[path[-1]] = v
        return d

    def verdict(d):
        o = admit_and_score(d)
        return (o.get("m_IE"), o["ie_admitted"], o["verdict"])

    base = verdict(_decl())

    # ---- (1) no-collapse, derived from _SIDE_KEYS + nu --------------------------------------
    map_dups = {  # map-valued: dup key with a DIVERGENT value (would change the score under last-wins)
        "lower.burden": (["substrate", "lower", "burden"], [[["s0", "s1"], "5"], [["s0", "s1"], "9"]]),
        "upper.burden": (["substrate", "upper", "burden"], [[["w0", "w1"], "1"], [["w0", "w1"], "7"]]),
        "nu":           (["substrate", "nu"], [["s0", "w0"], ["s0", "w1"], ["s1", "w1"]]),
    }
    set_dups = {  # set-valued: dup element (silent set()-collapse forbidden) — BOTH lower AND upper sides
        "lower.states": (["substrate", "lower", "states"], ["s0", "s1", "s1"]),
        "lower.edges":  (["substrate", "lower", "edges"], [["s0", "s1"], ["s0", "s1"]]),
        "lower.K":      (["substrate", "lower", "K"], ["s0", "s1", "s1"]),
        "upper.states": (["substrate", "upper", "states"], ["w0", "w1", "w1"]),
        "upper.edges":  (["substrate", "upper", "edges"], [["w0", "w1"], ["w0", "w1"]]),
        "upper.K":      (["substrate", "upper", "K"], ["w0", "w1", "w1"]),
    }
    for name, (path, dup) in {**map_dups, **set_dups}.items():
        check(not validate(_m(path, dup))[0], f"meta (1) no-collapse: duplicate in '{name}' must be rejected")
    covered = {n.split(".")[1] for n in {**map_dups, **set_dups} if "." in n}
    list_valued = set(_SIDE_KEYS) - {"C"}                       # every side key except the scalar capacity
    check(list_valued <= covered,
          f"meta (1) CLOSURE: every list-valued side key needs a dup-tooth; missing {list_valued - covered}")

    # ---- (2) permutation invariance ---------------------------------------------------------
    perm = _decl()
    perm["substrate"]["nu"] = [["s1", "w1"], ["s0", "w0"]]
    perm["substrate"]["lower"]["states"] = ["s1", "s0"]
    perm["substrate"]["lower"]["K"] = ["s1", "s0"]
    check(verdict(perm) == base, "meta (2) permutation: reordering set-like fields must not change the verdict")

    # ---- (3) purity -------------------------------------------------------------------------
    d = _decl(); snap = _copy.deepcopy(d); _ = verdict(d)
    check(d == snap, "meta (3) purity: admit_and_score must not mutate the declaration in place")
    check(verdict(_copy.deepcopy(_decl())) == base, "meta (3) purity: same declaration -> identical verdict")

    # ---- (4) self-closing scored / inert / anchor classification ----------------------------
    CLASSIFICATION = {
        "lower.states": "anchor", "lower.edges": "anchor", "lower.burden": "scored", "lower.K": "scored", "lower.C": "scored",
        "upper.states": "anchor", "upper.edges": "anchor", "upper.burden": "scored", "upper.K": "inert",  "upper.C": "scored",
    }
    for side in ("lower", "upper"):                              # CLOSURE: every side key must be classified
        for key in _SIDE_KEYS:
            check(f"{side}.{key}" in CLASSIFICATION,
                  f"meta (4) CLOSURE: substrate.{side}.{key} is unclassified — tag it scored/inert/anchor")
    # representative teeth that each class behaves as tagged:
    for path, alt in (  # SCORED -> perturbing to a valid alternative MUST move the verdict
            (["substrate", "lower", "burden"], [[["s0", "s1"], "3"]]),
            (["substrate", "lower", "K"], ["s0"]),
            (["substrate", "lower", "C"], 100),
            (["substrate", "upper", "C"], 1),
            (["substrate", "upper", "burden"], [[["w0", "w1"], "50"]])):
        check(verdict(_m(path, alt)) != base, f"meta (4) scored field {path[-2:]} must move the verdict")
    for path, alt in (  # INERT -> perturbing among valid alternatives must NOT move the verdict
            (["pair_id"], "another-pair"),
            (["ledger", "C_i", "measured_by"], "another-procedure"),
            (["event", "upper_action"], "another-gesture")):
        check(verdict(_m(path, alt)) == base, f"meta (4) inert field {path[-1]} must NOT move the verdict")
    # upper.K is IE-inert at SCORING, but K-preservation (Def 2.2) now requires every ν-image of a lower.K
    # state to stay in upper.K — so probe inertness by toggling an upper.K state OUTSIDE ν's image: add a
    # state w2 not in ν's range and toggle its upper.K membership. The verdict must not move either way.
    uk_off = _decl(); uk_off["substrate"]["upper"]["states"] = ["w0", "w1", "w2"]; uk_off["substrate"]["upper"]["K"] = ["w0", "w1"]
    uk_on = _decl();  uk_on["substrate"]["upper"]["states"] = ["w0", "w1", "w2"];  uk_on["substrate"]["upper"]["K"] = ["w0", "w1", "w2"]
    check(verdict(uk_off) == base and verdict(uk_on) == base,
          "meta (4) inert field upper.K (toggling an out-of-ν-image state w2) must NOT move the verdict")
    # ANCHOR -> a valid structural widening (superset states; edges/nu still ⊆ states) gates legality
    # but is not a scored quantity, so it must not move the verdict:
    check(verdict(_m(["substrate", "upper", "states"], ["w0", "w1", "w2"])) == base,
          "meta (4) structural-anchor upper.states (validate-only) must not move the verdict")

    # ---- (5) ledger allow-set is content-COMPLETE — the LEDGER_FIELDS analogue of the _SIDE_KEYS closure.
    # Every member of LEDGER_FIELDS must be content-checked (a schema-violating value REJECTED), so a future
    # optional ledger field added to the allow-set without a content-check fails this CLOSURE. (This is the
    # gap this closes: sampling_rate / failure_threshold were once in the allow-set but unchecked.)
    ledger_bad = {"measured_by": 123, "unit": "   ", "frozen_before_event": "no",
                  "sampling_rate": 999, "failure_threshold": [1, 2]}
    for fld in LEDGER_FIELDS:
        check(fld in ledger_bad, f"meta (5) CLOSURE: ledger allow-set field '{fld}' has no content-check tooth")
        check(not validate(_m(["ledger", "C_i", fld], ledger_bad[fld]))[0],
              f"meta (5) ledger field '{fld}' must reject schema-violating content {ledger_bad[fld]!r}")
    d = _decl(); d["ledger"]["C_i"]["sampling_rate"] = "10Hz"; d["ledger"]["C_i"]["failure_threshold"] = 5
    check(validate(d)[0], "meta (5) valid optional ledger fields (sampling_rate str, failure_threshold int) must PASS")

    # ---- (6) top-level allow-set self-closing (_TOP_KEYS) — every field classified gate/container/presence ----
    TOP_CLASS = {"pair_id": "presence", "sealed_before_event": "gate", "ledger": "container",
                 "substrate": "container", "event": "presence", "observation_channels": "presence"}
    for k in _TOP_KEYS:
        check(k in TOP_CLASS, f"meta (6) CLOSURE: top-level field '{k}' unclassified (gate/container/presence)")
    check(not validate(_m(["sealed_before_event"], False))[0], "meta (6) gate: sealed_before_event=False must reject")
    check(not validate(_m(["pair_id"], "   "))[0], "meta (6) presence: blank pair_id must reject")

    # ---- (7) substrate-level allow-set self-closing (_SUB_KEYS) — every field is a scored input ----
    SUB_CLASS = {"lower": "scored", "upper": "scored", "nu": "scored", "max_len": "scored"}
    for k in _SUB_KEYS:
        check(k in SUB_CLASS, f"meta (7) CLOSURE: substrate-level field '{k}' unclassified (must be scored)")
    check(verdict(_m(["substrate", "nu"], [["s0", "w1"], ["s1", "w0"]])) != base,
          "meta (7) scored: remapping nu must move the verdict")

    print("  meta-invariants: no-collapse (derived over every list-valued side field incl. edges/K) + "
          "permutation + purity + scored/inert/anchor classification — and EVERY allow-set is self-closing "
          "(_TOP_KEYS / _SUB_KEYS / _SIDE_KEYS / LEDGER_FIELDS): a new field at ANY level fails CLOSURE until "
          "classified + toothed, so declared≠scored cannot silently reappear.")


def _reduction_checks():
    d = _decl(c_i=2, max_len=1)
    for side, states, cap in (("lower", "abc", 2), ("upper", "xyz", 10)):
        edges = [[states[0], states[1]], [states[1], states[2]]]
        d["substrate"][side] = {"states": list(states), "edges": edges,
                                "burden": [[e, "1"] for e in edges], "K": list(states), "C": cap}
    d["substrate"]["nu"] = [["a", "x"], ["b", "y"], ["c", "z"]]
    short = admit_and_score(d)
    check(short.get("role_bound_certified") is False and short.get("reduction_horizon") == 2,
          "D-REDUCTION-HORIZON: one edge cannot certify absence of a two-edge IE witness")
    d["substrate"]["max_len"] = 2
    found = admit_and_score(d)
    check(found["ie_admitted"] and found["m_IE"] == 0,
          "D-REDUCTION-IE: the declared second edge reaches boundary IE")
    d["substrate"]["lower"]["C"] = 100
    complete = admit_and_score(d)
    check(complete.get("role_bound_certified") is True and complete.get("reduction_horizon") == 2,
          "D-REDUCTION-COMPLETE: horizon equal to the edge bound must certify genuine no-IE")
    # Arbitrarily many zero-loop repetitions add no positive edge to the bound.
    for side, state in (("lower", "b"), ("upper", "y")):
        d["substrate"][side]["edges"].append([state, state])
        d["substrate"][side]["burden"].append([[state, state], "0"])
    zero = admit_and_score(d)
    check(zero.get("role_bound_certified") is True and zero.get("reduction_horizon") == 2,
          "D-REDUCTION-ZERO: zero self-loops must not change the positive-path bound")
    for side, state in (("lower", "isolated"), ("upper", "image")):
        d["substrate"][side]["states"].append(state)
        d["substrate"][side]["K"].append(state)
    d["substrate"]["nu"].append(["isolated", "image"])
    check(admit_and_score(d).get("role_bound_certified") is True,
          "D-REDUCTION-ISOLATED: an isolated admissible state must not raise the required horizon")


def selftest():
    check(validate(_decl())[0] and admit_and_score(_decl())["ie_admitted"],
          "D-SHAPE-HONEST: well-formed sides must retain validation and IE admission")
    for side in ("lower", "upper"):
        for field, value in (("states", None), ("states", 7), ("states", False),
                             (None, None), (None, 7), (None, []), (None, "bad")):
            bad = _decl()
            if field is None:
                bad["substrate"][side] = value
            else:
                bad["substrate"][side][field] = value
            try:
                ok, reasons = validate(bad)
                result = admit_and_score(bad)
            except Exception as exc:
                raise AssertionError(f"D-SHAPE-REJECT: malformed {side}/{field} raised {type(exc).__name__}") from exc
            check(not ok and bool(reasons) and not result["ie_admitted"] and result["stage"] == "validation",
                  "D-SHAPE-REJECT: malformed side/state containers need named validation rejection")
    _reduction_checks()
    def _b(mut):
        d = _decl(); mut(d); return d
    def _set(d, path, v):
        cur = d
        for k in path[:-1]:
            cur = cur[k]
        cur[path[-1]] = v
    def _pop(d, path):
        cur = d
        for k in path[:-1]:
            cur = cur[k]
        cur.pop(path[-1])

    check(validate(_decl())[0], "a fully-formed declaration must pass validation")

    # VALIDATION TEETH — every malformed declaration must be rejected (named, never crashing):
    rejects = [
        ("non-object: None", None), ("non-object: list", []), ("non-object: str", "x"),
        ("unsealed", _decl(sealed=False)), ("post-hoc unfrozen", _decl(frozen=False)),
        ("empty channels", _decl(channels=())), ("missing ledger entry", _decl(drop="C_i")),
        ("missing event", _decl(event=False)),
        ("sealed='yes'", _b(lambda d: _set(d, ["sealed_before_event"], "yes"))),
        ("frozen='no'", _b(lambda d: _set(d, ["ledger", "C_i", "frozen_before_event"], "no"))),
        ("measured_by=123", _b(lambda d: _set(d, ["ledger", "C_i", "measured_by"], 123))),
        ("unit whitespace", _b(lambda d: _set(d, ["ledger", "C_i", "unit"], "   "))),
        ("channels string", _b(lambda d: _set(d, ["observation_channels"], "video"))),
        ("channels [' ']", _b(lambda d: _set(d, ["observation_channels"], [" "]))),
        ("ledger entry non-dict", _b(lambda d: _set(d, ["ledger", "nu"], "frozen!"))),
        ("ledger extra field", _b(lambda d: _set(d, ["ledger", "C_i", "revised_after_event"], "yes"))),
        ("ledger extra ENTRY", _b(lambda d: _set(d, ["ledger", "posthoc_shadow"],
                                                       {"measured_by": "x", "unit": "y", "frozen_before_event": True}))),
        ("ledger sampling_rate=999", _b(lambda d: _set(d, ["ledger", "C_i", "sampling_rate"], 999))),
        ("ledger sampling_rate=True", _b(lambda d: _set(d, ["ledger", "C_i", "sampling_rate"], True))),
        ("ledger failure_threshold=3.14", _b(lambda d: _set(d, ["ledger", "C_i", "failure_threshold"], 3.14))),
        ("ledger failure_threshold=[1,2]", _b(lambda d: _set(d, ["ledger", "C_i", "failure_threshold"], [1, 2]))),
        ("unknown top-level", _b(lambda d: _set(d, ["substrate_shadow"], {"lower": {"C": 999999}}))),
        ("unknown substrate key", _b(lambda d: _set(d, ["substrate", "junk"], 1))),
        ("unknown side key", _b(lambda d: _set(d, ["substrate", "lower", "junk"], 1))),
        ("lower.C=True", _b(lambda d: _set(d, ["substrate", "lower", "C"], True))),
        ("upper.C=20.0 float", _b(lambda d: _set(d, ["substrate", "upper", "C"], 20.0))),
        ("C negative", _b(lambda d: _set(d, ["substrate", "lower", "C"], "-1"))),
        ("C zero", _b(lambda d: _set(d, ["substrate", "lower", "C"], "0"))),
        ("burden value=True", _b(lambda d: _set(d, ["substrate", "lower", "burden"], [[["s0", "s1"], True]]))),
        ("burden negative", _b(lambda d: _set(d, ["substrate", "lower", "burden"], [[["s0", "s1"], "-9"]]))),
        ("burden for non-edge", _b(lambda d: _set(d, ["substrate", "lower", "burden"], [[["s1", "s0"], "5"]]))),
        ("duplicate burden edge", _b(lambda d: _set(d, ["substrate", "lower", "burden"], [[["s0", "s1"], "5"], [["s0", "s1"], "9"]]))),
        ("edge without burden", _b(lambda d: _set(d, ["substrate", "lower", "edges"], [["s0", "s1"], ["s1", "s0"]]))),
        ("burden 3-elem item", _b(lambda d: _set(d, ["substrate", "lower", "burden"], [[["s0", "s1"], "5", "x"]]))),
        ("nu list-endpoint", _b(lambda d: _set(d, ["substrate", "nu"], [[["s0"], "w0"], ["s1", "w1"]]))),
        ("nu duplicate lower", _b(lambda d: _set(d, ["substrate", "nu"], [["s0", "w0"], ["s0", "w1"], ["s1", "w1"]]))),
        ("nu non-total", _b(lambda d: _set(d, ["substrate", "nu"], [["s0", "w0"]]))),
        ("nu unknown lower", _b(lambda d: _set(d, ["substrate", "nu"], [["sX", "w0"], ["s1", "w1"]]))),
        ("nu unknown upper", _b(lambda d: _set(d, ["substrate", "nu"], [["s0", "wX"], ["s1", "w1"]]))),
        ("states non-string", _b(lambda d: _set(d, ["substrate", "lower", "states"], [{"name": "s0"}, "s1"]))),
        ("states duplicate", _b(lambda d: _set(d, ["substrate", "lower", "states"], ["s0", "s0"]))),
        ("edge endpoint not a state", _b(lambda d: _set(d, ["substrate", "lower", "edges"], [["s0", "sZ"]]))),
        ("K empty", _b(lambda d: _set(d, ["substrate", "lower", "K"], []))),
        ("K junk", _b(lambda d: _set(d, ["substrate", "upper", "K"], ["not-a-state", 123, None]))),
        ("max_len=0", _b(lambda d: _set(d, ["substrate", "max_len"], 0))),
        ("max_len=True", _b(lambda d: _set(d, ["substrate", "max_len"], True))),
        ("max_len absurd", _b(lambda d: _set(d, ["substrate", "max_len"], 10 ** 9))),
        ("substrate missing", _b(lambda d: _pop(d, ["substrate"]))),
        ("pair_id zero-width", _b(lambda d: _set(d, ["pair_id"], "\u200b"))),
        ("channel zero-width", _b(lambda d: _set(d, ["observation_channels"], ["\u200b"]))),
        # H3 — an EMBEDDED zero-width char (real content around it) must be rejected (identifier spoof):
        ("pair_id embedded zero-width", _b(lambda d: _set(d, ["pair_id"], "toy\u200bpair"))),
        ("channel embedded zero-width", _b(lambda d: _set(d, ["observation_channels"], ["vid\u200beo", "trajectory"]))),
        # H1/H2/H2b — ν as a monic, edge- and K-preserving AdmDyn-morphism (Def 2.2):
        ("nu non-injective (two lowers -> one upper)", _b(lambda d: (
            _set(d, ["substrate", "upper"], {"states": ["w0"], "edges": [["w0", "w0"]],
                                             "burden": [[["w0", "w0"], "1"]], "K": ["w0"], "C": 20}),
            _set(d, ["substrate", "nu"], [["s0", "w0"], ["s1", "w0"]])))),
        ("nu broken morphism (lower edge -> upper non-edge)", _b(lambda d: (
            _set(d, ["substrate", "lower"], {"states": ["s0", "s1", "s2"], "edges": [["s0", "s1"], ["s0", "s2"]],
                                             "burden": [[["s0", "s1"], "5"], [["s0", "s2"], "5"]],
                                             "K": ["s0", "s1", "s2"], "C": 3}),
            _set(d, ["substrate", "upper"], {"states": ["w0", "w1", "w3"], "edges": [["w0", "w1"]],
                                             "burden": [[["w0", "w1"], "1"]], "K": ["w0", "w1", "w3"], "C": 20}),
            _set(d, ["substrate", "nu"], [["s0", "w0"], ["s1", "w1"], ["s2", "w3"]])))),
        ("nu K-break (lower.K maps outside upper.K)", _b(lambda d: (
            _set(d, ["substrate", "upper"], {"states": ["w0", "w1", "w2"], "edges": [["w0", "w1"]],
                                             "burden": [[["w0", "w1"], "1"]], "K": ["w0", "w2"], "C": 20}),
            _set(d, ["substrate", "nu"], [["s0", "w0"], ["s1", "w1"]])))),
        # #6 — whitespace-spoofed identifiers (leading/trailing space) must be rejected (identifier hygiene,
        # the sibling of the zero-width class: 's0' and 's0 ' must not be two distinct valid identifiers):
        ("state trailing-whitespace spoof", _b(lambda d: _set(d, ["substrate", "lower", "states"], ["s0", "s1 "]))),
        ("pair_id leading whitespace", _b(lambda d: _set(d, ["pair_id"], " toy-pair"))),
        ("channel trailing whitespace", _b(lambda d: _set(d, ["observation_channels"], ["video ", "trajectory"]))),
    ]
    for label, bad in rejects:
        check(not validate(bad)[0], f"teeth: {label} must be rejected")

    # NEVER-CRASH TEETH — admit_and_score must return a dict (never raise) on EVERY malformed input:
    for label, bad in rejects:
        try:
            out = admit_and_score(bad)
        except Exception as e:
            raise AssertionError(f"admit_and_score crashed on '{label}': {type(e).__name__}")
        check(isinstance(out, dict) and out["ie_admitted"] is False, f"teeth: '{label}' must be a clean rejection")

    # ADMISSION TEETH — declared == scored: changing the DECLARED lower burden flips the verdict.
    rob = admit_and_score(_decl(lower_burden="5", c_i=3))
    check(rob["ie_admitted"] and rob["m_IE"] == 2 and "ROBUST" in rob["verdict"], "overshoot -> IE-robust m_IE=2")
    bnd = admit_and_score(_decl(lower_burden="3", c_i=3))
    check(bnd["ie_admitted"] and bnd["m_IE"] == 0 and "BOUNDARY" in bnd["verdict"], "saturating -> IE-boundary m_IE=0")
    rolebound = admit_and_score(_decl(lower_burden="5", c_i=100))   # _decl lower is ACYCLIC -> in reduction class
    check(rolebound["m_IE"] is None and not rolebound["ie_admitted"] and "ROLE-BOUND" in rolebound["verdict"]
          and rolebound.get("role_bound_certified") is True,
          "never-overshoots + in-reduction-class -> ROLE-BOUND CERTIFIED (Theorem R), no claim")
    # F3 TEETH — m_IE=None on an OUT-OF-class pair (positive cycle) must NOT be falsely certified ROLE-BOUND;
    # off-class, bounded enumeration is only a truncated witness, so the verdict is NO_IE_WITNESS_WITHIN_SEALED_HORIZON.
    oc = _decl(c_i=100)
    oc["substrate"]["lower"] = {"states": ["s0", "s1"], "edges": [["s0", "s1"], ["s1", "s0"]],
                                "burden": [[["s0", "s1"], "1"], [["s1", "s0"], "1"]], "K": ["s0", "s1"], "C": 100}
    oc["substrate"]["upper"] = {"states": ["w0", "w1"], "edges": [["w0", "w1"], ["w1", "w0"]],
                                "burden": [[["w0", "w1"], "1"], [["w1", "w0"], "1"]], "K": ["w0", "w1"], "C": 20}
    oc["substrate"]["nu"] = [["s0", "w0"], ["s1", "w1"]]; oc["substrate"]["max_len"] = 3
    oc_out = admit_and_score(oc)
    check(oc_out["m_IE"] is None and not oc_out["ie_admitted"] and oc_out.get("role_bound_certified") is False
          and "NO_IE_WITNESS_WITHIN_SEALED_HORIZON" in oc_out["verdict"],
          "F3: out-of-reduction-class (positive cycle), no IE witness -> NOT certified ROLE-BOUND, only NO_IE_WITNESS")
    check(rob["m_IE"] != bnd["m_IE"], "teeth: changing the DECLARED lower burden changes the score (declared == scored)")
    check(not admit_and_score(_decl(sealed=False))["ie_admitted"], "teeth: unsealed overrides a real IE pair")

    # DoS-guard teeth: the guard bounds the LOWER branching only (m_IE enumerates lower edge-paths; the
    # upper is touched via push + is_path, not enumerated). A linear-lower / branchy-upper declaration at a
    # large horizon must NOT be DoS-rejected — bounding on upper branching would falsely reject this safe pair.
    d_hi = _decl()
    d_hi["substrate"]["upper"] = {"states": ["w0", "w1", "w2", "w3"],
                                  "edges": [["w0", "w1"], ["w0", "w2"], ["w0", "w3"]],
                                  "burden": [[["w0", "w1"], "1"], [["w0", "w2"], "1"], [["w0", "w3"], "1"]],
                                  "K": ["w0", "w1", "w2", "w3"], "C": 20}
    d_hi["substrate"]["max_len"] = 200               # max(lower=1, upper=3) would trip ~3**200; lower-only B=1 does not
    _ok_hi, _why_hi = validate(d_hi)
    check(_ok_hi, f"teeth: linear-lower / branchy-upper (out-deg 3) must NOT be DoS-rejected (lower-only guard); got {_why_hi}")

    # DoS-GUARD TEETH (high-branching DoS case) — a high-branching substrate whose branching**max_len exceeds the
    # trajectory budget must be rejected at validation, BEFORE m_IE materialises ~B**max_len edge-paths.
    dos = _decl()
    dos["substrate"]["lower"] = {"states": ["a", "b", "c"], "edges": [[x, y] for x in "abc" for y in "abc"],
                                 "burden": [[[x, y], "1"] for x in "abc" for y in "abc"], "K": ["a", "b", "c"], "C": 3}
    # upper as a COMPLETE digraph on 3 states so ν (a->w0, b->w1, c->w2) is injective + edge-preserving +
    # K-preserving — isolating the DoS guard as the SOLE rejection reason (not a ν-morphism rejection).
    dos["substrate"]["upper"] = {"states": ["w0", "w1", "w2"],
                                 "edges": [[x, y] for x in ("w0", "w1", "w2") for y in ("w0", "w1", "w2")],
                                 "burden": [[[x, y], "1"] for x in ("w0", "w1", "w2") for y in ("w0", "w1", "w2")],
                                 "K": ["w0", "w1", "w2"], "C": 20}
    dos["substrate"]["nu"] = [["a", "w0"], ["b", "w1"], ["c", "w2"]]
    dos["substrate"]["max_len"] = 11                                  # 3**11 = 177147 > TRAJ_BUDGET
    ok_dos, reasons_dos = validate(dos)
    check(not ok_dos and any("DoS" in r or "enumerate" in r for r in reasons_dos),
          "teeth: high-branching substrate beyond the trajectory budget must be rejected (DoS guard, branching×length)")

    # DoS-GUARD TEETH (B=1 linear blow-up, F6) — a LINEAR lower chain (out-degree 1) with many states and a
    # large horizon enumerates ~N*(L+1) paths; the old branching**length guard MISSED this. A 600-state chain
    # at max_len=200 => ~120600 paths > TRAJ_BUDGET must now be refused. ν is a proper injective edge-preserving
    # K-preserving map onto an isomorphic upper chain, so the DoS bound is the SOLE rejection reason.
    _NB = 600
    _qs = [f"q{i}" for i in range(_NB)]
    _us = [f"u{i}" for i in range(_NB)]
    b1 = _decl()
    b1["substrate"]["lower"] = {"states": _qs, "edges": [[f"q{i}", f"q{i+1}"] for i in range(_NB - 1)],
                                "burden": [[[f"q{i}", f"q{i+1}"], "1"] for i in range(_NB - 1)], "K": _qs, "C": 3}
    b1["substrate"]["upper"] = {"states": _us, "edges": [[f"u{i}", f"u{i+1}"] for i in range(_NB - 1)],
                                "burden": [[[f"u{i}", f"u{i+1}"], "1"] for i in range(_NB - 1)], "K": _us, "C": 20}
    b1["substrate"]["nu"] = [[f"q{i}", f"u{i}"] for i in range(_NB)]
    b1["substrate"]["max_len"] = 200                                  # 600 * 201 = 120600 > TRAJ_BUDGET, B=1
    ok_b1, reasons_b1 = validate(b1)
    check(not ok_b1 and any("DoS" in r or "enumerate" in r for r in reasons_b1),
          "teeth: a B=1 lower chain with many states × large horizon must be DoS-rejected (linear path blow-up, F6)")

    # T2-6 INPUT-CAPS TEETH — a pathological declaration is a NAMED rejection (never a crash), refused BEFORE
    # the substrate is built: an over-MAX_STATES states list, and an over-MAX_STR_LEN declared string, both
    # return an "input-size cap" reason; a normal declaration is unaffected (sizes ≪ caps).
    _big = _decl()
    _big["substrate"]["lower"]["states"] = ["s%d" % i for i in range(MAX_STATES + 1)]
    _ok_big, _why_big = validate(_big)
    check(not _ok_big and any("input-size cap" in r for r in _why_big),
          "teeth: a states list beyond MAX_STATES must be a named rejection (input-size cap), not a crash")
    _bigstr = _decl(); _bigstr["pair_id"] = "x" * (MAX_STR_LEN + 1)
    _ok_str, _why_str = validate(_bigstr)
    check(not _ok_str and any("input-size cap" in r for r in _why_str),
          "teeth: an over-long declared string must be a named rejection (input-size cap)")
    check(validate(_decl())[0], "teeth: a normal declaration is unaffected by the input-size caps")
    _biglist = _decl()                                   # an over-long string HIDDEN inside an oversized list must STILL be caught
    _biglist["event"] = {"payload": ["ok"] * (MAX_EDGES + MAX_STATES + 9) + ["X" * (MAX_STR_LEN + 1)]}
    _ok_bl, _why_bl = validate(_biglist)
    check(not _ok_bl and any("input-size cap" in r for r in _why_bl),
          "teeth: an oversized list (hiding an over-long string) must be a named rejection (input-size cap)")

    # DECLARED==SCORED TEETH (upper.K IE-inert case) — upper.K is documented IE-inert; lower.K drives the verdict.
    base_m = admit_and_score(_decl())["m_IE"]
    # Probe upper.K inertness WITHOUT tripping the new K-preservation gate (every ν-image of a lower.K state
    # must stay in upper.K): add an upper state w2 OUTSIDE ν's image and carry it in upper.K.
    uk = _decl(); uk["substrate"]["upper"]["states"] = ["w0", "w1", "w2"]; uk["substrate"]["upper"]["K"] = ["w0", "w1", "w2"]
    check(admit_and_score(uk)["m_IE"] == base_m,
          "teeth: an out-of-ν-image upper.K state must NOT change the IE verdict (documented IE-inert: upper read via tau + is_path only)")
    lk = _decl(); lk["substrate"]["lower"]["K"] = ["s0"]
    check(not admit_and_score(lk)["ie_admitted"],
          "teeth: changing lower.K DOES drive the verdict (lower exhaustion within its kernel)")

    # FULL-ADMISSION TEETH — IE-stage alone is NOT a complete candidate packet; needs caller-supplied ACCEPTED audit
    # ARTIFACTS that are (a) artifact_status=="ACCEPTED" (the audit's pass on ITS policy, NOT a stability claim)
    # with a recorded audit_outcome, (b) bound to this declaration (pair_id + declaration_sha256, anti-replay),
    # (c) TYPED to their slot (audit_kind — one artifact cannot fill both slots), (d) carry provenance
    # (producer / 64-hex evidence_sha256 / artifact_version / result_summary).
    d0 = _decl()
    def _art(decl, kind, status="ACCEPTED", outcome=None):
        return {"artifact_status": status,
                "audit_outcome": outcome or ("SPLIT_DISCLOSED" if kind == "cross_observable_stress" else "PORTABLE"),
                "pair_id": decl["pair_id"], "declaration_sha256": declaration_sha256(decl),
                "audit_kind": kind, "producer": f"{kind}_harness", "evidence_sha256": "a" * 64,
                "artifact_version": "1.0", "result_summary": "audit completed (recorded)"}
    STRESS = _art(d0, "cross_observable_stress")        # audit_outcome defaults to SPLIT_DISCLOSED (honest §6 narrow-negative)
    BC = _art(d0, "bc_portability")
    check(_audit_pass(STRESS, d0, "cross_observable_stress") and _audit_pass(BC, d0, "bc_portability")
          and full_admission(d0, STRESS, BC)["candidate_packet_complete"],
          "D-AUDIT-HONEST: typed bound accepted outcomes must complete the packet")
    for kind, artifact in (("cross_observable_stress", STRESS), ("bc_portability", BC)):
        for value in ([], {}, None, 7, False):
            bad = {**artifact, "audit_outcome": value}
            try:
                passed = _audit_pass(bad, d0, kind)
                packet = (full_admission(d0, bad, BC) if kind == "cross_observable_stress"
                          else full_admission(d0, STRESS, bad))
            except Exception as exc:
                raise AssertionError(f"D-AUDIT-SHAPE: non-string {kind} outcome raised {type(exc).__name__}") from exc
            check(passed is False and packet["candidate_packet_complete"] is False,
                  "D-AUDIT-SHAPE: non-string audit outcomes must fail their slot without raising")
    fa_partial = full_admission(d0, observable_audit=STRESS, bc_audit=None)
    check(fa_partial["ie_admitted"] and fa_partial["candidate_packet_complete"] is False and "NOT a complete candidate packet" in fa_partial["verdict"],
          "teeth: IE-admitted but no BC audit artifact -> NOT a complete candidate packet")
    check(full_admission(d0, STRESS, BC)["candidate_packet_complete"] is True, "teeth: IE + typed bound ACCEPTED stress + BC artifacts -> complete candidate packet")
    # #2 SPLIT-POLICY TEETH — an ACCEPTED stress artifact whose audit_outcome is SPLIT_DISCLOSED STILL yields a
    # complete candidate packet (the gate records the audit's status; the disclosed split lives in audit_outcome, not relabelled
    # a pass). The validity (artifact_status) is separated from the descriptive outcome (audit_outcome).
    check(full_admission(d0, _art(d0, "cross_observable_stress", outcome="SPLIT_DISCLOSED"), BC)["candidate_packet_complete"] is True,
          "teeth: an ACCEPTED stress artifact with audit_outcome=SPLIT_DISCLOSED still yields a complete candidate packet (split recorded, not relabelled)")
    # BC-OUTCOME-GATE TEETH — the BC slot is pass/fail: a NOT_PORTABLE / DEFECTIVE BC artifact, even with
    # artifact_status=ACCEPTED, must NOT complete a candidate packet (deployment rule: portability iff BC-exact).
    check(full_admission(d0, STRESS, _art(d0, "bc_portability", outcome="NOT_PORTABLE"))["candidate_packet_complete"] is False,
          "teeth: an ACCEPTED bc_portability artifact with audit_outcome=NOT_PORTABLE must NOT complete a candidate packet (BC-outcome gate)")
    check(full_admission(d0, STRESS, _art(d0, "bc_portability", outcome="DEFECTIVE"))["candidate_packet_complete"] is False,
          "teeth: a DEFECTIVE BC outcome must NOT complete a candidate packet (BC-outcome gate)")
    # the cross-observable slot is an allowlist, NOT "any non-blank": an out-of-allowlist stress outcome is refused
    check(full_admission(d0, _art(d0, "cross_observable_stress", outcome="WHATEVER"), BC)["candidate_packet_complete"] is False,
          "teeth: an out-of-allowlist cross-observable outcome must NOT complete a candidate packet (outcome allowlist, not any-non-blank)")
    check(full_admission(_decl(c_i=100), STRESS, BC)["candidate_packet_complete"] is False, "teeth: no IE -> never a complete candidate packet")
    check(full_admission(d0, True, True)["candidate_packet_complete"] is False,
          "teeth: bare booleans (not shaped artifacts) must NOT yield a complete candidate packet")
    check(full_admission(d0, _art(d0, "cross_observable_stress", status="REJECTED"), BC)["candidate_packet_complete"] is False,
          "teeth: a REJECTED audit artifact (audit did not pass its own policy) must NOT yield a complete candidate packet")
    check(full_admission(d0, {k: v for k, v in STRESS.items() if k != "audit_outcome"}, BC)["candidate_packet_complete"] is False,
          "teeth: an artifact missing audit_outcome must NOT yield a complete candidate packet")
    # ANTI-REPLAY TEETH — an artifact not bound to THIS declaration must be rejected:
    check(full_admission(d0, {"artifact_status": "ACCEPTED"}, BC)["candidate_packet_complete"] is False,
          "teeth: an unbound / untyped / outcome-less artifact must NOT yield a complete candidate packet")
    check(full_admission(d0, {**STRESS, "pair_id": "other-pair"}, BC)["candidate_packet_complete"] is False,
          "teeth: an artifact bound to a different pair_id must NOT yield a complete candidate packet")
    check(full_admission(d0, {**STRESS, "declaration_sha256": "deadbeef"}, BC)["candidate_packet_complete"] is False,
          "teeth: an artifact with a wrong declaration_sha256 must NOT yield a complete candidate packet (anti-replay)")
    # SLOT-TYPING TEETH — one artifact cannot fill the wrong slot (audit_kind must match expected_kind):
    check(full_admission(d0, BC, BC)["candidate_packet_complete"] is False,
          "teeth: a bc_portability artifact in the cross-observable-stress slot must be REJECTED (slot typing)")
    check(full_admission(d0, STRESS, STRESS)["candidate_packet_complete"] is False,
          "teeth: a cross_observable_stress artifact in the BC slot must be REJECTED (slot typing)")
    # PROVENANCE TEETH — missing producer / non-64-hex evidence_sha256 must be REJECTED:
    check(full_admission(d0, {k: v for k, v in STRESS.items() if k != "producer"}, BC)["candidate_packet_complete"] is False,
          "teeth: an artifact missing 'producer' must be REJECTED")
    check(full_admission(d0, {**STRESS, "evidence_sha256": "tooshort"}, BC)["candidate_packet_complete"] is False,
          "teeth: an artifact with a non-64-char evidence_sha256 must be REJECTED")
    check(full_admission(d0, {**STRESS, "evidence_sha256": "z" * 64}, BC)["candidate_packet_complete"] is False,
          "teeth: an artifact with a non-hex evidence_sha256 must be REJECTED")

    # #5 FRACTION-HASH TEETH — a Fraction-valued declaration (accepted by _num) must hash + full-admit
    # WITHOUT crashing (declaration_sha256 canonicalises non-JSON numerics via default=str):
    dfr = _decl(); dfr["substrate"]["lower"]["C"] = Fr(3, 1)
    hfr = declaration_sha256(dfr)
    check(isinstance(hfr, str) and len(hfr) == 64, "teeth: declaration_sha256 handles a Fraction-valued decl (no JSON-serialize crash)")
    check(full_admission(dfr, _art(dfr, "cross_observable_stress"), _art(dfr, "bc_portability"))["candidate_packet_complete"] is True,
          "teeth: full_admission on a Fraction-valued declaration completes (no serialize crash)")

    # SELF-CLOSING META-INVARIANTS (declared≠scored forever layer)
    _meta_invariants()

    print("selftest: deployment gate has teeth — strict substrate well-formedness (types, membership, "
          "uniqueness on EVERY list field incl. edges/K, edge/burden consistency, total ν, no silent "
          "list→set/dict collapse, positive numerics, bounded horizon + branching×length DoS budget, no "
          "decoration fields), NEVER crashes (build wrapped), declared == scored, and the self-closing "
          "meta-invariants pin no-collapse + permutation + purity + scored/inert/anchor classification "
          "(a new field fails CLOSURE until classified). full_admission combines IE + caller stress + BC.")


if __name__ == "__main__":
    selftest()
    print()
    dup = _decl(); dup["substrate"]["nu"] = [["s0", "w0"], ["s0", "w1"], ["s1", "w1"]]
    for name, decl in [("overshoot (robust IE)", _decl(lower_burden="5", c_i=3)),
                       ("saturating (boundary IE)", _decl(lower_burden="3", c_i=3)),
                       ("never-overshoots (role-bound)", _decl(lower_burden="5", c_i=100)),
                       ("UNSEALED (rejected)", _decl(sealed=False)),
                       ("duplicate-nu (rejected)", dup)]:
        out = admit_and_score(decl)
        print(f"[{out['verdict']}]  {name}")
        if not out["ie_admitted"] and out.get("reasons"):
            print(f"      reasons: {out['reasons'][:2]}{' ...' if len(out['reasons']) > 2 else ''}")
    print()
    _d = _decl()
    def _art(kind):
        return {"artifact_status": "ACCEPTED",
                "audit_outcome": "SPLIT_DISCLOSED" if kind == "cross_observable_stress" else "PORTABLE",
                "pair_id": _d["pair_id"], "declaration_sha256": declaration_sha256(_d),
                "audit_kind": kind, "producer": f"{kind}_harness", "evidence_sha256": "a" * 64,
                "artifact_version": "1.0", "result_summary": "audit completed (recorded)"}
    fa = full_admission(_d, observable_audit=_art("cross_observable_stress"), bc_audit=_art("bc_portability"))
    print(f"[full_admission, typed bound ACCEPTED stress+BC artifacts]  {fa['verdict']}  candidate_packet_complete={fa['candidate_packet_complete']}")
    fa2 = full_admission(_d, observable_audit=_art("cross_observable_stress"), bc_audit=None)
    print(f"[full_admission, BC artifact absent           ]  {fa2['verdict']}  candidate_packet_complete={fa2['candidate_packet_complete']}")
    print("\ndeployment scorer: strict well-formedness gate, scored substrate built FROM the declaration "
          "(declared == scored), admit_and_score never crashes (IE-stage); full_admission combines IE + "
          "caller-supplied cross-observable stress + BC audit (stdlib only, survives -O).")
