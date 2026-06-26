---
title: "Robustness of the Cross-Layer Separation: Margin, Ledger-Invariance, and Portability"
subtitle: "A Robustness Companion to ONTOΣ XIV — Cross-Layer Forgetful Separation"
date: "June 2026"
author: "Maksim Barziankou (MxBv), The Urgrund Laboratory"
license: "CC BY-NC-ND 4.0"
doi: "10.17605/OSF.IO/KAGMH"
axiomatic_anchor: "NC2.5 v2.1, DOI 10.17605/OSF.IO/NHTC5"
companion_of: "Cross-Layer Forgetful Separation: A Categorical Foundation (bundled DOI 10.17605/OSF.IO/KAGMH)"
---

# Robustness of the Cross-Layer Separation: Margin, Ledger-Invariance, and Portability

## A Robustness Companion to ONTOΣ XIV

**Author:** Maksim Barziankou (MxBv)
**Date:** June 2026
**Affiliation:** The Urgrund Laboratory, Poznań
**Bundle DOI:** 10.17605/OSF.IO/KAGMH (bundled with the ONTOΣ XIV corpus: intro + essay + formal companion + Operator-Mobility schema paper + deployment-protocol node + verification harness; the present robustness companion is an additional file under the same deposit)
**License:** CC BY-NC-ND 4.0
**Axiomatic core anchor:** NC2.5 v2.1, DOI 10.17605/OSF.IO/NHTC5

---

## Abstract

The formal companion *Cross-Layer Forgetful Separation: A Categorical Foundation* registers (its §6.8) five forward directions opened by its closure and Beck–Chevalley layers. The present short companion **delivers three of them as theorems within the finite-state / trajectory-universe class**, each backed by an executable witness:

- **FD-1 — IE-robustness margin.** A quantitative margin $m_{\mathrm{IE}}$ refining the binary Independent-Exhaustion discriminator, with a stability theorem (Theorem 2.3): for an IE pair the nested verdict is preserved on a ball of radius $m_{\mathrm{IE}}$ in the *margin coordinates* $(u, \ell)$ — equivalently under a scalar declaration sup-norm perturbation of size $< m_{\mathrm{IE}}/2$ (each of $u = C_S - \Phi_S$, $\ell = \Phi_{S_i} - C_{S_i}$ moves by up to twice the scalar perturbation). The guarantee is one-sided — a nested pair cannot cross to role-bound within the ball — and is defined for $m_{\mathrm{IE}} > 0$ (a role-bound pair has $m_{\mathrm{IE}} = -\infty$).
- **FD-5 — declaration-invariance.** The IE verdict is invariant under any admissible (strictly-increasing) reparameterisation of the burden/capacity ledger (verdict-invariance is a *threshold-order* property; the *ledger-preserving* subclass additionally needs $\varphi(0)=0$, so that $\varphi\circ\Phi$ stays a valid substrate burden), and the XIV.1 load asymmetry survives — exactly under linear rescaling, within a bounded factor under bi-Lipschitz reparameterisation. This answers the standing objection that a cross-layer asymmetry might be an artefact of a conveniently-chosen ledger.
- **FD-2 — portability.** For an admissibility-built cross-layer effect functor, factorisation through the epistemic-forgetful functor $E$ together with Beck–Chevalley exactness of a model-change square makes the effect's prediction invariant under *both* epistemic relabelling (vertical) and model-change transport (horizontal).

The mathematics is elementary (order theory + the descent/Beck–Chevalley apparatus already in the companion); the contribution is to convert three declared-not-derived exposure points into theorems, and in particular to show — for FD-5 — that the cross-layer asymmetry is forced by the *structure* of the nested pair rather than by the choice of ledger. The results are stated at the finite-state / powerset level the accompanying harness verifies; the continuous-domain and general-fiber-lattice extensions are left open. A finite-reduction theorem (§5-bis, Theorem 5-bis.4) shows the bounded harness enumeration is *complete* — a certificate, not a mere witness — for these path-enumerated properties on the declared class.

---

## 0. Scope and position

This is a companion to *Cross-Layer Forgetful Separation: A Categorical Foundation* (the «formal companion»). It imports that note's machinery wholesale and proves three of its §6.8 forward directions. It introduces no new primitive structure.

**What this note delivers** (within the finite-state / trajectory-universe class):
- FD-1: the margin $m_{\mathrm{IE}}$ (Definition 2.1), its boundary placement on the bundle's witnesses (Proposition 2.2), and the stability theorem (Theorem 2.3).
- FD-5: verdict invariance under admissible reparameterisation (Theorem 3.2) and asymmetry survival (Theorem 3.3).
- FD-2: the portability theorem (Theorem 4.2), via E-factorisation $\times$ Beck–Chevalley exactness.
- Finite-reduction (Theorem 5-bis.4, §5-bis): the bounded harness enumeration *certifies* the IE / margin / cost-projection properties for the full (infinite) admissible universe on the declared reduction class — closing the «bounded toy vs class» gap for those properties.

