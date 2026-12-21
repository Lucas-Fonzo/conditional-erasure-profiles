# Conditional erasure profiles of small stabilizer codes

[![Verify](https://github.com/Lucas-Fonzo/conditional-erasure-profiles/actions/workflows/verify.yml/badge.svg)](https://github.com/Lucas-Fonzo/conditional-erasure-profiles/actions/workflows/verify.yml)

[Technical note (PDF)](paper/technical-note.pdf) · [Computational proof](minimality.md) · [Verification results](cv-results.json)

Can two quantum codes agree on global erasure statistics and on their response to one known loss, yet differ after two known losses? **Yes.** Three binary [[8,1,3]] stabilizer codes illustrate the difference. This working draft grew out of [Henryk Soboń’s proposal for the QEC Challenge](https://github.com/unitaryfoundation/qldpc-challenge/issues/12684). Feedback on prior work and the argument is welcome.

## A small example

All three codes fail on 58 of the 70 possible four-qubit erasures. Fix two lost positions first. Six qubits remain, so there are 15 possible pairs of further losses. Each cell below counts how many of the 28 initial pairs give the indicated number of failing continuations. Locations are known and there is no intermediate recovery.

| Catalogue index | 8 failures | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 810 | 0 | 2 | 4 | 1 | 6 | 5 | 8 | 2 |
| 925 | 2 | 0 | 3 | 2 | 3 | 10 | 6 | 2 |
| 926 | 2 | 0 | 3 | 2 | 2 | 12 | 5 | 2 |

For class 926, erasing positions 1 and 5 (zero-based) leaves seven correctable pairs. Class 810 never has more than six. The distribution also distinguishes 925 from 926, despite identical extremes. No hardware noise model is assumed.

## Reproduce

Use Python 3.10+ with assertions enabled. No third-party packages are required. From the repository root, run the offline tests first.

~~~sh
python -m unittest discover -s tests -v
~~~

For the full catalogue check, run these commands in order. Only the first requires network access. It uses the Python standard library and verifies SHA-256 hashes.

~~~sh
python fetch_cv.py
python audit_cv.py
git diff --exit-code -- cv-results.json
python verify_cv.py
~~~

The audit checks 2,970 representatives and regenerates the committed results. The final script uses direct Pauli enumeration on 22 shorter distance-three representatives and the three examples. It checks the explicit maps from the original A8 and B8 generators to classes 926 and 810. The standalone script reproduce.py also contains a separate 10-qubit CSS example.

## Scope and provenance

The minimum length of eight is relative to the [Cross and Vandeth classification](https://arxiv.org/abs/2501.17447) for binary stabilizer codes encoding one qubit at distance exactly three, with the comparisons defined in the note. The [Qiskit-QEC catalogue](https://github.com/qiskit-community/qiskit-qec/tree/0dff1fd32da4a9a0e3c6cff8a0d00bb0445c6e25/src/qiskit_qec/codes/codebase/data/base/base_data) supplies the representatives. Indices are within each (n, k) group. Catalogue files are downloaded separately.

OpenAI Codex assisted extensively with the search, derivations, software, verification and writing. The two calculation methods were developed within the same collaboration. Independent review is pending. No claim of historical priority is made.
