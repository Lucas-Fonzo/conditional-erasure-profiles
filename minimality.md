# Minimal separation of conditional pair-erasure profiles for binary [[n,1,3]] stabilizer codes

Computational proof relative to the classification of [Cross and Vandeth](https://arxiv.org/abs/2501.17447), sections 3, 8 and appendix D. The results here are our calculations. The classification supplies the representatives.

## Statement

Let S be the phase-free stabilizer and V(E) the binary Pauli space restricted to E. Define

    j(E) = dim(S^perp intersect V(E)) - dim(S intersect V(E)).

Here perpendicular means symplectic orthogonality. Zero is exactly the correctable case. Let G be the sequence, by weight w, of histograms of j(E) over all w-subsets. For each correctable b-subset B, let h(B) count the values 0, 1, 2 of j(B union P) over all unordered pairs P outside B. Let H_b be the multiset of these triples as B varies. Let R_b replace each triple by the sum of its last two components. There is no intermediate recovery. H_1 is a multiset, not a labeled assignment.

**Proposition.** Among binary stabilizer codes encoding one qubit with distance exactly three, the smallest length allowing equal G and H_1 but unequal R_2 is eight. This remains true if the stabilizer weight enumerators must also agree. In fact three classes realize this separation pairwise. The statement concerns position-independent comparisons of the stated summaries. It makes no claim for different k, d, codes outside this family, or the stronger zero-failure property.

## Proof

1. Local Clifford operations and permutations preserve commutation and map supports by the same permutation. They preserve G, H_b, R_b and the stabilizer weight enumerator. Thus one representative per class suffices. Stabilizer signs do not affect these quantities.
2. Put s(E) = log2 of the number of stabilizers supported within E. The projection of S onto E has dimension n-1-s(complement E). Nondegeneracy of the symplectic form on V(E) gives

       j(E) = 2|E| - (n-1) + s(complement E) - s(E).

   Hence j(E)+j(complement E)=2. If n is at most four, both sides of some partition have size at most two and are correctable by distance three, a contradiction.
3. For each n from 5 to 8, audit_cv.py enumerates the full stabilizer group of every k=1 representative, checks commutation, rank, weights and distance, and evaluates the formula for every subset. It partitions distance-three rows by (G,H_1) without using stabilizer weights as a filter.

| n | All k=1 classes | Distance three | Distinct (G,H_1) |
|---|---:|---:|---:|
| 5 | 36 | 1 | 1 |
| 6 | 115 | 2 | 2 |
| 7 | 448 | 19 | 18 |
| 8 | 2371 | 178 | 163 |

At seven the sole repeated key belongs to indices 20 and 155. In both cases H_2 contains (1,0,9) ten times, (4,0,6) ten times and (10,0,0) once. Their H_3 also agree, with 25 copies of (0,0,6). This excludes all smaller lengths, even without requiring equal stabilizer weights.

4. At eight, indices 810, 925 and 926 share stabilizer weight counts (1,0,0,2,8,28,44,34,11). Their G from w=0 through 8 is

       (1,0,0) (8,0,0) (28,0,0) (46,10,0) (12,46,12)
       (0,10,46) (0,0,28) (0,0,8) (0,0,1).

   H_1 consists of (21-t,t,0) for t in [1,2,2,4,4,5,5,7]. Each initial pair leaves 15 further pairs. The table gives multiplicities in R_2.

| Index | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 810 (B8) | 0 | 2 | 4 | 1 | 6 | 5 | 8 | 2 |
| 925 | 2 | 0 | 3 | 2 | 3 | 10 | 6 | 2 |
| 926 (A8) | 2 | 0 | 3 | 2 | 2 | 12 | 5 | 2 |

Each row sums to 28 and its weighted sum is 348 = 6 times 58 failing four-sets. All three rows differ. This supplies the upper bound and completes the computational proof.

## Evidence and reproduction

The [Qiskit-QEC data snapshot](https://github.com/qiskit-community/qiskit-qec/tree/0dff1fd32da4a9a0e3c6cff8a0d00bb0445c6e25/src/qiskit_qec/codes/codebase/data/base/base_data) uses the index within (n,k), not within a distance filter. For the original generators in reproduce.py, cv-results.json records the destination of each zero-based source qubit and the images of I,X,Z,Y in that order. Each permutation of X,Z,Y is realizable by a single-qubit Clifford up to signs. The verifier checks exact equality of the resulting phase-free groups of 128 elements.

Use Python 3.10+ without optimization. From the repository root run

    python fetch_cv.py
    python audit_cv.py
    python verify_cv.py

The first step downloads only the four pinned JSON files. An existing cv-results.json allows running verify_cv.py directly after download. The audit recomputes it. The separate verifier counts commuting Paulis directly for all 22 shorter distance-three representatives and the three at eight. It also verifies the two explicit maps. The audit checks the mass identity using published automorphism orders for every length

    sum_S 6^n n! / |Aut(S)| = product_{i=2..n}(4^i-1) / product_{i=1..n-1}(2^i-1).

This consistency check does not independently establish the classification or recompute automorphism groups. The proof relies on the published catalogue's completeness. It is an executable finite check, not a proof-assistant formalization or a claim of novelty.