**What this note does not claim.** It does not derive the burden/capacity/maintenance declarations from substrate structure (that remains the formal companion's residue); it does not lift the margin or the portability statement to continuous state spaces or to the general fiber lattice (both open); and it does not turn the walker-and-swarm example into a physical witness. The asymmetry shown invariant here is invariant across *admissible ledgers*, which is a structural — not a physical — robustness statement. The standing operational-test register of XIV.1–XIV.3 and the deployment taxonomy of the formal companion §6.7 are unchanged.

**Relation to the formal companion's §6.8.** These three results upgrade FD-1, FD-2, FD-5 from *named directions* to *delivered theorems within the finite-state / powerset class*; FD-3 (sealed uncertainty envelope) and FD-4 (minimal testability dimension) remain named directions there.

---

## 1. Preliminaries (imported by reference)

From the formal companion we import without redevelopment:

- **Substrate object** $\mathfrak{S} = (X, \mathsf{D}_S, \mathrm{Adm}_S, \Phi_S, C_S)$ and **nested pair** $(\mathfrak{S}, \mathfrak{S}_i, \nu)$ (Definitions 2.1, 2.2); the budget $\tau_S(\gamma) = C_S - \Phi_S(\gamma)$.
- **Independent-Exhaustion criterion** (Definition 3.1, forward-only, first-crossing): the pair is *nested* iff there is an admissible lower trajectory $\gamma_i$ with $\Phi_{S_i}(\gamma_i) \ge C_{S_i}$ at first crossing (lower exhausts) while $\Phi_S(\nu_* \gamma_i) < C_S$ (upper alive). (First-crossing fixes *entry* into the binary criterion; the margin $m_{\mathrm{IE}}$ below reads the whole-trajectory overshoot $\Phi_{S_i}(\gamma_i)-C_{S_i}$ maximised over $\mathrm{Adm}_{S_i}$, which includes that first-crossing witness — see companion FD-1.)
- The **§7.1 toy**, the **§7.7 parametric family** $\{(\mathfrak{S}^n_{\mathrm{w}}, \mathfrak{S}^n_{\mathrm{s}}, \nu^n)\}_{n \ge 2}$, and the **§7.7.7 M-enabled variant**.
- The **epistemic-forgetful functor** $E \colon \mathsf{NestedSub}_{\mathrm{epi}} \to \mathsf{NestedSub}_{\mathrm{bare}}$ (Theorem 3), the **factorisation criterion** (Theorem 4: $\mathcal{F}$ factors through $E$ iff constant on $E$-fibres), the **point-mass effect functor** $\mathcal{F}^{\mathrm{phys}}$ (Theorem 8) and the negative witness (Proposition 8.10).
- The **cross-layer Beck–Chevalley apparatus** of §12.1-bis: the lax inclusions and defects $\Delta^{+}_{\mathrm{BC}}, \Delta^{-}_{\mathrm{BC}}$ (Definition 12.1a / Proposition 12.1a) and the **exact-square characterisation** (Proposition 12.1d: a square is BC-exact iff the comparison map to the trajectory-level pullback is surjective — a weak pullback).

All statements below are at the same finite-state / trajectory-universe (powerset) level as those imports.

---

## 2. FD-1 — The IE-robustness margin

The Independent-Exhaustion criterion is binary: a pair is nested or role-bound. For a pair *near the boundary* a small change in the declared $\Phi$ or $C$ can flip the verdict (formal companion Remark 6.7.1a, OP 6.4). We refine the discriminator to a quantitative margin.

**Definition 2.1 (IE margin).** For a nested pair $(\mathfrak{S}, \mathfrak{S}_i, \nu)$ and an admissible lower trajectory $\gamma_i$, write
$$ u(\gamma_i) := \tau_S(\nu_* \gamma_i) = C_S - \Phi_S(\nu_* \gamma_i), \qquad \ell(\gamma_i) := \Phi_{S_i}(\gamma_i) - C_{S_i} = -\tau_{S_i}(\gamma_i). $$
The *IE-witness set* is $\mathcal{W} := \{\gamma_i \text{ admissible} : u(\gamma_i) > 0 \text{ and } \ell(\gamma_i) \ge 0\}$. By Definition 3.1 the pair is nested iff $\mathcal{W} \ne \varnothing$. The *IE-robustness margin* is
$$ m_{\mathrm{IE}} := \max_{\gamma_i \in \mathcal{W}} \min\bigl(u(\gamma_i),\ \ell(\gamma_i)\bigr) \in [0, \infty], \qquad m_{\mathrm{IE}} := -\infty \text{ if } \mathcal{W} = \varnothing. $$

*Reading.* $\mathcal{W} \ne \varnothing \Leftrightarrow$ IE holds; $m_{\mathrm{IE}} > 0 \Leftrightarrow$ IE holds *robustly* (a witness lies strictly inside both half-spaces $u > 0$, $\ell > 0$); $m_{\mathrm{IE}} = 0 \Leftrightarrow$ *boundary-fragile* (every witness saturates $u = 0$ or $\ell = 0$). In the finite-state setting $\mathcal{W}$ ranges over the *bounded* admissible path universe the harness enumerates (paths up to its length bound): the full set of finite admissible edge-paths is infinite when the skeleton carries zero-burden self-loops, but under the first-crossing convention with positive per-edge burden the IE witness is attained at bounded length, and appending a zero-burden loop adds no new $(u, \ell)$ pair — so $m_{\mathrm{IE}}$ is well-defined.

**Proposition 2.2 (the bundle's witnesses are boundary-fragile).** On the §7.1 toy, on every member $n \ge 2$ of the §7.7 family, and on the §7.7.7 M-variant, $m_{\mathrm{IE}} = 0$. A declaration with strict overshoot $\Phi_{S_i} > C_{S_i}$ at the exhausting event gives $m_{\mathrm{IE}} > 0$.

*Proof.* Each named witness saturates $\Phi_{S_i} = C_{S_i}$ *exactly* at first crossing (e.g. the toy's $\gamma_i = (s_0, s_1)$ has $\Phi_{\mathrm{s}} = 3 = C_{\mathrm{s}}$), so $\ell(\gamma_i) = 0$ while $u(\gamma_i) > 0$; the best witness gives $\min(u, 0) = 0$, and no admissible trajectory attains $\ell > 0$ because the lower burden cannot exceed $C_{S_i}$ under these declarations. Conversely the toy declaration with $\varphi_{\mathrm{s}}(s_0, s_1) = 5$ and $C_{\mathrm{s}} = 3$ gives $\ell(s_0, s_1) = 2 > 0$, $u(s_0, s_1) = C_{\mathrm{w}} - \Phi_{\mathrm{w}}(w_0, w_1) = 20 - 1 = 19 > 0$, so $m_{\mathrm{IE}} = \min(19, 2) = 2$. $\square$ *(Witnessed: `robustness_harness.py`, FD-1 margin — toy / family $n = 2,3,10,100$ / M-variant all $0$; overshoot $= 2$.)*

**Theorem 2.3 (IE stability under bounded perturbation).** Let $(\mathfrak{S}, \mathfrak{S}_i, \nu)$ be nested with margin $m_{\mathrm{IE}} = m > 0$, witnessed by $\gamma_\star$. For a perturbed declaration $(\widetilde{\Phi}, \widetilde{C})$ let $\widetilde{u}, \widetilde{\ell}$ be the perturbed quantities at $\gamma_\star$.

(i) If $\lvert \widetilde{u}(\gamma_\star) - u(\gamma_\star) \rvert < m$ and $\lvert \widetilde{\ell}(\gamma_\star) - \ell(\gamma_\star) \rvert < m$, then $\widetilde{u}(\gamma_\star) > 0$ and $\widetilde{\ell}(\gamma_\star) \ge 0$, so the perturbed pair is still nested.

(ii) Consequently a sup-norm perturbation of the four scalars $(\Phi_S(\nu_*\gamma_\star), C_S, \Phi_{S_i}(\gamma_\star), C_{S_i})$ of size $< m/2$ preserves the nested verdict (each of $u, \ell$ moves by $< 2 \cdot m/2 = m$).

*Proof.* At the witness, $u(\gamma_\star) \ge m$ and $\ell(\gamma_\star) \ge m$ by definition of the margin. (i): $\widetilde{u}(\gamma_\star) > u(\gamma_\star) - m \ge 0$ and $\widetilde{\ell}(\gamma_\star) > \ell(\gamma_\star) - m \ge 0$; the strict/non-strict signs match the witness conditions, so $\gamma_\star$ still witnesses IE. (ii): $u = C_S - \Phi_S(\nu_*\gamma_\star)$ changes by at most twice the per-scalar perturbation, similarly $\ell$; apply (i). $\square$ *(Witnessed: FD-1 stability — perturbing $C_{\mathrm{s}}$ on the overshoot pair by $\delta < 2$ preserves the verdict and shrinks the margin by exactly $\delta$; $\delta = 2$ reaches the boundary; $\delta > 2$ loses IE.)*

Theorem 2.3 closes the *margin half* of OP 6.4 on the finite-state side: near-boundary pairs ($m_{\mathrm{IE}}$ small) are flagged as fragile, robustly-nested pairs ($m_{\mathrm{IE}}$ large) carry a certified tolerance. The continuous-domain margin remains open.

---

## 3. FD-5 — Declaration-invariance of the verdict and the asymmetry

The IE verdict and the X+M cost law are computed from the *declared* $(\Phi, C, M)$, which the formal companion (§6.5, §9.5) records as deployment inputs, not derived quantities. The objection this invites is that a cross-layer asymmetry could be manufactured by a convenient choice of ledger. We show it cannot: the verdict is invariant, and the asymmetry survives, across a whole class of admissible ledgers.

**Definition 3.1 (admissible reparameterisation).** A *reparameterisation* of a substrate's declaration by a strictly-increasing $\varphi \colon [0, \infty) \to [0, \infty)$ replaces the burden *functional* and the capacity by their post-compositions: $\Phi \mapsto \varphi \circ \Phi$ and $C \mapsto \varphi(C)$. (Upper and lower substrates may carry different $\varphi_S, \varphi_i$.) It is *bi-Lipschitz with constant $L \ge 1$* if $\varphi(0) = 0$ and $L^{-1} x \le \varphi(x) \le L x$ for all $x \ge 0$.

*Remark (functional, not per-edge).* $\varphi$ is applied to the cumulative burden $\Phi(\gamma)$, not to the per-edge step-burdens. Per-edge application preserves the exhaustion threshold only for linear $\varphi$ (since $\sum_k \varphi(c_k) \ne \varphi(\sum_k c_k)$ in general); the functional-level reparameterisation is the admissible class for arbitrary trajectories.

**Theorem 3.2 (verdict invariance).** For any admissible reparameterisation $(\varphi_S, \varphi_i)$, the IE-witness set $\mathcal{W}$ — and hence the classification *robustly nested / boundary / role-bound* — is unchanged.

*Proof.* Strict monotonicity preserves each defining order-relation of $\mathcal{W}$, in both directions:
$$ \varphi_i(\Phi_{S_i}(\gamma)) \ge \varphi_i(C_{S_i}) \iff \Phi_{S_i}(\gamma) \ge C_{S_i} \quad (\ell \ge 0 \text{ preserved}), $$
$$ \varphi_S(C_S) > \varphi_S(\Phi_S(\nu_*\gamma)) \iff C_S > \Phi_S(\nu_*\gamma) \quad (u > 0 \text{ preserved}). $$
So $\gamma \in \mathcal{W}$ under $(\Phi, C)$ iff $\gamma \in \mathcal{W}$ under the reparameterised declaration; $\mathcal{W}$ is identical and the sign-classification of $m_{\mathrm{IE}}$ follows. $\square$ *(Witnessed: FD-5 invariance — verdict constant under $\{ \mathrm{id}, 2x, x/3, x^2, 3x+1 \}$ on both the robust overshoot pair and the boundary toy. The claim is non-vacuous: a non-admissible decreasing $\varphi$ flips it, as the harness selftest checks.)*

**Theorem 3.3 (asymmetry survival).** Consider an event with $\Phi_S(\nu_*\gamma) < C_S$ and $\Phi_{S_i}(\gamma) \ge C_{S_i}$ (an IE-witnessing event, asymmetric in the XIV.1 sense), with capacities $C_S, C_{S_i} > 0$ throughout (so the normalised costs are well-defined); write $\pi_S = \Phi_S / C_S$, $\pi_i = \Phi_{S_i} / C_{S_i}$, with gap ratio $G = \pi_i / \pi_S$.

(i) *Linear:* under $\varphi(x) = cx$ ($c > 0$, applied to a substrate's $\Phi$ and $C$) the normalised cost of that substrate is unchanged ($c\Phi / cC = \Phi / C$); applied to both substrates, $G$ is invariant exactly.

(ii) *Survival:* under any admissible $\varphi_S, \varphi_i$, the asymmetry neither inverts nor vanishes: $\varphi_S(\Phi_S) / \varphi_S(C_S) < 1 \le \varphi_i(\Phi_{S_i}) / \varphi_i(C_{S_i})$, so the reparameterised gap ratio $G' \ge 1$.

(iii) *Bounded distortion:* if $\varphi_S, \varphi_i$ are bi-Lipschitz with constant $L$ (so $\varphi(0) = 0$), each normalised cost distorts by a factor in $[L^{-2}, L^2]$, hence $G' \in [L^{-4} G,\ L^4 G]$ — bounded away from $0$ and $\infty$ for finite $L$.

*Proof.* (i) immediate. (ii) $\varphi_S$ increasing with $\Phi_S < C_S$ gives $\varphi_S(\Phi_S) < \varphi_S(C_S)$, so $\pi'_S < 1$; $\varphi_i$ increasing with $\Phi_{S_i} \ge C_{S_i}$ gives $\pi'_i \ge 1$; hence $G' = \pi'_i / \pi'_S \ge 1$. (iii) $\varphi(0) = 0$ and $L^{-1}x \le \varphi(x) \le Lx$ give $\varphi(\Phi)/\varphi(C) \in [L^{-1}\Phi / (LC),\ L\Phi / (L^{-1}C)] = [L^{-2},\ L^2] \cdot (\Phi/C)$; the quotient of two such ratios lies in $[L^{-4}, L^4] \cdot G$. $\square$ *(Witnessed: FD-5 gap — linear reparameterisations preserve $G = 20$ exactly on the toy designated event; the canonical toy event saturates ($\Phi_{S_i} = C_{S_i}$, lower ratio $= 1$), which makes a nonlinear gap test there degenerate, so the nonlinear case $x^2, 3x+1$ is exercised on a non-degenerate IE-witnessing event — the strict-overshoot pair (lower ratio $5/3 > 1$) — keeping $G > 1$ with exact transported values $10000/9$ and $122/5$.)*

Theorems 3.2–3.3 convert «the author chose a ledger» into «the structure forces the verdict and the asymmetry across all admissible ledgers». This is the strongest single hardening of the declared-vs-derived exposure (§6.5 OP 6.1 residue): the verdict is *ledger-invariant*, and the asymmetry is ledger-invariant up to a bounded distortion (exactly invariant under rescaling). The remaining residue is genuine derivation of $(\Phi, C, M)$ from substrate structure — untouched here.

*Distinction from FD-3.* FD-3 (formal companion §6.8) seals the *uncertainty interval* of a single declaration; Theorem 3.2 asks invariance of the *verdict across a class* of declarations. They are complementary: FD-3 bounds measurement noise around one ledger; FD-5 removes the dependence on which (admissible) ledger is used at all.

*Scope — invariance under reparameterisation, NOT under observable choice (do not over-read).* FD-5 is invariance of the verdict under any **strictly-increasing reparameterisation of a FIXED declared observable** $(\Phi, C)$ — it is *scale-invariance within a declared observable*. It is **not** invariance under **choosing a different physical observable** as the lower burden. That stronger, distinct question is settled in the **opposite** direction: the cross-observable ledger-family stress (deployment node `ledger_family_harness.py`) shows the lower-threshold IE proxy is **NOT observable-free** — under a fixed reference and per-observable thresholding, genuinely different observables (length / divergence / coherence-loss / connectivity-loss / entropy, rank-incomparable — related by no strictly-increasing reparameterisation, the FD-5 kind) can give different verdicts. So **ledger-invariance must be read as scale-invariance within a declared observable, not invariance under observable choice**; the choice of *which* physical quantity is sealed as the burden is itself a declaration whose adequacy is a deployment-side discipline, not a consequence of FD-5.

---

## 4. FD-2 — Portability across epistemics and model change

The formal companion controls two independent axes: the *vertical* axis (invariance under the epistemic-localisation datum $\ell_i$, via factorisation through $E$, Theorems 4 / 8) and the *horizontal* axis (invariance under a model-change / coarse-graining square, via Beck–Chevalley exactness, Proposition 12.1d). Proposition 12.1c shows the two are independent. Here we join them into a single portability statement for the class of effect functors whose output is an admissibility predicate built by cross-layer pullback.

**Definition 4.1 (admissibility-built effect functor).** A cross-layer effect functor $\mathcal{F}$ is *admissibility-built* if it factors through $E$ as $\mathcal{F} = \mathcal{F}_0 \circ E$ (Theorem 4) and $\mathcal{F}_0$'s value on $(\mathfrak{S}, \mathfrak{S}_i, \nu)$ is the $\nu^\sharp$-pullback predicate $\nu^\sharp(P)$ of a declared upper admissibility predicate $P$. (The point-mass effect functor $\mathcal{F}^{\mathrm{phys}}$ of formal companion §10 is admissibility-built: its lower admissible interior is the sublevel pullback $K_i = \nu^\sharp(\{V \le V_\star\})$.)

**Theorem 4.2 (portability).** Let $\mathcal{F} = \mathcal{F}_0 \circ E$ be admissibility-built, and let a $\mathsf{NestedSub}$-morphism square (model change $f = (f_S, f_i)$) be Beck–Chevalley-exact (Proposition 12.1d: the comparison map to the trajectory-level pullback is surjective). Then the predicted lower admissibility is *portable*: transporting $\mathcal{F}_0$'s value across the square equals computing it on the transported pair,
$$ \exists_{f_i}\bigl(\nu^\sharp P\bigr) = \nu'^\sharp\bigl(\exists_{f_S} P\bigr), $$
and, combined with the $\ell_i$-invariance from $\mathcal{F} = \mathcal{F}_0 \circ E$, the prediction is invariant under *both* a change of epistemic localisation (vertical) and the model change (horizontal).

*Proof.* The vertical invariance is Theorem 4 ($\mathcal{F}$ does not see $\ell_i$). For the horizontal part, BC-exactness means both defects vanish for every upper predicate (Definition 12.1a), in particular $\Delta^{+}_{\mathrm{BC}}(P) = \nu'^\sharp(\exists_{f_S} P) \setminus \exists_{f_i}(\nu^\sharp P) = \varnothing$ and the reverse lax inclusion (Proposition 12.1a) give the displayed equality; by Proposition 12.1d this holds precisely when the square is a weak pullback. Hence the pullback-built value transports without false-positive ($\Delta^+$) or false-negative ($\Delta^-$) drift. $\square$ *(Witnessed: FD-2 portability — defect-free transport $\Leftrightarrow$ BC-exact on the identity, toy-coarse-graining, and non-pullback-merge squares of `beck_chevalley_check.py`; portable on the first two, not on the third.)*

**Remark 4.3 (both hypotheses load-bearing).** Neither hypothesis is free. An *arbitrary* effect functor need not factor through $E$ — the tag-probe $\mathcal{F}^{(e)}$ of Proposition 8.10 is a negative witness; for it, portability fails on the vertical axis. And a *BC-defective* square breaks the horizontal transport: the non-pullback merge has $\Delta^{+}_{\mathrm{BC}}, \Delta^{-}_{\mathrm{BC}} \ne \varnothing$, so the pullback predicate acquires a false allowance or loses a certification under transport. Portability is exactly the conjunction *admissibility-built $\wedge$ BC-exact*; this is the engineering reading of the two-axis independence of Proposition 12.1c — a single scalar audit cannot certify a cross-layer transfer.

*Scope.* The statement is at the trajectory-universe (powerset) level of Proposition 12.1d; the general fiber-lattice version, and the portability of non-admissibility-built effect functors, remain open (the latter would require the still-open OP 6.2.X construction beyond the point-mass class).

---

## 5. Honest scope and residue

- **Class.** All results are finite-state / trajectory-universe (powerset) statements. FD-1's margin is defined on the bounded admissible path universe the harness enumerates (the full finite-edge-path set is infinite when the skeleton has zero-burden self-loops; the IE-witness value is attained at bounded length under first-crossing); the continuous-domain margin is open. FD-5 (iii)'s bounded-distortion bound is for origin-fixing bi-Lipschitz $\varphi$; survival (ii) holds for any strictly-increasing $\varphi$. FD-2 is at the Proposition 12.1d powerset level and for the admissibility-built class.
- **Declared, not derived.** FD-5 shows the verdict and asymmetry are *invariant across admissible ledgers*; it does **not** derive $(\Phi, C, M)$ from substrate structure. That derivation remains the formal companion's open residue (§6.5).
- **Not a physical law.** Ledger-invariance is a structural robustness property, not an empirical one. The deployment taxonomy (formal companion §6.7) is unchanged; the walker-and-swarm pair stays at the *Illustration* level. The natural continuation toward a deployment-grade, eventually limited-physical statement is: this invariance layer $\to$ a sealed physical measurement protocol $\to$ a deployment witness — none attempted here.
- **Relation to §6.8.** This note delivers FD-1, FD-2, FD-5 within the stated class; FD-3 and FD-4 remain named directions in the formal companion.

---

## 5-bis. Finite reduction: the bounded harness is a certificate

The harness enumerates admissible paths only up to a length bound (`max_len`), whereas the formal admissible universe $\mathrm{Adm}_{S_i}$ is in general *infinite*: a skeleton with a self-loop or a cycle admits arbitrarily long finite edge-paths. A bounded enumeration is therefore, a priori, only a *witness on truncated paths*, not a certificate for the whole class. This section proves that for the declared finite-state class the bounded enumeration is in fact *complete* for the path-enumerated Independent-Exhaustion / margin / cost-projection properties — so the harness pass certifies the full class, not merely the truncation. This is the strongest answer to the «you verified a bounded toy, not the class» objection.

**Definition 5-bis.1 (reduction class).** A lower substrate $\mathfrak{S}_i$ is in the *reduction class* iff (i) every zero-burden admissible edge is a self-loop $(a, a)$, and (ii) the positive-burden admissible edges form an acyclic subgraph (in particular, no positive self-loop); and (iii) the nesting $\nu$ carries the budget structure across the layer — every zero-burden lower self-loop $(a, a)$ maps to a *declared zero-burden upper self-loop* $(\nu a, \nu a) \in E_S$ with $\varphi_S(\nu a, \nu a) = 0$. Write $b_{\min} := \min\{\varphi_i(e) : \varphi_i(e) > 0\} > 0$, $\Sigma^{+} := \sum_{e \in E^{+}} \varphi_i(e)$, and let $\ell^{+}$ be the number of edges on the longest positive simple path. The §7.1 toy ($b_{\min} = 3$, single positive edge, $\ell^{+} = 1$), the §7.7 family (positive fan-out $\varphi_i(s_0, s_k) = 1$ plus zero-burden self-loops $(s_k, s_k)$, $\ell^{+} = 1$), the §7.7.7 M-variant, and the strict-overshoot pair are all in the reduction class (clause (iii) holds vacuously for the toy / overshoot / M-variant, which carry no zero-burden lower self-loop, and via the weight-$0$ upper self-loops $(w_k, w_k)$ for the family).

**Lemma 5-bis.2 (zero-burden self-loop irrelevance — R1).** Let $\gamma'$ be obtained from an admissible $\gamma$ by inserting or deleting a zero-burden self-loop $(a, a)$ at a visit to state $a$. Then $\Phi_{S_i}(\gamma') = \Phi_{S_i}(\gamma)$ at every aligned index, the first-crossing index and state are unchanged, and — since the nesting $\nu$ acts edgewise and, by Definition 5-bis.1 (iii), maps the lower self-loop to a declared zero-burden upper self-loop $(\nu a, \nu a)$ — $\tau_S(\nu_* \gamma') = \tau_S(\nu_* \gamma)$ (the load-bearing upper-side hypothesis: were $(\nu a, \nu a)$ positive or absent, $u$ would change or $\nu_* \gamma'$ would fail to be an edge-path). Hence the IE verdict, the margin contributions $(u, \ell)$ of Definition 2.1, and the cost projections $\Phi^{\times}$ are invariant under $\gamma \mapsto \gamma'$. *Proof.* A zero-burden edge adds $0$ to every cumulative-burden value at and after its position; the visited-state sequence modulo the repeated $a$ is unchanged; $\nu_*$ maps the inserted edge to a zero-burden upper self-loop, leaving $\Phi_S(\nu_* \gamma)$ and hence $\tau_S$ fixed. $\square$

**Lemma 5-bis.3 (boundedness — R2).** On the reduction class, removing the zero-burden self-loops of any admissible $\gamma$ (Lemma 5-bis.2, value-preserving) leaves a path $\rho(\gamma)$ in the acyclic positive subgraph; $\rho(\gamma)$ is therefore *simple*, of at most $\ell^{+}$ edges, with $\Phi_{S_i}(\rho(\gamma)) = \Phi_{S_i}(\gamma) \le \Sigma^{+}$. Consequently the IE-witness set, the margin $m_{\mathrm{IE}} = \max_{\mathcal{W}} \min(u, \ell)$, and the cost projections are all attained on paths of at most $L^{*} := \ell^{+} + 1$ states (equivalently $\ell^{+}$ edges; the harness `max_len` counts edges). *Proof.* Acyclicity forbids any positive edge being repeated, so $\rho(\gamma)$ is simple of $\le \ell^{+}$ edges. The acyclicity hypothesis is *load-bearing*: a positive cycle would let $\Phi_{S_i}$ — and hence the overshoot $\ell = \Phi_{S_i} - C_{S_i}$ — grow with length, so the skeleton-computable class bound $L^{*}$ no longer certifies: $m_{\mathrm{IE}} = \max_{\mathcal{W}} \min(u, \ell)$ need not be stabilised at $L^{*}$ (the extremal witness is approached only past it). The supremum may still be *finite* — it is capped by $u$, which can shrink as the upper substrate accumulates its own burden — but it is no longer attained at $L^{*}$; when the upper is zero-burden with unbounded capacity, no finite bound suffices at all. $\square$

**Theorem 5-bis.4 (finite reduction).** For a nested pair whose lower substrate is in the reduction class, and for any length bound $L \ge L^{*}$, the enumeration over admissible paths of length $\le L$ computes the IE verdict, the margin $m_{\mathrm{IE}}$, and the XIV.1 cost projections with the *same value* as the full (infinite) admissible universe. *Proof.* By Lemma 5-bis.3 each property is attained on a path of $\le L^{*} \le L$ states; by Lemma 5-bis.2 any longer admissible path is value-equivalent to its $\le L^{*}$ reduction. The bounded enumeration therefore neither misses an extremal witness nor introduces a new value. $\square$

**Corollary 5-bis.5 (the harness is a certificate, not a witness).** For the §7.1 toy and the §7.7 family, $\ell^{+} = 1$ edge (so $L^{*} = 2$ states); the harness's Independent-Exhaustion, $m_{\mathrm{IE}}$, and statics checks at `max_len = 2` edges (a fortiori $\ge \ell^{+}$) therefore *certify* those properties for the full class, closing the gap between «verified on a bounded universe» and «verified for the class».

*Scope.* Theorem 5-bis.4 covers the path-enumerated IE / margin / cost-projection properties only. The cross-layer adjoint triple (companion Theorem 11) is a Galois connection holding for all predicates analytically, and the X+M law identity (companion Theorem 5(ii)) is an algebraic identity holding on every event; neither relies on path-length bounding, so Theorem 5-bis.4 is not needed for them. The continuous-state and general-fiber-lattice analogues remain open.

**Remark 5-bis.6 (witnessed).** `robustness_harness.py` (proposition «finite-reduction») witnesses: $m_{\mathrm{IE}}$ is stable for `max_len` $\ge 2$ on the toy, the family ($n = 3, 10$), and the overshoot pair — the family stability also exhibits Lemma 5-bis.2, since the zero-burden self-loop extensions $(s_k, s_k)$ are valid same-value IE witnesses; and that the acyclicity hypothesis is load-bearing — a positive lower 2-cycle (out of class) makes $m_{\mathrm{IE}}$ *fail to stabilise* at the class bound: the margin keeps changing past $L^{*}$ (it is $0 < 2 < 4$ at bounds $3, 5, 7$); here it eventually saturates — capped by the shrinking upper budget, not unbounded — but the certifying bound is no longer $L^{*}$, so bounded enumeration certifies only inside the reduction class.

---

## 6. Verification harness

`robustness-companion/harness/robustness_harness.py` (standard library only, deterministic, $< 1$ s; uses `check()` — an unconditional raise — so it survives `python -O`; imports the base machinery from the bundle's `harness/`). It verifies six witnesses:

- **FD-1 margin** — $m_{\mathrm{IE}} = 0$ on the §7.1 toy, the §7.7 family ($n = 2, 3, 10, 100$), and the §7.7.7 M-variant; $m_{\mathrm{IE}} = 2$ on the strict-overshoot toy (Proposition 2.2).
- **FD-1 stability** — on the overshoot pair ($m = 2$), perturbing $C_{\mathrm{s}}$ by $\delta < 2$ preserves the verdict and shrinks the margin by exactly $\delta$; $\delta = 2$ reaches the boundary; $\delta > 2$ loses IE (Theorem 2.3).
- **FD-5 invariance** — the verdict is constant under $\{\mathrm{id}, 2x, x/3, x^2, 3x+1\}$ on the robust and boundary pairs (Theorem 3.2).
- **FD-5 gap** — linear reparameterisation preserves the gap exactly ($G = 20$ on the toy designated event); the canonical toy event saturates ($\Phi_{S_i} = C_{S_i}$), so the strictly-increasing *nonlinear* case ($x^2$, $3x+1$) is exercised on a non-degenerate IE-witnessing event (the strict-overshoot pair, lower ratio $5/3$), where the transported gap is pinned to its exact value ($10000/9$, $122/5$) and stays $> 1$ (Theorem 3.3).
- **FD-2 portability** — defect-free pullback transport coincides with BC-exactness on every square of `beck_chevalley_check.py` (Theorem 4.2).
- **finite-reduction (Thm R)** — $m_{\mathrm{IE}}$, the IE verdict, and the cost projections are stable above the length bound $L^*$ on the in-class objects (acyclic positive subgraph + zero-burden self-loops), so bounded enumeration is a certificate; the acyclicity hypothesis is load-bearing — a positive lower cycle (out of class) does not stabilise at $L^*$.

A `selftest()` confirms each check has teeth: $m_{\mathrm{IE}}$ separates boundary from robust, the FD-5 invariance claim fails for a non-admissible (decreasing) reparameterisation, and the FD-2 check sees both a portable and a non-portable square. None of the six is a self-confirming identity.

---

## 7. Glossary

- **IE-witness set $\mathcal{W}$** — admissible lower trajectories with $u > 0$ (upper alive) and $\ell \ge 0$ (lower exhausts); non-empty iff the pair is nested (Definition 2.1).
- **IE-robustness margin $m_{\mathrm{IE}}$** — $\max_{\mathcal{W}} \min(u, \ell)$; $> 0$ robust, $= 0$ boundary-fragile, $-\infty$ role-bound. Stability radius (Theorem 2.3): radius $m_{\mathrm{IE}}$ in the margin coordinates $(u, \ell)$; equivalently $m_{\mathrm{IE}}/2$ in the scalar declaration sup-norm. One-sided (nested cannot cross to role within the ball), defined for $m_{\mathrm{IE}} > 0$.
- **Admissible reparameterisation** — strictly-increasing $\varphi$ post-composed on the burden functional and capacity (Definition 3.1); it preserves the IE verdict (Theorem 3.2 — a *threshold-order* property). The **ledger-preserving** subclass additionally requires $\varphi(0)=0$ (so $\varphi\circ\Phi$ is itself a valid substrate burden, $\Phi$ of the zero-length trajectory staying $0$); $\varphi(x)=3x+1$ preserves the verdict but is threshold-order-only, not a substrate-ledger re-declaration. Bi-Lipschitz if $\varphi(0)=0$ and $L^{-1}x \le \varphi(x) \le Lx$.
- **Gap ratio $G$** — $\pi_i / \pi_S$ of the normalised cross-layer costs; the XIV.1 asymmetry. Linear-invariant, survival $\ge 1$, bounded distortion under bi-Lipschitz $\varphi$ (Theorem 3.3).
- **Admissibility-built effect functor** — $\mathcal{F} = \mathcal{F}_0 \circ E$ with $\mathcal{F}_0$'s value the $\nu^\sharp$-pullback of a declared upper predicate (Definition 4.1); $\mathcal{F}^{\mathrm{phys}}$ is the canonical instance.
- **Portability** — defect-free transport of an admissibility-built prediction across a model-change square; holds iff the square is BC-exact (Theorem 4.2), combined with $E$-factorisation for the epistemic axis.

---

## 8. References

- **[companion]** M. Barziankou (MxBv), *Cross-Layer Forgetful Separation: A Categorical Foundation* — the formal companion this note extends; bundled DOI 10.17605/OSF.IO/KAGMH. Source for Definitions 2.1/2.2/3.1, Theorems 3/4/8, Proposition 8.10, §7 toy/family, §9 X+M law, §10 $\mathcal{F}^{\mathrm{phys}}$, §12.1-bis Beck–Chevalley (Propositions 12.1a/12.1c/12.1d), §6.7 deployment taxonomy, §6.8 forward directions FD-1..FD-5.
- **[essay]** M. Barziankou (MxBv), *ONTOΣ XIV — Nested Substrates and the Frame-Relative Derivative* — bundled DOI 10.17605/OSF.IO/KAGMH.
- **[admissibility]** M. Barziankou (MxBv), *Domenoid of Admissibility*, DOI 10.17605/OSF.IO/3ESN4 — the fiber-lattice adjoint triple lifted by the companion's Theorem 11.
- **[nc25]** M. Barziankou (MxBv), *Navigational Cybernetics 2.5*, v2.1, DOI 10.17605/OSF.IO/NHTC5 — axiomatic anchor.

---

**Maksim Barziankou (MxBv)**
*The Urgrund Laboratory*
*Robustness Companion to ONTOΣ XIV — Cross-Layer Forgetful Separation*
*Axiomatic core: NC2.5 v2.1, DOI 10.17605/OSF.IO/NHTC5*
