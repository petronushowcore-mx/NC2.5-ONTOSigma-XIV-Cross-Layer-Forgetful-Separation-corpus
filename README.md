# NC2.5 — ONTOΣ XIV corpus + Operator-Mobility schema paper

This repository contains four interlocking works from the NC2.5 (Navigational Cybernetics 2.5) corpus, ordered by recommended reading sequence, together with a robustness companion to the cross-layer formal companion, a deployment-protocol node (a candidate-level admission gate + scorer; not a deployment witness), and the finite-state executable-witness harness. The bundle DOI below covers all of these as one citable unit.

> **Status (read first).** This bundle is a *class-conditional formal programme with executable witnesses*. XIV.1 / XIV.2 / XIV.3 are *derived theorems only within their specified categorical / finite-state classes* and *structural statements under operational test* outside them; the canonical walker-and-swarm pair is an **Illustration**, not a physical or deployment witness. The deployment-protocol node is **candidate-level only** (a sealed-declaration admission gate + scorer), not physical measurement. The harness supplies **executable witnesses / regression checks** — it is **not** a proof-assistant formalisation, and the deployment audit artifacts are trusted, shape- and binding-checked records, **not** content-verified evidence. No physically-confirmed cross-layer result is claimed.

**Author:** Maksim Barziankou (MxBv)  
**Affiliation:** The Urgrund Laboratory  
**License:** CC BY-NC-ND 4.0  
**Bundle DOI:** 10.17605/OSF.IO/KAGMH (single OSF deposit covering all four corpus works + the robustness companion + the deployment-protocol node + verification harness as one citable unit)  
**Axiomatic core anchor:** NC2.5 v2.1, DOI 10.17605/OSF.IO/NHTC5

**Formal corrections:** read [ERRATA.md](ERRATA.md) before using the witness/monitor claims, Proposition 12.1d or the robustness finite-reduction theorem. It supplies witness data and the normal-baseline condition, aligns the BC trajectory universes, and adds admissibility preservation under zero-loop deletion.

### Run it

Python 3, standard library only, nothing to install:

```bash
python harness/finite_state_harness.py
python harness/check_bundle_consistency.py
```

**What a green run establishes.** Nine core checks pass on the §7.1 toy and
materialised members of the §7.7 family, with arithmetic certificates for the
large-n case. P7 checks the generic powerset adjunction instance; it does not
construct the admissibility sublattice A(D) of Theorem 11. The consistency gate
reports no drift in its declared mechanical checks over the bundle.

**What it does not establish.** Anything above the status this corpus declares for
itself. On the page's own taxonomy — *Illustration → Model witness → Deployment
candidate → Deployment witness → Falsifier* — the canonical walker-swarm pair
stands at **Illustration**, with no sealed measurement declarations, and the §7.1
toy and §7.7 family are *Model witnesses*. A finite enumeration over declared
models is not a measurement of a deployed system.

---

## Contents

