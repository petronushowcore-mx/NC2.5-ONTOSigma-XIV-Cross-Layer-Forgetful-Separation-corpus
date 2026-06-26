# Deployment Protocol for Nested Substrates: Sealed Ledgers, IE Admission, and Cross-Layer Audit

**Author:** Maksim Barziankou (MxBv), The Urgrund Laboratory, Poznań
**Date:** June 2026
**License:** CC BY-NC-ND 4.0
**Bundle DOI:** 10.17605/OSF.IO/KAGMH (deployment-protocol node — a member file of the ONTOΣ XIV corpus deposit)
**Axiomatic core anchor:** NC2.5 v2.1, DOI 10.17605/OSF.IO/NHTC5

**Status.** This is a *procedure*, not a theorem and not a physical claim. It closes part of the gap
between what the formal companion marks as *Illustration / Model witness* and what can be called a
*deployment candidate*. It does **not** assert that any real system has been measured. The executable
backing is four finite-state / simulated harnesses (deterministic, standard library only); the
scenario battery is a Model-witness register, not measured data and not a graded benchmark.

The scored substrate is **built from the sealed declaration** — the declared dynamics (states, edges,
burdens, capacities, coupling ν, Independent-Exhaustion horizon `max_len`) are the ones scored, so no
field of the declaration can be a decoration decoupled from what gets computed. Unknown fields are
rejected at *every* level (top-level, ledger entry, substrate, side), so a declaration cannot carry a
sealed claim that never reaches scoring.

**What is machine-enforced vs only declared (read this first — §9 expands it):** the admission gate
enforces a strict substrate **well-formedness** check (types, no-decoration, plus the cross-field
structure — edge endpoints are declared states, declared burdens are for declared edges, the coupling ν
is a total, injective (monic), edge- and K-preserving AdmDyn-morphism on the lower states, capacities
are positive, burdens non-negative, the IE horizon is bounded), builds-and-scores the declared
substrate, and applies the Independent-Exhaustion
(IE) gate. The gate **never crashes**: a malformed input that slips past validation is a named
rejection, not an exception. It does **not** mechanically verify channel *completeness*, the *content*
of the event protocol, physical measurement, or full deployment-candidacy. `admit_and_score` is the
**IE-stage only**; a complete candidate packet additionally requires the cross-observable stress and the
Beck–Chevalley portability audit to pass — `full_admission` **combines** those caller-supplied results
(it does not itself run those harnesses).

---

## 1. Object selection — what is admitted as a candidate

A pair `(S, S_i, ν)` is a *nested-substrate candidate* only if all of the following can be declared
and sealed before any event:

- an upper substrate `S` with a burden functional `Φ_S` and a capacity `C_S`;
- a lower substrate `S_i` with a burden functional `Φ_i` and a capacity `C_i`;
- a coupling `ν` (the embedding / pushforward of lower trajectories into the upper);
- an admissibility predicate `Adm_i` (the allowed lower trajectories);
- a maintenance term `M_i` (the X+M overhead, where applicable).

A pair that cannot supply these is not rejected as wrong — it is simply *not a candidate* and carries
no deployment-level reading.

## 2. Sealed declaration

Filled and frozen **before** the event. Machine schema in `harness/deployment_schema.json`, runtime
enforcer `harness/deploy_score.py::validate` (strict-typed, never crashes on a malformed object). The
declaration has two parts:

- a **provenance ledger** — one entry per quantity (`Φ_S, C_S, Φ_i, C_i, Adm_i, ν, M_i`) recording how
  it was measured, its unit, and that it was frozen before the event (the sealing discipline);
- a **substrate** — the actual scored dynamics (lower and upper `states / edges / burden / K / C`, the
  coupling `ν`, and the sealed IE horizon `max_len`).

| Provenance entry | Records |
|---|---|
| `Φ_S, C_S, Φ_i, C_i` | measurement procedure + unit + frozen-before-event flag |
| `ν, Adm_i, M_i` | construction procedure + unit + frozen-before-event flag |

