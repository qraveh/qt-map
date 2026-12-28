---
id: enc_spincat
name: Spin-cat encoding (one atom's large-spin manifold)
layer: "2 Encoding"
status: emerging
since: 2025
one_line: "A logical qubit in the two extreme projections of one atom's large spin — |∓5/2⟩ along x in the J = 5/2 D₅/₂ level of ⁴⁰Ca⁺ — so that a dephasing error lands on an inner shell of the same atom, where it can be corrected (up to J_z²) or detected (up to J_z⁴) without a second qubit."
verdict: "Three experiments since 2025, two of them from one group: correction inside one ⁴⁰Ca⁺ ion beat the unencoded qubit by up to 2.17(16)× in 2025, and a full gate set with a two-ion entangling gate reached 1.9(1.3)×10⁻⁵ conditioned on no erasure in Nov 2026 — but 6.3% of trials are flagged per gate, and correction, as opposed to detection, is not past break-even under the native noise. Confirmed if a corrected logical gate beats the unencoded one without injected noise, or an outer erasure code runs over spin-cat ions; demoted if the erasure rate per gate is still above the outer codes' thresholds at end-2028."
updated: 2026-12-14
---

D₅/₂ = the metastable 3D₅/₂ level of ⁴⁰Ca⁺ (J = 5/2, six sublevels); J_x, J_z = projections of the angular momentum; |m⟩_X = the eigenstate of J_x with projection m; break-even = the error or lifetime of the best unencoded qubit in the same device; Λ = the factor by which correction improves on a stated reference; SSB = symmetric stabilizer benchmarking; RF = radio frequency; QCCD = quantum charge-coupled device; T = the non-Clifford π/8 gate.

## Identity & lineage

A spin-cat encoding stores one logical qubit in a single atom whose spin has more than two levels. The two codewords are the extreme projections of that spin on one axis. An error of the dominant kind — dephasing, a small rotation about the field axis — moves the state one step onto an inner shell of the spin, not onto the other codeword, so the atom itself carries the syndrome. In the trapped-ion experiments the spin is the electronic J = 5/2 manifold of the metastable D₅/₂ level of ⁴⁰Ca⁺, six levels; the codewords are |0⟩ = |−5/2⟩_X and |1⟩ = |+5/2⟩_X, and "errors up to Ĵz² can be corrected and errors up to Ĵz⁴ can be detected" [P][1065].

The idea came from theory. Gross showed how to encode a qubit in a large spin so that the Clifford operations are spatial rotations and a universal set needs Hamiltonians at most quadratic in the angular momentum [S][1066]; Omanakuttan et al. turned it into a fault-tolerant scheme on qudits in the nuclear spin of ⁸⁷Sr [S][1067]. Experiments followed from 2025. One ⁴⁰Ca⁺ ion corrected its own dephasing errors, "reducing errors by a factor of up to 2.2 and extending the qubit's useful lifetime by up to 1.5 times compared to an unencoded qubit" [P][396]. The same MIT and MIT Lincoln Laboratory group then added a complete gate set with an entangling gate between two such ions (Nov 2026) [P][1065]. In neutral ¹⁷³Yb, whose nuclear spin is also 5/2, the stretched states |∓5/2⟩ carry single-qubit gates with a measured noise bias, without correction [P][1068].

What it is not. It is not the cat code of an oscillator (`enc_cat`), whose cat states live in a bosonic mode and whose bias comes from two-photon dissipation. It is not the metastable erasure encoding (`enc_omg`): that encoding uses a metastable level so that decay out of the qubit is detected; this one uses the six sublevels of such a level to hold a code. A four-level code of a different, binomial type in the same D₅/₂ level, corrected with a second ion for cooling, is a sibling result and is counted here as evidence for multi-level codes in one ion, not as a spin-cat [P][1017].

Attributes (technology graph): carrier affinity 0.0 — natural (atomic levels). Characteristic time: none of its own; the gates are the gate layer's. Readout: the carrier's. Mobility: none. Error structure: erasure (errors detected on the inner shells) and stochastic Pauli residuals. Manufacturing: none of its own.

## Physics & limits

The code's strength is a distance in angular momentum: the codewords differ by five units of J_x, so "if an error process that is first order in Ĵz … leads to raw Bell infidelity p ≪ 1, the error probability is reduced to p³ by ideal correction and p⁵ by detection" [P][1065].

Three limits follow from the same physics. The host level decays: the D₅/₂ states of ⁴⁰Ca⁺ have a lifetime of 1.2 s [P][396], a floor that no code inside the level removes. Protection holds only while the operations commute with J_z: the entangling gate does — a force proportional to J_z on each ion — so errors during it stay correctable, but "an error that occurs partway through a single-qubit gate is not in general correctable" [P][1065]; the authors count the gate set as tolerant "between single-qubit gates and throughout entangling gates", which covers most of a processor's operating time. And correction needs the entropy taken out: "active recovery requires a coolant ion to remove the entropy deposited in the motion", whereas "detection alone requires no additional ions" [P][1065].

## Engineering state of the art

Best demonstrated as of 14 Dec 2026: a logical entangling gate between two ⁴⁰Ca⁺ spin-cat qubits with an error of 1.9(1.3)×10⁻⁵ per gate conditioned on no detected erasure (one-sided 95% bound 4×10⁻⁵), 99.97(2)% of gate errors flagged as erasures at the price of 6.3(2)% of trials flagged per gate; detection-only single-qubit Cliffords at 1.5(3)×10⁻⁵ undetected error; a logical T gate [P][1065]. Typical at scale: none — one or two ions.

**Records timeline**

| Year | Figure | Who | Tag+key |
|---|---|---|---|
| 2021 | A qubit in a large spin: Clifford gates as rotations, a universal set from at most quadratic Hamiltonians (theory) | Gross | [S][1066] |
| 2024 | Fault-tolerant computation with large spin-cat codes on the ⁸⁷Sr nuclear spin (theory) | Omanakuttan et al. | [S][1067] |
| 2025 | Spin-cat in the D₅/₂ level of one ⁴⁰Ca⁺ ion, autonomous correction: error up to 2.17(16)× lower and useful lifetime up to 1.53(7)× longer than the unencoded ground-state qubit | MIT / MIT Lincoln Laboratory | [P][396] |
| 2025 | Four-level binomial-type code in the same level, autonomous correction with a cooling ion: Λ = 2.3 ± 1.4 under normal conditions, 12.9 ± 2.6 under injected noise | USTC | [P][1017] |
| 2026 | Neutral ¹⁷³Yb spin-cat in tweezers: single-qubit Clifford fidelity 0.961, noise bias 18 (+132/−11), T₂* 94(10) ms; no correction, no two-qubit gate | Kyoto University | [P][1068] |
| 2026 | Error-tolerant gate set on two ⁴⁰Ca⁺ ions: entangling-gate error 1.9(1.3)×10⁻⁵ conditioned on no erasure, 6.3% of trials flagged per gate | MIT / MIT Lincoln Laboratory / University of Oregon | [P][1065] |

Years are of publication, or of the first version for a preprint.

Dominant error term: the erasure rate itself — "about 6.3% per entangling gate, which is larger than many of those thresholds and must be reduced. It is dominated by light-shift errors" [P][1065].

## Manufacturing, materials & supply chain

Nothing is manufactured for this technology itself. It runs on the trap, lasers and RF drives of the ion carrier (`ion`, `fab_trap`): the MIT experiments use "a cryogenic surface-electrode ion trap", RF fields near 11.4 MHz in S₁/₂ and 6.8 MHz in D₅/₂, and two free-space Raman beams "detuned several THz from the D5/2 ↔ P3/2 electric dipole transition" [P][1065]. The supply-chain statement is that of its host.

## Control, readout & I/O burden

The control burden grows from two levels to six. Single-qubit logical operations use "arbitrary SU(6) control of the D5/2 manifold": RF fields perform SU(2) rotations, and a tensor light shift adds a non-SU(2) J_z² rotation, which together give the Clifford gates and the T gate [P][1065]. The entangling gate is a spin-dependent force from two far-detuned Raman beams, applied as two loops separated by a J_y spin-echo pulse. Detection reads which shell the ion is on and flags the trial; correction adds a recovery step and, for active recovery, a coolant ion — and "at the noise levels of our apparatus the recovery step adds more error than it removes" [P][1065]. Readout is the carrier's; the 2025 experiment prepared each of the six cardinal logical states "with fidelities ≥ 0.996" [P][396].

## Role in the stack

Layer 2, not layer 7: the code lives inside one carrier, as the cat code lives inside one oscillator. An outer code over many such ions is layer 7's business, and the authors propose it — "an error-detected logical quantum charge-coupled device (QCCD) architecture … where the resulting erasures can be corrected efficiently by an outer code such as an erasure-optimized surface code" [P][1065].

Architectures: an alternate encoding on the QCCD ion architecture (`ion_qccd`) and the ion-chain architecture (`ion_chain`), beside the hyperfine, Zeeman and metastable encodings. It **requires** the ion carrier (`ion`) and an entangling gate driven by a spin-dependent force (`g_ms`), which commutes with J_z and so keeps errors correctable. No machine of the register runs it. Its 2025 recovery was autonomous — "a scheme for autonomous error correction … that does not require mid-circuit measurements of an ancilla" [P][396] — which is the decoder-layer technology `dec_auton`.

Boundaries. The metastable encoding (`enc_omg`) keeps the use of a metastable level to flag decay; the oscillator cat stays with `enc_cat`. The neutral-atom version in ¹⁷³Yb is watched under this record and is not placed on an atom architecture until it shows a correction or a two-qubit gate [P][1068].

## Evidence — how the numbers were measured

Every 10⁻⁵ figure is conditional. The entangling-gate error comes from symmetric stabilizer benchmarking "conditioned on not detecting an erasure", in agreement with "an independently calibrated error budget of 2.3(2) × 10⁻⁵"; with single-qubit errors included, subspace-leakage benchmarking gives 0.84(10)×10⁻⁴ per gate [P][1065]. Each such number is to be read with its discard rate, 6.3% of trials per gate.

The 2025 gains are against the unencoded qubit of the same ion — the two-level qubit in the S₁/₂ ground level — and the useful-lifetime gain of 1.53(7) is the best point of a curve, reached at ε = 0.030(5) [P][396]. The gains of correction in 2026 are under injected noise: "at an introduced error of σ = 0.125 rad per Clifford, recovery increases the logical fidelity after 15 Cliffords from 74(1)% to 88(1)%" [P][1065]. The USTC factor under normal conditions, 2.3 ± 1.4, has an uncertainty of more than half its value [P][1017]; the neutral-atom bias of 18 has a confidence interval from 7 to 150 [P][1068]. All four experimental works are preprints as read.

## Actors & economics

**Who.**

| Organisation | Role | Country | What they do with it | Evidence |
|---|---|---|---|---|
| MIT / MIT Lincoln Laboratory | research | US | Spin-cat in one ⁴⁰Ca⁺ ion: autonomous correction (2025), error-tolerant gate set with a two-ion entangling gate (2026) | [P][396][P][1065] |
| University of Oregon | research | US | Co-author of the 2026 gate set | [P][1065] |
| USTC | research | CN | Four-level code in ⁴⁰Ca⁺ D₅/₂ with a cooling ion | [P][1017] |
| Kyoto University | research | JP | Neutral ¹⁷³Yb spin-cat with biased noise in a tweezer array | [P][1068] |

**Money.** No dated money is attached to the spin-cat encoding.

**Market & supply chain.** No product uses it, and no company was found pursuing single-ion spin-cat qubits (one search, 14 Dec 2026).

**IP & standards.** No patent search was made for this record. No standard.

**Roadmaps & track record.** No roadmap of record names the encoding.

**Strategic reading.** The encoding moves the first layer of error correction into the atom. If the erasure rate per gate falls well below the outer codes' erasure thresholds while the undetected residual stays near 10⁻⁵, an ion processor could run an erasure-adapted outer code over ions that each hold a logical qubit; if it does not, the six-level control remains a cost without a return.

## Outlook & open questions

Confirm within 12–24 months if any of three triggers is met: a corrected — not only detected — logical gate past break-even without injected noise; an erasure rate per entangling gate below the thresholds of erasure-adapted outer codes (6.3% now); an outer code over spin-cat ions in hardware. Demote if none is met by end-2028. Best case by 2029: an error-detected logical QCCD whose ions each carry a logical qubit with undetected errors near 10⁻⁵ per gate; worst case: a laboratory demonstration of distance in angular momentum.

Open questions: (1) can the light-shift errors that dominate the erasure rate be cut without losing the 10⁻⁵ residual? (2) can single-qubit gates be made error-tolerant during their own execution? (3) does the 1.2 s lifetime of D₅/₂ cap the scheme, so that a large spin in a ground level must take over? (4) does the neutral-atom version earn a place on the atom architectures?

## References

[396] K. DeBry *et al.*, “Error correction of a logical qubit encoded in a single atomic ion,” *Nat. Phys.*, vol. 22, no. 9, pp. 1446–1452, Sep. 2026, doi: [10.1038/s41567-026-03315-2](https://doi.org/10.1038/s41567-026-03315-2). [arXiv:2503.13908](https://arxiv.org/abs/2503.13908). [P]
[1017] Y. Li *et al.*, “Beating the break-even point with autonomous quantum error correction,” [arXiv:2504.16746](https://arxiv.org/abs/2504.16746), Apr. 2025. [P]
[1065] K. DeBry *et al.*, “Error-tolerant gate set for single-ion logical qubits,” [arXiv:2611.40935](https://arxiv.org/abs/2611.40935), Nov. 2026. [P]
[1066] J. A. Gross, “Designing codes around interactions: The case of a spin,” *Phys. Rev. Lett.*, vol. 127, Art. no. 010504, 2021, doi: [10.1103/PhysRevLett.127.010504](https://doi.org/10.1103/PhysRevLett.127.010504). [arXiv:2005.10910](https://arxiv.org/abs/2005.10910). [S]
[1067] S. Omanakuttan, V. Buchemmavari, J. A. Gross, I. H. Deutsch, and M. Marvian, “Fault-tolerant quantum computation using large spin-cat codes,” *PRX Quantum*, vol. 5, Art. no. 020355, 2024, doi: [10.1103/PRXQuantum.5.020355](https://doi.org/10.1103/PRXQuantum.5.020355). [arXiv:2401.04271](https://arxiv.org/abs/2401.04271). [S]
[1068] T. Kusano *et al.*, “Spin-cat qubit with biased noise in an optical tweezer array,” [arXiv:2602.22883](https://arxiv.org/abs/2602.22883), Feb. 2026. [P]