| # | File | Role |
|---|---|---|
| 1 | `ONTOΣ XIV — A Plain Reader's Introduction.md` | entry-point, no prerequisites |
| 2 | `ONTOΣ XIV — Nested Substrates and the Frame-Relative Derivative.md` | main essay: XIV.1, XIV.2, XIV.3 structural statements + Regime W §3-bis |
| 3 | `Cross-Layer Forgetful Separation — A Categorical Foundation.md` | formal companion: categorical scaffolding, Theorems 1–14, §10 spectral derivation, §11 Regime W formalisation, §12 κ-parameterised triple |
| 4 | `Operator-Mobility — Structural Layers over Dynamics.md` | schema paper identifying four NC2.5 works ([3ESN4] Domenoid + [94GWQ] Spin + [ZY3PW] Operator-Mobility + [XIV] cross-layer pair) as four instances of one architectural pattern |
| 5 | `robustness-companion/Robustness of the Cross-Layer Separation — Margin, Ledger-Invariance, and Portability.md` (+ `robustness-companion/harness/`) | robustness companion: delivers FD-1 (IE-margin) / FD-2 (portability) / FD-5 (declaration-invariance) / finite-reduction (Thm R) of the formal companion §6.8 within their declared classes, with the finite-reduction premises corrected in [ERRATA.md](ERRATA.md); six executable witness groups in `robustness_harness.py` |
| 6 | `deployment-protocol/Deployment Protocol for Nested Substrates — Sealed Ledgers, IE Admission, and Cross-Layer Audit.md` (+ `deployment-protocol/harness/`) | deployment-protocol node: sealed-declaration admission gate + IE scorer (`deploy_score.py`), cross-observable stress, BC portability audit, simulated scenario battery — **candidate-level only, not a deployment witness** |
| — | `harness/` | finite-state executable-witness harness: 9/9 core checks on finite instances of companion claims, by enumeration on the §7.1 toy and on materialised instances of the §7.7 parametric family (n ≤ 1000) plus arithmetic certificates for larger-n members (the ∀ε universality itself resting on the companion's analytic proof, not on machine enumeration) — stdlib-only Python, deterministic, < 1 s; not a proof-assistant: abstract statements over arbitrary fiber lattices / continuous domains follow from the analytic proofs in companion §§7–11, per the scope disclaimer at §9.4. A companion FAIL-harness (`negative_tests.py`, 7/7) verifies the criteria correctly *reject* malformed cases — non-injective ν, non-K-preserving pushforward, M-overhead-bound violation, a non-exhausting event presented as a fake IE, a post-hoc capacity-revision destroying a sealed IE witness, failure of the bare identity to lift across differing localisation maps (NC6 square check), and a ν mapping a lower edge to a non-edge of the upper skeleton (in-K but not an edge-path) — so the discriminators are non-vacuous, not merely satisfied by one hand-built witness; and `beck_chevalley_check.py` exhibits the cross-layer Beck–Chevalley defect (companion Proposition 12.1a, §12.1-bis) — the two lax inclusions hold on commuting set squares; separately classified monic discrete examples witness exact and defective nested transport. Nonmonic examples and the random sweep are general set-level controls |

## Recommended reading order

1. **Intro** — sets the scene; defines walker/swarm; states the three claims (XIV.1 Load Incommensurability, XIV.2 Epistemic Independence, XIV.3 Concentrated Collapse) in plain register.

2. **Essay** — the main argument; develops imposed spin (§3 prose), Regime W (§3-bis), the falsification surface (§6), and the cross-references to the formal companion.

3. **Companion** — the categorical machinery. Recommended for readers who want the formal layer: $\mathsf{NestedSub}$ category, Independent-Exhaustion as forward-only discriminator, the X+M structural law for $\Phi^\times$, the point-mass-in-potential class with spectral refinement (§10.7), and the $\kappa$-parameterised cross-layer adjoint triple closing OP 6.3.

4. **Operator-Mobility — Structural Layers over Dynamics** — schema-level reading. Identifies the XIV pair (essay + companion) as one of four instances of a forgetful-separation-over-dynamics pattern; provides a 4×7 instantiation matrix, two schema-level propositions (existence of the adjoint triple from complete-lattice fibers; canonical minimal repair), one certificate-independence proposition by exhibition, and an open-slot registry.

The harness (`harness/`) is referenced by the companion at §9.4, §11.2 and §11.3 and runs nine core checks on finite instances by enumeration on materialised finite-state instances plus arithmetic certificates for the parametric family (the ∀ε universality of the §7.7 family rests on the companion's analytic proof; the harness checks materialised members n ≤ 1000 plus the family's arithmetic pattern). Run:

```bash
python harness/finite_state_harness.py     # 9/9 core checks, < 1 s
python harness/negative_tests.py           # 7/7 negative controls correctly reject malformed cases
python harness/teeth_audit.py              # 7 core-value mutations + 4 NC6 square/control mutations
python harness/beck_chevalley_check.py     # cross-layer Beck–Chevalley defect witness (lax inclusions + Δ⁺/Δ⁻ defects)
python harness/check_bundle_consistency.py # doc/code drift gate: 0 drift (C1 sig / C2 assert / C3 killed-phrase / C4 API-sync / C5 entrypoint-import / C6 doc-count+inventory / C7 no-vacuum check() / C8 no-hidden-char / C10 required-doc inventory)
python harness/walker_swarm_continuous_pilot.py
python harness/walker_swarm_demo.py
python robustness-companion/harness/robustness_harness.py  # 6/6 robustness witnesses (FD-1 / FD-5 / FD-2 / finite-reduction Thm R)
python deployment-protocol/harness/deploy_score.py         # deployment-candidate admission gate + IE scorer
python deployment-protocol/harness/sim_benchmark.py        # fixed simulated scenario battery (branch-regression)
python deployment-protocol/harness/ledger_family_harness.py # cross-observable stress (negative result: lower-threshold proxy not observable-free)
python deployment-protocol/harness/bc_portability_audit.py # BC portability audit on worked coarse-graining squares
```

The verification and negative-control harnesses use `check()` (an unconditional raise), not `assert`, so the verification is **not** silently vacated under `python -O`; `beck_chevalley_check.py` imports the same `check()`, and `walker_swarm_continuous_pilot.py` uses an explicit `raise` for its Theorem 6 bound and IE budget checks; its nesting and admissibility data are supplied by the analytical model in companion §11.3.

## Claim status at a glance

A navigational summary; the authoritative per-claim register lives in the intro (§4 Claim/Status/Class/Falsifier table) and the companion (§0-bis registers, §6.5 status table). Each XIV claim is a *derived theorem within a specified categorical class* and a *structural statement under operational test* outside it.

| Claim | Derived-theorem class (companion) | Canonical walker-swarm |
|---|---|---|
| **XIV.1** Load Incommensurability | ν-coupled events under sealed declarations — §9 / Theorem 7 | Illustration |
| **XIV.2** Epistemic Independence | point-mass-in-potential subcategory, uniformly in the event — §10 / Theorems 8–9 | outside proved class (spin-bearing) |
| **XIV.3** Concentrated Collapse | separated X+M, any declared weight — §12 / Theorems 11–14 | Illustration (X-aggregated mode) |
| *Imposed spin* (§3) | unnumbered prose by design — no categorical lift in this pair | canonical illustration |
| **Regime W** (§3-bis) | §11.1 with [corrections](ERRATA.md): explicitly supplied carrier/witness data; indistinguishability requires equality of the complete observation channel | folding establishes a carrier-level obstruction; full Regime W and a normal baseline require additional premises |

Deployment status of the canonical walker-swarm pair: **Illustration** (no sealed measurement declarations). Full taxonomy: *Illustration → Model witness → Deployment candidate → Deployment witness → Falsifier* (companion §6.7). The §7.1 toy and §7.7 family are *Model witnesses*. The work is a class-conditional formal programme + scaffolding, not a deployment-level or fully machine-verified theorem package.

## Cross-corpus references

Throughout, the following corpus citation labels appear:

- **[3ESN4]** *Domenoid of Admissibility*, DOI 10.17605/OSF.IO/3ESN4
- **[94GWQ]** *Structural Spin as a Forgetful Separation*, DOI 10.17605/OSF.IO/94GWQ
- **[ZY3PW]** *Operator-Mobility: Formal Foundations*, DOI 10.17605/OSF.IO/ZY3PW
- **[NHTC5]** *Navigational Cybernetics 2.5*, v2.1 (axiomatic core anchor), DOI 10.17605/OSF.IO/NHTC5

Work 4 (Operator-Mobility: Structural Layers over Dynamics) extends [ZY3PW] and treats the XIV pair (the essay `ONTOΣ XIV — Nested Substrates and the Frame-Relative Derivative.md` + the formal companion `Cross-Layer Forgetful Separation — A Categorical Foundation.md`) as the cross-layer instance.

## Status

- Works 1, 2, 3 — the XIV trifecta; harness 9/9 core checks PASS; logical quote-punctuation throughout.
- Work 4 — the Operator-Mobility schema paper.
- Robustness companion — six witness groups (FD-1 / FD-5 / FD-2 / finite reduction under the additive and admissible-deletion premises in [ERRATA.md](ERRATA.md)).
- Deployment node — deployment-candidate admission gate + scorer (`deployment-protocol/`); 4 harnesses PASS; candidate-level only, not a deployment witness.

## License

Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0).

Contact: research@petronus.eu