We do **not** claim the ledger is canonical. We require it to be **sealed, well-formed, and auditably
non-retrofitted**. Well-formed means: a truthy non-boolean (`frozen_before_event = "no"`) is rejected,
not coerced; capacities/burdens must be `int` or rational-strings (a `bool` or `float` capacity is
rejected, since `True == 1` and `3.0 == Fraction(3)`), capacities must be **positive** and burdens
**non-negative**; strings that are empty, whitespace-only, or contain a control / zero-width (format)
character anywhere are rejected (so an embedded zero-width cannot disguise one identifier as another);
unknown fields are rejected at every level (top-level, ledger entry, substrate, side) and unknown ledger
*entries* are rejected too.
The substrate is additionally **structurally** checked: edge endpoints must be declared states, each
declared burden must be for a declared edge, and **no declared list silently collapses** — the
map-valued fields (coupling ν and the burdens) reject duplicate keys (silent last-wins dict-collapse)
and the set-valued fields (states, edges, K) reject duplicate elements (silent `set()`-collapse). The
coupling ν must be a **total, injective (monic), edge- and K-preserving AdmDyn-morphism** (Def 2.2):
total on the lower states with unique keys (no duplicate lower-key collapsed) AND injective (distinct
lower states map to distinct upper states — a non-injective ν collapses identity), with every declared
lower edge mapping to a declared upper edge (edge-preservation) and every lower-`K` state mapping into
upper-`K` (admissibility-preservation). Edge-level preservation suffices — the pushforward is state-wise
and closed under concatenation, so it is horizon-independent. The IE horizon `max_len` is bounded **both
in length and in branching × length** — an over-branching
substrate whose edge-path count would blow past the enumeration budget is refused *before* it is scored
(a DoS guard: the scorer materialises every edge-path up to `max_len`). Because the substrate is the
single source of the scored numbers, **the declared numbers are the scored numbers** — there is no
separate "sealed vs scored" gap to audit. One documented asymmetry (pinned by a teeth test, not silent):
the IE-stage reads the **upper** substrate only through its survival margin and trajectory-membership, so
the upper's viability kernel `upper.K` is part of the built upper substrate but does **not** move the IE
verdict — it is reserved for the viability layer, not the IE-stage; the **lower** `K` does drive the
verdict.

The observation-channel set is a **declaration check** (a non-empty list of named channels), **not a
semantic completeness audit**: true channel-completeness — that no undeclared side-channel carries the
variation — is a deployment-side discipline and is not decidable from the declaration alone. The
protocol records the rule (a dependence found through an undeclared channel invalidates the run) but
cannot mechanically enforce it here.

## 3. Admission gate

`harness/deploy_score.py::admit_and_score` runs:

1. **validate** the declaration (strict-typed, as above) — failure ⇒ **rejected (under-declared)**;
2. **build** the upper/lower `Sub` objects, the coupling, and the (sealed) `max_len` *from the
   declaration's substrate* — so the scored dynamics are exactly the declared dynamics;
3. **IE gate** via the verified `m_IE` (the gate emits `ie_admitted`, not a loaded "claim"):
   - no IE witness within the sealed horizon ⇒ **role-bound / out-of-scope — CERTIFIED** *only* when the
     pair lies in the **finite-reduction class** (lower positive edges acyclic, every zero-burden edge a
     self-loop, and ν maps those zero-loops to declared zero-burden upper self-loops — Theorem R, so
     bounded enumeration certifies global no-IE). Otherwise the verdict is **`NO_IE_WITNESS_WITHIN_SEALED_HORIZON`**
     (`role_bound_certified=False`): absence within the horizon is a *truncated* witness, NOT a role-bound
     certificate (a longer horizon could change it). No XIV claim either way;
   - IE holds ⇒ **`ie_admitted`**, margin *robust* (`m_IE > 0`) or *boundary-fragile* (`m_IE = 0`).

`max_len` (the IE search horizon) is part of the sealed substrate, not a free scoring knob; changing
it would require a new declaration. Sealing dominates: a genuine overshoot declared unsealed (or with
a missing event protocol, or a type-confused field) is still rejected.

