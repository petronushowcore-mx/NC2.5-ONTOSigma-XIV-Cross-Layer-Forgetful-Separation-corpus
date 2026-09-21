# Finite-state verification harness — formal companion

Reference implementation of the finite-state machinery from
*Cross-Layer Forgetful Separation: A Categorical Foundation* (companion to ONTOΣ XIV).

**Bundle DOI:** 10.17605/OSF.IO/KAGMH (single OSF deposit covering intro + essay + formal companion + Operator-Mobility schema paper + robustness companion + deployment-protocol node + this verification harness as one citable unit).
**Author:** Maksim Barziankou (MxBv), The Urgrund Laboratory.
**License:** CC BY-NC-ND 4.0.

## Files

- `finite_state_harness.py` — core library and inline 9/9 runner. Runs nine
  core checks on finite instances by enumeration on the §7.1 walker-swarm toy and on
  materialised members (n ≤ 1000) of the §7.7 parametric family and its §7.7.7
  M-enabled variant, plus an arithmetic family certificate for the large-n members
  (the ∀ε universality itself resting on the companion's analytic proof). Standard
  library only. Deterministic. Runtime < 1 s.
- `walker_swarm_demo.py` — illustrative walk-through: §7.1 declarations, IE
  witness, XIV.1 statics, X+M law in three sealing modes, κ and Discriminator
  7.12a meet/join reading. Imports from `finite_state_harness.py`.
- `walker_swarm_continuous_pilot.py` — numerical realisation of the §11.3
  continuous-domain pilot (walker + swarm with biomechanically-styled
  declarations: kinetic + posture cost on the walker, decoherence-rate cost on
  the swarm with vortex-onset step function). Scans hand-speeds and durations
  under the Definition 3.1 first-crossing discipline (Φ never capped at C; the
  saturating witness is taken at Δt = C_s/D_max exactly, a past-first-crossing
  event is displayed raw and marked out of scope), reports normalised
  cross-layer cost pair (Φ_w/C_w, Φ_s/C_s), separated-mode X+M law on a
  sub-saturating event with a declared one-unit M-kernel M = 1 > 0
  (the §9.2 default |γ_i|−1 is defined for finite-state pairs), IE budget checks, and
  an illustrative §6.7.1 checklist. Nesting and admissibility are supplied by the
  analytical model of companion §11.3; the code does not validate those data. Scope (per §6.7.6): *Model witness*
  layer — mathematical-class instance, **not** a Deployment witness; declarations
  are pre-registered constants in code, not sealed against any physical
  measurement.
- `negative_tests.py` — FAIL-harness: 7 negative controls verifying the criteria
  REJECT malformed cases (non-injective ν, non-K-preserving pushforward,
  M-overhead-bound violation, a non-exhausting fake IE, a post-hoc capacity-revision destroying a sealed IE witness, an identity failing the localisation square (NC6, §4.3 / Theorem 3),
  and a ν mapping a lower edge to a non-edge of the upper skeleton — in-K but not an
  edge-path, NC7). Imports `check` from `finite_state_harness.py`; survives `python -O`.
- `beck_chevalley_check.py` — finite-set Beck–Chevalley image/preimage witness for
  companion Proposition 12.1a/12.1d. Every operation and comparison uses the same
  four supplied trajectory sets; the two lax inclusions hold by commutation and
  exactness is equivalent to an onto comparison. The library separates monic
  discrete NestedSub instances (including exact and defective controls) from
  nonmonic general-function controls. The random sweep checks general commuting
  set squares, not arbitrary NestedSub objects. Weak-but-not-strict pullbacks are
  possible in the general controls; monicity makes the comparison injective in
  the nested case. See [ERRATA.md](../ERRATA.md) for the universe correction and
  object completion. Imports `check`; survives `python -O`.
- `check_bundle_consistency.py` — mechanical doc/code drift gate: C1 signature
  doc↔code (via `inspect.signature`), C2 assert-discipline sweep, C3 killed-phrase
  banlist, C4 API-surface-in-sync, C5 advertised-entrypoint import, C6 doc-count + inventory + signature, C7 no-vacuum check(), C8 no-hidden-char, C10 required-document inventory; runs in the battery and as a pre-publish gate (exit 1 on drift).
- `teeth_audit.py` — bounded mutation gate: seven declared-value changes must
  make their registered first failure occur (exception type, source file, function, line and message); unrelated crashes fail the audit. Clean baselines run before mutation. Classifier checks and counter-mutants are reported separately. Four NC6 mutations remove localisation
  disagreement or corrupt square compatibility; the expected named failure must
  occur first. Compatible identity/nonidentity controls test over-rejection. All
  mutations are in memory; the bundle files are never modified. Imports `check` from
  `finite_state_harness.py`; survives `python -O`.
- `gen_api_doc.py` — single-source generator: the `## API surface` section below is
  emitted from live `inspect.signature` values and curated `DESC` descriptions (`--write`);
  `--check` (and C4 of the consistency gate) verifies that the section matches those
  inputs, without verifying the meaning of the descriptions.

## Usage

```bash
# run all nine core checks (inline __main__ runner)
python finite_state_harness.py

# negative controls — verify the criteria REJECT malformed cases (7/7)
python negative_tests.py

# Beck–Chevalley defect witness for the cross-layer triple (lax inclusions + Δ⁺/Δ⁻ defects)
python beck_chevalley_check.py

# mechanical doc/code drift gate (C1 sig / C2 assert / C3 killed-phrase / C4 API-sync / C5 entrypoint-import / C6 doc-count+inventory / C7 no-vacuum check() / C8 no-hidden-char / C10 required-doc inventory; 0 = clean)
python check_bundle_consistency.py

# mutation gate — 7 core-value cases + 4 NC6 first-failure cases
python teeth_audit.py

# regenerate the API surface from inspect.signature + curated DESC (--check verifies sync)
python gen_api_doc.py --write

# illustrative walk-through (declarations + worked computations)
python walker_swarm_demo.py

# §11.3 continuous-domain pilot (numerical XIV.1 asymmetric-load scan + §6.7 audit)
python walker_swarm_continuous_pilot.py
```

Expected output (`finite_state_harness.py`):

```
[PASS] P1 Def 2.1/2.2 typing: ...
[PASS] P2 Prop 7.2 IE: ...
[PASS] P3 Prop 7.3 statics: ...
[PASS] P4 Prop 7.5 family: ...
[PASS] P5 Thm 5(ii) X-mode: ...
[PASS] P6 Thm 6 + Toy-M: ...
[PASS] P7 powerset adjunction instance: ...
[PASS] P8 Alg 11.7 viability: ...
[PASS] P9 Prop 7.5b M-enabled: ...

9/9 core checks passed (finite instances + arithmetic certificates) (< 1 s, stdlib only).
```

These files live at `harness/` in the repository, matching the companion's
`harness/...` path references (§9.4, §11.2, §11.3).

## Core checks and their scope

- **P1** — Definitions 2.1 / 2.2 typing on the §7.1 declarations (Φ-monotone-under-extension; pre-safety **window-restriction enumerated on both substrates** — the swarm Adm is §7.1's trivially-true stay-in-K selector, K = X_s; ν injective and admissibility-preserving)
- **P2** — Proposition 7.2 (Independent-Exhaustion criterion on the toy)
- **P3** — Proposition 7.3 (XIV.1 statics witness: (1/20, 1), ε = 1/10, gap factor 20)
- **P4** — Proposition 7.5 (parametric family, ∀ε on an ε-grid down to 10⁻⁶, n_ε = ⌈1/ε⌉+1; **designated event (s₀, s_n)** per §7.7.1 — members with n ≤ 1000 fully materialised, states + edges, edge-membership checked; larger n via an explicit arithmetic family certificate — no pseudo-object is constructed, object-level typing is not claimed there, and the ∀ε universality itself rests on the companion's analytic proof)
- **P5** — Theorem 5(ii) (X-aggregated L_{X+M} ≡ un-normalised pairing $\widetilde{\Phi}^\times$ on all enumerated Ev objects with at most two transitions per leg, **full Definition 7.6 prefix-coupling**; the *normalised* Φ× **differs** from the un-normalised pairing on the toy (C≠1) and **coincides** on the capacity-1 family, with the designated-event normalised pair = (1/20, 1) per Prop 7.3 — a falsifiable distinction, not a self-confirming identity; toy + family n=10. Companion §0-bis registers Theorem 5(ii) as arithmetic verification)
- **P6** — Theorem 6 + Toy-M (admissible-overhead bound; C_s=3 default-M flagged inadmissible; C_s=5 Toy-M variant: L=(1,4) un-normalised, a₂/C_s = 4/5 normalised lower coordinate — π₁,π₂ reserved for normalised Φ× per Definition 7.6')
- **P7** — Generic powerset adjunction instance (both adjunctions, exhaustive on the full **powerset** lattices over the **bounded length-≤2** trajectory sets — the 15 walker × 3 swarm trajectories the harness enumerates (the full bounded length-≤2 edge-path sets used for the powerset Galois connection — not only the stay-in-K admissible subset; the walker set includes w3-paths that are not admissible), not the full (infinite, since the skeleton has zero-burden self-loops) edge-path universe — 2¹⁵ × 2³ = 262 144 pairs, zero failures — powerset instantiation; Theorem 11's fiber-lattice form is its analytic statement proved in general at companion §12, the adjoints landing in the complete sublattice A(D) per [admissibility])
- **P8** — Algorithm 11.7 (exact viability over-approximation on the toy; severed (w2, w0) yields Viab ∩ K = ∅ — Lemma 11.6 emptiness certificate)
- **P9** — Proposition 7.5b (M-enabled variant of the §7.7 family: $C^{n,M}_{\mathrm{s}} = 2$; on an ε-grid {1/2, 1/10, 1/100, 1/999}, $M^{\mathrm{default}} = 1 > 0$ on every member, Theorem 6 bound binds at equality, $\mathcal{L}_{X+M}(e_n) = (1/n, 2)$ with normalised lower coordinate = 1)

## API surface

<!-- generated from inspect.signature and curated DESC by `python gen_api_doc.py --write` — do not edit by hand -->

- `Sub(states, edges, phi_edge, K, C, adm_kind='stay_in_K', adm_set=None)` — substrate object (Definition 2.1): finite labelled transition system
- `push(nu_X, traj)` — pushforward of a trajectory along the nesting map ν
- `is_path(sub, traj)` — edge-path well-formedness predicate (Definition 2.1): True iff the trajectory is nonempty, all its states belong to `sub.X`, and every consecutive state pair is a declared edge of `sub`; Adm guards on it first, so a non-edge-path whose states all lie in K is rejected rather than accepted on state-membership alone (cf. negative_tests NC7)
- `Phi_cross_X_plus_M(up, dn, nu, e, alpha_S=0, alpha_i=0, M_S=Fraction(0, 1), M_i=None)` — raw per-event evaluation of the X+M structural law L_{X+M} (Definition 9.1) on a single ν-coupled event — the caller supplies a valid Ev event (not itself Ev-validating); `nu` mirrors the Def 9.1 kernel signature M(ν,e) and is unused by the default kernel M_i = |γ_i|−1 (§9.2); returns the **un-normalised** coordinates (a1, a2) — the symbols π₁, π₂ of Definition 7.6' denote the *normalised* Φ× coordinates and are not re-used here (Theorem 7); normalise by (C_S, C_{S_i}) to recover π
- `Ev(up, dn, nu, max_len=2)` — cross-layer event object (Definition 7.6, full prefix-coupling): admissible pairs (σ_S, σ_i) with ν_*σ_i a prefix of σ_S
- `family(n)` — §7.7 parametric pair, fully materialised (states + edges); intended for n ≤ 1000 — there is no lazy-stub branch and no `materialise` parameter; the ∀ε universality at larger n is P4's arithmetic family certificate plus the companion's analytic proof
- `viab_hat(sub, edges=None)` — backward-reachability greatest-fixed-point on a finite graph (Algorithm 11.7)
- `check(cond, msg='check failed')` — unconditional verification (raises on failure); survives `python -O`, unlike `assert`

## Scope

The harness implements only the finite-state machinery. Non-trivial continuations on continuous state spaces are out of scope (companion §5 honest scope). The Φ× declared-scoring-law candidate `Phi_cross_X_plus_M` (the X+M structural form of companion §9, Definition 9.1) is the reference implementation; functional coupling π1↔π2 from common structure is closed in-class by companion §10.7 (Proposition 10.6) and is not part of this finite-state harness.

The harness also does not exercise the *Physical Closure Protocol* of companion §6.7. That protocol scores deployment-realised physical pairs — concrete physical instances supplying sealed measurement declarations on Φ, C, Y and satisfying the five preconditions of Definition 6.7.1: IE certification, sealed quantitative declarations, X / M^cost-sensitivity (X+M separation or bounded aggregation), channel-completeness audit, and fixed-action protocol. The finite-state machinery validated here corresponds to the *Model witness* layer of the §6.7.6 deployment status taxonomy, not to the *Deployment witness* layer; the harness is the §7 / §7.7 mathematical-class instance, not a deployment-instantiation claim.

## Discipline (companion §2.6)

The examples use the following declared assumptions and executable checks:

- Independent-Exhaustion as defined by first-crossing (Definition 3.1)
- Swarm admissibility on the toy and the family is the trivially-true stay-in-K selector of §7.1 / §7.7.1 (K = X_s); window-restriction (Definition 2.1 pre-safety) is enumerated on both substrates in P1
- Burden is never capped at capacity. The examples use fixed-in-source non-negative burden declarations (Definition 2.1; declaration discipline in Definition 2.6 / Remark 2.7); pilot events past first crossing are displayed raw and marked out of Definition 3.1 scope
- Forward-only scope (companion §3.4): IE is checked in the lower-exhausted-while-upper-positive direction only
- Theorem 6 admissible-overhead bound: M_{S_i}(ν, e) ≤ C_{S_i} − Φ^(X)_{S_i}(γ_i); the §7.1 toy with default M is flagged as bound-violation; the Toy-M variant of §9.4 (C_s := 5) is the admissible separated-mode witness
- P7 checks the generic image/preimage adjunctions on the full powerset lattices over the **bounded length-≤2** trajectory sets (15 × 3 trajectories over the full bounded length-≤2 edge-path sets enumerated exhaustively — the powerset Galois connection is over the full bounded sets, not only the stay-in-K admissible subset — not sampling; not the full infinite edge-path universe — the skeleton has zero-burden self-loops; powerset instantiation — the fiber-lattice form is Theorem 11's analytic statement proved in general at companion §12, the adjoints landing in the complete sublattice A(D) per [admissibility])
- Algorithm 11.7 returns the exact viability set on the toy (zero resolution loss); Lemma 11.6 emptiness certificate certified by edge-severance
- Adm is a predicate on edge-paths (Definition 2.1): `is_path` guards trajectory well-formedness first, so a malformed ν whose pushforward stays in K but is not an edge-path is rejected (negative control NC7), and the Beck–Chevalley functors of `beck_chevalley_check.py` act on well-formed trajectory predicates
- Capacities are fixed in the source declarations used by each example. Python objects remain mutable: NC5 demonstrates that revising a capacity can destroy the original IE witness; it does not prevent assignment or provide a physical seal.
