# Errata to the XIV formal and robustness companions

## Scope and limits

These repository corrections concern Definitions 11.1–11.4′, Theorem 10 and Proposition 12.1d of *Cross-Layer Forgetful Separation: A Categorical Foundation*, and Theorem 5-bis.4 of its robustness companion, in the XIV bundle, DOI [10.17605/OSF.IO/KAGMH](https://doi.org/10.17605/OSF.IO/KAGMH).

L1. The deposited scientific files are preserved. These corrections qualify their corresponding summaries in the introduction, essay, claim registers and glossary, and the imports in XV §1.3 and Theorem 4.

L2. Independent Exhaustion and the finite nestability construction do not acquire a recurrence or witness-preservation premise. The additional finite-reduction condition concerns admissibility under loop deletion; BC exactness is indexed by one declared trajectory universe.

L3. No physical Regime W event, equality of all its monitor inputs, or identity-loss interpretation is established here. Each requires its own declared realisation and evidence.

## Definitions 11.1–11.3: supply the witness data

A bare Sub object contains dynamics, admissibility, burden and capacity. It does not select a recurrent carrier, a spin form, a cohomology class or carrier maps. The finite acyclic lower substrate in §7.1 already supplies an IE witness without recurrent identity. Measurable substrate maps also need not restrict to smooth carrier maps, and smoothness alone does not imply preservation of a selected class. Consequently Definition 11.3 does not define the asserted functor on all of NestedSub_nested.

Use explicitly decorated data instead. Let C = NestedSub_nested. The product category C × TopWit supplies a minimal comparison category: an object is (A, M, a), with A in C and a selected TopWit object (M, a); an arrow is (f, φ), with f a C-arrow and φ a carrier map satisfying φ* a′ = a. Identities and composition are componentwise. The two projections forget either the witness data or the nested pair. The witness projection is a functor because (ψ ∘ φ)* a″ = φ*(ψ* a″) = a.

This construction makes no automatic physical association between A and (M, a). Such an association requires the graph or de Rham realisation data of Definition 11.1. If φ is intended to be induced by the lower component of f, that compatibility must also be supplied and checked; restricting to compatible data requires closure under identities and composition. No canonical lift of every C-object or arrow is asserted.

A witness-destroying event is an underlying carrier comparison, not a class-preserving TopWit arrow. In particular, for τ: S¹ × R → R, the source class [dθ] is nonzero but τ*0 = 0. Thus τ*0 ≠ [dθ], and the folding map used in Theorem 10 is not the TopWit morphism claimed in the parenthesis of Definition 11.2. XV Definition 4.1 already separates class-exact transport from witness-annihilating carrier maps; its zero-pullback calculation remains available.

## Theorem 10: indistinguishability and the normal verdict

Definition 11.4′ does not specify how a Set-valued functor produces a decision. Even after a decision interpretation is supplied, the constant ALARM monitor factors through every observation channel and never reports NORMAL. Therefore the conclusion that every magnitude-only monitor reports normal operation on some Regime W object is not valid as stated.

Fix a declared observation map O on event configurations or traces, including every input and history available to the monitor. Fix a decision map g into an output set Z and a subset N of outputs called normal. For m = g ∘ O:

    O(x_pre) = O(x_post)  implies  m(x_pre) = m(x_post).

A normal post-event verdict follows if, in addition, m(x_pre) belongs to N. Equality of outputs alone does not choose their value. Nor does passing the separate budget and HF conditions imply equality of the complete observation data.

The finite verification criterion is already supplied by *The Double Fibre of Verification*, v1.1, DOI [10.17605/OSF.IO/Z9E5N](https://doi.org/10.17605/OSF.IO/Z9E5N), §2, Theorem 3.2 and Corollary 3.3. In that declared class, worlds are compatible triples (D, h, α), the visible channel is V = (D, O_D(h)), and the target Q must be fixed before comparison. Two compatible worlds with identical V and different Q refute exact V-confined verification of Q. For a binary target, Proposition 3.4 assigns the sound verdict “?” on a mixed fibre. This does not mean the physical world is indeterminate, and it does not itself specify an enforcement policy.

For the witness question, Q may be the declared indicator of a nonzero selected witness class. Applying the finite result requires the common skeleton, compatible histories/selectors, target and complete visible channel just named. It cannot silently discard a visible coordinate or treat incompatible configurations as a witness pair. The folding example alone does not establish these conditions or the full Regime W conjunction.

## Existing spin example and its precise reach

*Two Channels, Three Readouts: A Typing Refinement of Structural Spin*, DOI [10.17605/OSF.IO/69FE2](https://doi.org/10.17605/OSF.IO/69FE2), §4, gives an amplitude-only collision on the flat torus with fixed loop γ(t) = (t, π/4). The carriers ω₁ = dx and ω₀ = √2 cos(y) dx both have A_γ(ω) = 2π, while their harmonic components are η₁ = dx and η₀ = 0. Thus the same amplitude readout occurs with a nonzero and a zero topological class.

This is a concrete separation for the declared carrier-amplitude channel. It is not equality of A_γ(η), pointwise |η|, or every input of XIV Definition 11.4′. The same work's §5 requires an explicit bridge and calibration before identifying a structural channel or scalar readout with a dynamic residual or cost. It supplies the typed separation used here, without upgrading the collision to physical Regime W or identity death.

## Proposition 12.1d: use one trajectory universe

Definition 12.1a quantifies over subsets of the full trajectory set, whereas Proposition 12.1d builds its comparison from fixed admissible subsets. These are different set-level statements. For the full-trajectory version, use T_i = Traj(D_i), T = Traj(D), T_i' = Traj(D_i') and T' = Traj(D') throughout. Define

    Pi = {(t,y) in T x T_i' : f_S(t) = nu'(y)},
    phi : T_i -> Pi,  x |-> (nu(x), f_i(x)).

All images, preimages and universal images use these same corner sets, and P ranges over subsets of T. The square is BC-exact if and only if phi is onto: surjectivity lifts each pair needed for the existential equality; a missed pair (t,y) gives a nonempty defect at P = {t}. The universal equality has the same obstruction, by taking P to include the image of the f_i-fibre over y while omitting t.

A separate version may use the four fixed Adm sets instead, since the maps preserve admissibility. Then P and all four operations must also be restricted to those sets. Exactness in that version does not establish exactness on the full trajectory sets.

For example, take discrete skeletons with singleton trajectories, S_i={a}, S={x,y}, S_i'={p}, S'={m}, nu(a)=x, nu'(p)=m, f_i(a)=p and f_S(x)=f_S(y)=m. Set every burden to zero and every capacity to one. Both nestings are injective and the square commutes. With Adm_S={(x)} and all other singleton paths admitted, the comparison on Adm is onto. On the full trajectory sets, P={(y)} produces a false-positive defect {(p)}. This is why the universes cannot be mixed.

The original code library also contains general commuting-set controls whose nu or nu' is noninjective. They establish the set-level calculation, but do not instantiate NestedSub. When nu is injective, phi is injective: equality of its first component already forces equality of its source trajectory. Thus a surjective comparison is bijective on these trajectory sets. A weak-but-not-strict set pullback is not an in-class NestedSub witness. This does not assert the universal property of a pullback in the full category with budgets.

The discrete example above with every singleton admitted is a genuine monic BC-defective square; its comparison misses ((y),(p)). The identity square is an exact control. The executable library now separates such monic discrete instances from general commuting-set controls and the general random sweep. The common fibre-lattice extension remains outside these powerset results.

## Robustness companion, Theorem 5-bis.4: admissible finite reduction

The edge conditions of Definition 5-bis.1 do not ensure that erasing zero-burden self-loops preserves admissibility. Domenoid pre-safety is one-sided window, shift and decomposition closure; erasing an interior wait is not a window operation.

For a counterexample, take a->b->c with edge burdens 1 and 1 and a zero-burden loop at b. Let lower capacity be 2 and lower Adm consist exactly of the nonempty contiguous windows of (a,b,b,b,c). Let the upper substrate have the same skeleton, all paths admitted, zero burdens, capacity 10 and identity nesting. Every original reduction edge condition holds, and lower Adm is pre-safe. Its exhausted path has four edges, but the positive DAG has longest path two edges. The reduced path (a,b,c) is not admitted. Bounded enumeration at two or three edges finds no IE; at four it finds margin zero.

A sufficient corrected class uses finite edge-weighted substrates with cumulative burdens equal to sums of nonnegative edge weights on both layers, the original positive-DAG and zero-loop-image conditions, and

    rho(Adm_i) subseteq Adm_i,

where rho erases all zero-burden lower self-loops. Stay-in-K admissibility has this property. An explicit finite admissible set must be checked for it; arbitrary pre-safety does not imply it.

Under these premises rho(gamma) is admitted, its image is admitted by the nesting map, and both cumulative burdens and capacities are unchanged. Its positive edges form a simple DAG path of at most ell_plus edges. Every admissible finite-path contribution therefore has a representative within that bound, so bounded IE and margin values agree with the full finite-path universe. The same applies to component cost readings formed from those preserved burdens and capacities; an additional maintenance functional needs its own invariance condition. A bound counts ell_plus edges, or ell_plus+1 states. This argument does not certify infinite continuability.

Lemma 5-bis.2's burden equality applies to well-formed paths; preservation of an admissible witness additionally requires both paths to be admitted. Deletion closure does not require arbitrary insertion closure. First-crossing states agree after aligning indices through erased waits; the original step number need not agree.

The fixed-horizon margin definition remains a maximum over its declared finite universe. Its whole-trajectory overshoot need not occur at the earliest crossing. A positive endpoint margin under a legitimate budget perturbation retains some first crossing along that admitted finite path, because prefixes are admitted and upper burden is monotone. It does not promise to retain the old crossing time. Theorem 5-bis.4's extension beyond a fixed horizon is subject to the corrected reduction premises above.