**This is the IE-stage only.** `harness/deploy_score.py::full_admission(decl, observable_audit,
bc_audit)` returns a *complete candidate packet* **iff** the pair is IE-admitted **and** the caller
supplies, for each slot, an ACCEPTED audit *artifact* that is (a) `artifact_status == "ACCEPTED"` (the audit's
own pass on ITS policy — **not** a stability claim) carrying a **slot-admissible** `audit_outcome` (the BC
slot requires `PORTABLE` / `BC_EXACT`; the cross-observable-stress slot admits the disclosed `SPLIT_DISCLOSED`
narrow-negative — an out-of-allowlist outcome fails), (b) **bound to this declaration**
(matching `pair_id` and `declaration_sha256`), (c) **typed to its slot** via `audit_kind`
(`cross_observable_stress` for §6, `bc_portability` for §7 — so a single artifact **cannot** satisfy both
slots), and (d) carries **provenance** (`producer`, a 64-hex `evidence_sha256`, `artifact_version`,
`result_summary`). It is a **combinator**: the caller must have run those two harnesses on the pair's
deployment squares and pass their result artifacts — `full_admission` does **not** run them or re-verify
their evidence *content*, and a bare `True`, an unbound, an untyped, or a wrong-slot artifact is **rejected**
(binding blocks cross-declaration replay; kind-typing blocks slot confusion). **Split-policy:** the
cross-observable stress is a documented **narrow negative result** that legitimately *splits* across
observables (it is not observable-free); the audit records this as `audit_outcome == "SPLIT_DISCLOSED"` while
still setting `artifact_status == "ACCEPTED"` per its own policy — the descriptive split is **not** relabelled
a stability pass; the gate trusts the audit's status, it does **not** re-adjudicate stability. **The BC slot, by contrast, is outcome-gated:** only a `PORTABLE` / `BC_EXACT` BC outcome completes a packet — a `NOT_PORTABLE` / `DEFECTIVE` BC result is **refused** (the deployment rule: portability holds iff the square is BC-exact). The disclosed trust in the caller's verdict
remains, narrowed to a typed, declaration-bound ACCEPTED artifact. IE-admission alone is explicitly **not** a complete candidate packet, and a complete candidate packet is **never** a physical-witness verdict.

## 4. Event protocol

The declaration must carry a non-empty `event` object — its **presence is machine-enforced** (a run
with no event protocol is rejected). Its *content* (which upper action is applied, how it is held
fixed across matched conditions, what counts as the same event) is deployment-semantic and is not
mechanically checked. For an epistemic-independence (XIV.2) run, the upper action is pre-registered and
held fixed while only the lower source-localisation capacity is varied across matched conditions, and
the imposed cross-layer effect is reconstructed independently of the lower's adaptive response.

## 5. Scoring and falsification

For an IE-admitted pair the gate reports the IE margin `m_IE` and its band. It does **not** recompute a
separate "XIV.1 load-asymmetry" score — that quantity lives in the formal companion §9 / Theorem 7 (and the core-harness statics/family checks); FD-1 only refines the IE-margin, not load-asymmetry — and is not
re-derived here. The gate also lists the falsifiers that *would* retract a claim; these are **declared
policy strings, not auto-checked** by the gate:

- a sealed perturbation of sup-norm *below* `m_IE` flips the IE verdict — this would refute the FD-1 stability margin (Theorem 2.3); a perturbation *above* `m_IE` lies outside the guarantee and need not flip;
- a pre-registered adequate survey finds no asymmetric load event on the pair;
- the imposed cross-layer effect varies under a matched-pair source-localisation change (retracts
  XIV.2).

A run that triggers a falsifier is recorded as a negative result, not re-declared around.

## 6. Cross-observable ledger stress

FD-5 (robustness companion §3) establishes invariance of the verdict under a strictly-increasing
reparameterisation of *one* ledger. This protocol checks the strictly stronger, distinct question:
across a *family of genuinely different physical observables* used as the lower burden (length,
divergence, coherence-loss, connectivity-loss, entropy), does the verdict hold? Harness:
`harness/ledger_family_harness.py`.

These are general trajectory **functionals** used as *stress observables*, **not** admissible Φ-burdens:
some (e.g. entropy of the visit distribution) are **not monotone under trajectory extension** — repetition
can lower them — so they do not satisfy the Φ-axiom (monotone irreversible burden). They probe
observable-choice robustness one level above the edge-additive substrate burden; they are not candidate
substrate burdens.

