# ONTOΣ XIV bundle — MANIFEST

Reproducibility map for the bundle: every source document and runnable harness, its role, how to run it, the expected one-line
result, and the **claim register** it sits in. The register is deliberate — the bundle is strong as a
class-conditional formal programme and honest (not strong) as empirical/deployment work.

- **Bundle DOI:** 10.17605/OSF.IO/KAGMH (single OSF deposit covering the corpus works + the robustness companion + the deployment-protocol node + the verification harness as one citable unit).
- **Axiomatic anchor:** NC2.5 v2.1 = 10.17605/OSF.IO/NHTC5.
- **License:** CC BY-NC-ND 4.0. **Author:** Maksim Barziankou (MxBv).
- **Harnesses:** Python 3, standard library only, deterministic, survive `python -O` (they use `check()` /
  `if not …: raise`, never bare `assert`). Run each with `PYTHONIOENCODING=utf-8 python <path>` from the
  bundle root.

## Register legend
- **Sealed-core** — the formal NC2.5 cross-layer programme; theorems are *derived within specified
  categorical classes, structural statements under operational test outside them* (see each doc's §0 / §6.5).
- **Robustness companion** — margin / ledger-invariance / portability / finite-reduction results for the core.
- **Deployment node** — a *deployment-CANDIDATE* admission gate + scorer; **not** a deployment witness, **not**
  physical measurement. Promotion to a witness needs real sealed measurements run through the same gate.
- **Illustration / Model-witness** — toys and a simulated pilot; not measured data, not a graded benchmark.

## Documents
| File | Role | Claim register |
|---|---|---|
| `ONTOΣ XIV — A Plain Reader's Introduction.md` | Entry point; §4 per-claim Claim/Status/Class/Falsifier table | Sealed-core (reader-facing) |
| `ONTOΣ XIV — Nested Substrates and the Frame-Relative Derivative.md` | Essay (philosophical-mathematical register) | Sealed-core |
| `Cross-Layer Forgetful Separation — A Categorical Foundation.md` | Formal companion (Theorems 1–14, §§9–12 closure layer) | Sealed-core |
| `Operator-Mobility — Structural Layers over Dynamics.md` | Schema paper (4 instances of the forgetful-separation pattern; closes no source OP) | Sealed-core |
| `robustness-companion/Robustness of the Cross-Layer Separation — Margin, Ledger-Invariance, and Portability.md` | Margin (FD-1) / ledger-invariance (FD-5) / portability (FD-2) / finite-reduction (Thm R) | Robustness companion |
| `deployment-protocol/Deployment Protocol for Nested Substrates — Sealed Ledgers, IE Admission, and Cross-Layer Audit.md` | The deployment-candidate admission procedure + the verified/caller-supplied/future-work split (§9) | Deployment node |
| `README.md`, `harness/README.md` | Bundle overview; harness API surface (auto-generated) | — |
| `ERRATA.md` | Witness/monitor corrections, one-universe BC exactness and admissible finite reduction; deposited sources remain unchanged | Repository correction; deposited files preserved |

## Harnesses (run-command → expected one-line result → claim-status)
| File | Role | Expected (tail) | Claim-status |
|---|---|---|---|
| `harness/finite_state_harness.py` | Nine core checks on finite instances + arithmetic certificates; P7 is a powerset instance, not the A(D) landing of Theorem 11 | `9/9 core checks passed …` | Sealed-core, code-behaviour |
| `harness/negative_tests.py` | Fail-harness: malformed cases are rejected, including a noncommuting localisation square for the bare identity (NC6) | `7/7 negative controls correctly REJECT …` | Sealed-core, code-behaviour |
| `harness/teeth_audit.py` | Bounded mutation gate: seven core-value cases and four NC6 first-failure cases | `teeth audit: OK — all 11 mutations are CAUGHT …` | Sealed-core, code-behaviour |
| `harness/beck_chevalley_check.py` | Set-level Beck–Chevalley defects with separately classified monic discrete instances; see ERRATA | `Beck-Chevalley witness: … Proposition 12.1d is confirmed …` | Sealed-core, code-behaviour |
| `harness/check_bundle_consistency.py` | Whole-bundle drift gate C1 sig / C2 assert / C3 banlist / C4 API-from-code / C5 advertised-entrypoint import / C6 doc-count+signature+inventory / C7 no-vacuum check() / C8 no-hidden-char / C10 required-doc inventory | `bundle consistency: OK … 0 drift` | Tooling gate |
| `harness/gen_api_doc.py` | Generates the harness/README API surface from `inspect.signature` (`--check` / `--write`) | (no output on `--check` when in sync) | Tooling |
| `harness/walker_swarm_demo.py` | Walk-through of the toy nested pair | demo print | Illustration |
| `harness/walker_swarm_continuous_pilot.py` | Continuous-domain budget pilot (numerical gates; nesting/admissibility supplied analytically) | pilot print, exit 0 | Model-witness pilot |
| `robustness-companion/harness/robustness_harness.py` | FD-1 margin / FD-5 invariance / FD-2 portability / additive, admissible-deletion finite reduction | `6/6 robustness witnesses verified …` | Robustness companion, code-behaviour |
| `deployment-protocol/harness/deploy_score.py` | Admission gate + IE scorer (`validate` / `admit_and_score` / `full_admission`); built FROM the declaration | `deployment scorer: strict well-formedness gate …` | Deployment node, code-behaviour |
| `deployment-protocol/harness/sim_benchmark.py` | Fixed **simulated scenario battery** (branch-regression; **not** a graded/empirical benchmark) | `selftest: scenario battery has teeth …` + CSV | Deployment node, Model-witness |
| `deployment-protocol/harness/ledger_family_harness.py` | Cross-observable stress — **negative result**: the lower-threshold IE proxy is not observable-free (under this stress setup) | `selftest: cross-observable family has teeth …` | Deployment node, limitation |
| `deployment-protocol/harness/bc_portability_audit.py` | Monic worked examples on declared path sets; nonmonic controls refused (physical audit remains future work) | `selftest: monic model-change examples discriminate exact/defective …` | Deployment node, procedure |
| `deployment-protocol/harness/deployment_schema.json` | JSON schema for the sealed declaration (runtime `validate` is the authoritative stricter boundary) | — | Deployment node |

## Reproduce the full battery
```
cd <bundle root>
( for f in harness/finite_state_harness.py harness/negative_tests.py harness/teeth_audit.py harness/beck_chevalley_check.py \
         harness/check_bundle_consistency.py robustness-companion/harness/robustness_harness.py \
         deployment-protocol/harness/deploy_score.py deployment-protocol/harness/sim_benchmark.py \
         deployment-protocol/harness/ledger_family_harness.py deployment-protocol/harness/bc_portability_audit.py; do
  PYTHONIOENCODING=utf-8 python "$f" || exit 1
done )
```
All scripts exit 0 under normal and `python -O` execution. `check_bundle_consistency.py` is the single
gate that, in addition, verifies every advertised script above imports cleanly (C5).

## What the bundle does and does not establish
It fixes, formally and runnably, the cross-layer nesting structure and a falsification surface. It does
**not** supply measured physical data and does **not** upgrade any claim to an unconditional theorem.
Class-conditional closures upgrade the core claims to derived theorems *within their specified classes*;
outside those classes the structural-statement register is preserved. The deployment node admits a
concrete pair only at the *candidate* level.