The honest outcome is a **narrow negative result**: under a fixed reference and per-observable `>=`
thresholding, the lower-threshold IE proxy **splits** across observables — enough to show it is **not
observable-free**. The split is **reference-and-threshold-engineered** (capacities pinned at the
entropy-maximising reference, `>=` thresholds), not a free-standing structural fact; entropy is **not**
singled out (its flip is a property of that reference), and *which* observables disagree is
witness-dependent (two witnesses give different disagreeing sets). What is genuinely established beyond
FD-5 is **one** rank-incomparability: length and entropy **rank-reverse** (an explicit reversal), so no
**strictly-increasing reparameterisation** (the FD-5 kind) relates them — this is rank-incomparability,
**not** statistical or categorical independence (and not the stronger "no monotone map", since a rank
reversal rules out an increasing map, not a decreasing one). The other observables are not shown pairwise-incomparable (length, coherence,
connectivity co-move on these witnesses; divergence passes one witness only by a `>=` tie). A
degenerate reparameterisation family is shown vacuous (the FD-5 case).

## 7. Beck–Chevalley portability audit

Before a result is carried from one model to another (fine → coarse-grained, toy → simulation,
simulation → physical), the model-change square is audited for Beck–Chevalley exactness. Portability
holds **only** when the square is BC-exact (a weak pullback); a defective square creates false-positive
(D+) or false-negative (D−) transport artefacts.

**Worked example (executable — `harness/bc_portability_audit.py`),** the audit on the bundle's
coarse-graining squares, reusing the verified Beck–Chevalley witness (the bundle-core `beck_chevalley_check.py`), with a Prop 12.1d cross-check
(the defect route and the comparison-map-surjectivity route — two different routines in the same
module, distinct code paths — agree):

| Model-change (fine → coarse) | Weak pullback? | Defect (D+/D−) | Portability |
|---|---|---|---|
| identity (no coarse-graining) | yes | none | PORTABLE |
| merge two lower states (coarse-graining) | yes | none | PORTABLE |
| non-injective collapse (weak pullback, not strict) | yes | none | PORTABLE |
| orphan-target merge (lossy coarse-graining) | no | 2+ / 2− orphaned | NOT PORTABLE (transport artefact) |

A weak (non-strict) pullback is still portable — strictness is not required; only the lossy merge,
whose pullback has orphaned elements, fails. Portability is **defined** here as BC-exactness, so
"portability ⟺ BC-exactness" is a naming convention, not a discovery; what the harness actually
**verifies** on these worked squares is the Prop 12.1d equivalence — BC-exactness equals
comparison-map surjectivity. It does not *prove* that equivalence as a general deployment fact.

**Deployment-specific squares (per-deployment, future work).** The real model-changes a deployment must
audit are not the toy squares above; fill before porting:

| Source model | Target model | Map | Weak pullback? | D+ | D− | Portability |
|---|---|---|---|---|---|---|
| finite toy | simulated pilot | declared | to be checked | — | — | pending |
| simulated pilot | physical setup | declared | to be checked | — | — | not portable yet |
| physical protocol A | replicated B | declared | to be checked | — | — | to be checked |

Rule: no BC audit, no portability claim.

## 8. Minimal dataset format

A run publishes a sealed declaration (JSON, schema in `harness/deployment_schema.json`) and a scored
results table. The fixed scenario battery `harness/sim_benchmark.py` (four hardcoded declarations with
*expected-by-construction* classes — a discrimination regression, **not a graded benchmark**, and the
labels are the fixtures' construction, not proven here) emits the reference CSV shape:

```
scenario,verdict,m_IE,ie_admitted
expected-nested by construction (robust),IE-ADMITTED — ROBUST,2,True
expected-nested by construction (boundary),IE-ADMITTED — BOUNDARY-FRAGILE,0,True
over-capacious lower / never-exhausts (ctrl),ROLE-BOUND / out-of-scope — CERTIFIED (no IE in the finite-reduction class, Theorem R),None,False
procedure violation: unsealed (ctrl),REJECTED (under-declared),None,False
```

Each scenario's substrate is built from its own declaration (declared == scored), so its verdict
follows its declared dynamics. Negative controls — an over-capacious lower (capacity raised so it never
exhausts; the same coupling) and an unsealed procedure-violation — are correctly withheld a claim; the
battery guards the gate's discrimination branches rather than rubber-stamping.

## 9. What the gate enforces vs only declares

| Concern | Status in this node |
|---|---|
| Sealing (frozen-before-event, strict types) | **enforced** (validate) |
| Substrate structure (edges ⊆ states; burden-edge ⊆ edges; ν total; **no list silently collapses** — ν/burden reject dup keys, states/edges/K reject dup elements) | **enforced** (validate); pinned by meta-invariants where **every allow-set (top-level / substrate / side / ledger) is self-closing** — no-collapse derived over every list field + permutation + purity + scored/inert/anchor classification; a new field at any level fails a CLOSURE check until classified, so declared≠scored cannot silently reappear |
| Declared dynamics == scored dynamics | **enforced** (substrate built from declaration); one documented asymmetry — `upper.K` is IE-inert (upper read via survival margin + trajectory-membership only), `lower.K` drives the verdict |
| Independent-Exhaustion verdict + margin | **enforced** (verified `m_IE`) |
| Sealed IE horizon `max_len` | **enforced** (part of substrate; bounded in length **and** branching × length — DoS / enumeration budget) |
| Event-protocol *presence* | **enforced**; *content* declared, not checked |
| Channel set non-empty | **enforced**; channel *completeness* declared, not decidable here |
| Cross-observable stress, BC portability | run separately; **combined** by `full_admission` from caller-supplied results (not run by it) |
| XIV.1 load-asymmetry score | **not recomputed** (lives in the formal companion §9 / Theorem 7; FD-1 is the IE-margin) |
| Falsifiers | **declared policy**, not auto-checked |
| Physical measurement / completeness | **deployment-side**, outside this node |

The single gate enforces the IE-stage; the full deployment-candidate verdict requires `full_admission`
(IE + cross-observable stress + BC audit). The node does not pretend to enforce the whole protocol in
one call.

**At a glance — what is verified by machine, what is caller-supplied (trusted), what is future work.**
The dividing line is deliberate: the gate verifies *declaration bookkeeping*, not *experimental adequacy*.

| Verified by machine (this node) | Caller-supplied / trusted (declared, not run here) | Future work / not established |
|---|---|---|
| Sealing + strict well-formedness of the substrate (types, membership, uniqueness, total + injective + edge- & K-preserving morphism ν, bounded horizon, no decoration) | The cross-observable-stress and BC-audit ACCEPTED-*artifact* results fed to `full_admission` (it checks each artifact's `artifact_status == "ACCEPTED"` + a slot-admissible `audit_outcome` (the BC slot requires PORTABLE/BC_EXACT — a NOT_PORTABLE result is refused; the stress slot admits the disclosed SPLIT_DISCLOSED narrow-negative) + binding via `pair_id` + `declaration_sha256` + **slot-typing** via `audit_kind` (one artifact cannot fill both slots) + **provenance shape** (`producer` / 64-hex `evidence_sha256` / `artifact_version` / `result_summary`), and records their conjunction; it does **not** run them or re-verify their evidence *content* — **not a verifier**) | Real `toy → simulation → physical → replicated` BC squares (only the worked toy squares are filled; §7) |
| IE verdict + margin `m_IE` (via the verified `m_IE`), on the substrate built FROM the declaration (declared == scored) | Channel **completeness** (no undeclared side-channel) and the event-protocol **content** (only their *presence* is enforced) | A physical *deployment witness* — real sealed measurements run through this gate + independent effect reconstruction |
| Discrimination across the fixed scenario battery (`sim_benchmark.py`) — branch-regression, **not a graded/empirical benchmark** | Falsifier policy strings (declared, not auto-checked) | Observable-choice robustness — ledger-invariance is scale-invariance *within a declared observable*, **not** invariance under choosing a different observable (`ledger_family_harness.py` shows the lower-threshold IE proxy is not observable-free) |

*Residual trust boundary:* the gate now refuses a NOT_PORTABLE / out-of-allowlist audit outcome (the BC slot must be PORTABLE), but it still cannot catch a correctly-bound, correctly-typed, `ACCEPTED`, PORTABLE-claiming artifact whose evidence *content* is fabricated — that WOULD pass `full_admission`; content adequacy is the caller's responsibility, not machine-checked. The gate certifies declaration bookkeeping + outcome-label admissibility, never experimental truth.

---

## What this does and does not establish

This fixes the procedure by which a concrete pair is admitted as a *deployment candidate* and the
procedure by which its cross-layer reading could be falsified. It does not supply measured physical
data, and it does not by itself upgrade any XIV claim to a derived theorem. Promotion of a candidate to
a *deployment witness* requires real sealed physical measurements run through exactly this gate, an
independent reconstruction of the imposed cross-layer effect, and passing cross-observable stress and
Beck–Chevalley audit. Until then a concrete pair sits at the candidate level, and the formal corpus
asserts nothing stronger.
