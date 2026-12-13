---
id: enc_dualrail
name: Dual-rail (erasure) encoding
layer: 2 Encoding
status: demonstrated
since: 2023
one_line: One excitation shared between two modes; loss leaves the code space and is heralded as a located erasure, not an unknown Pauli.
verdict: The cleanest error channel in superconducting hardware (≈0.5% erasure, 0.03% residual Pauli per CZ), bought with 2× the modes; unproven above eight qubits. Demote if no dual-rail device shows a coded Λ > 2 by end-2027.
updated: 2026-12-13
---

Λ = error-suppression factor per code-distance step; QBI = DARPA Quantum Benchmarking Initiative (Stage A concept → B R&D plan → C government V&V); G1–G7 = the report's goal classes (see Actors & economics).

## Identity & lineage

A dual-rail qubit is one quantum of excitation shared between two modes: |0_L⟩ = |10⟩, |1_L⟩ = |01⟩. The dominant hardware error — cavity photon loss, transmon T1 decay, waveguide absorption — is the annihilation operator on either rail, and it sends both logical states to |00⟩, outside the code space. A total-excitation measurement therefore commutes with the logical operators: decay is caught and *located* without disturbing the encoded state, turning the largest error term from unknown Pauli into heralded erasure. What remains is differential dephasing between two rails never quite identical.

Dual-rail is the native photonic qubit: Chuang and Yamamoto (1995) called it "a simple form of error correction" [S][398]; Knill, Laflamme and Milburn built linear optics on it in 2000 [S][337]. The superconducting transfer was deliberate — AWS proposed transmon pairs (2022-08) [S][334], Yale cavities (2022-12) [S][399], both demonstrated July 2023 [D][400], [401].

Attributes from the technology graph (a affinity; b time; c readout; d mobility; e control @ placement; f errors; g manufacturing):
- a = 0.25, fabricated — engineered modes, not natural levels.
- b = n/a; no gate time of its own.
- c = none; the check is a separate primitive.
- d = none.
- e = none @ none.
- f = erasure: located, heralded loss.
- g = none; a wiring choice, not an object.
Rank 6 of 111; shared by the photonic and superconducting families.

## Physics & limits

The energy scale is one quantum — a 6 GHz microwave or 1.5 µm optical photon — and the time scale is the single-excitation lifetime of the worse rail. Either rail can decay, so the erasure rate is roughly twice the single-mode loss rate: the qubit *fails more often* than a bare one, and wins only if the code eats located errors more cheaply. It does — erasure locations lift the surface-code threshold to 50% in the ideal limit against ≈19% for depolarising noise, and at 1% erasure the tolerable Pauli rate rises 5.2× [S][334], [402].

The measured hierarchy is the point: a Yale double-post cavity gave erasure at 3.981(3) ms⁻¹ against in-code-space dephasing below 0.17 ms⁻¹ [D][403]; AWS's transmon pair, erasure 2.19(2)×10⁻³ per single-qubit gate with residual ~40× lower and millisecond code-space coherence from far shorter-lived transmons [D][400].

Four floors are intrinsic: rail asymmetry, whose differential frequency shift dephases the code space and does not improve with lifetime; false negatives, re-entering as invisible leakage (3.7% [D][404], 6–8% in the qutrit variant [D][405]); heating out of the single-excitation manifold; and the check's own exposure. Only longer lifetimes, matched shifts and faster checks move them.

The two leaked levels of a two-transmon dual-rail qubit do not behave alike. NIST's leakage benchmarking, which resolves them, gives per Clifford step a leakage of 0.00825–0.00895 to |gg⟩ and 0.00148–0.00184 to |ee⟩, and a return to the code space of 0.00001–0.00038 from |gg⟩ against 0.01146–0.01462 from |ee⟩ (68% confidence intervals) [P][1041]. Population lost to the ground state stays out, while population in the doubly excited state comes back at more than 1% per step, so the premise that a leaked qubit stays flagged holds for one level and not for the other.

## Engineering state of the art

Best demonstrated as of 3 Sep 2026: a cavity dual-rail CZ in ~500 ns at ≈0.5% erasure per gate and 0.029(6)% post-selected Pauli error [D][84]. Typical at scale: nothing beyond sixteen sites — OQC GENESIS, 16 dual-rail sites with no published entangling gate (2025-09), Quantum Circuits' 8-qubit Aqumen Seeker (2024-11) [C][86], SUSTech's four dual-rail transmons (2025-04) [D][406].

**Records timeline**

| Year | Figure | Who | Evidence |
|---|---|---|---|
| 2023-07 | Erasure 2.19(2)×10⁻³ per 1Q gate, residual ~40× lower | AWS | [D][400] |
| 2025-04 / 2026-03 | Four dual-rail transmons: logical CNOT 98.1% process fidelity at a 13% erasure rate, three-qubit GHZ 93.9% (Nature Physics, 2026-03; arXiv v1 of 2025-04: Bell 98.8%, CNOT 96.2%, GHZ 93.9(2)% in the body, 93.5% in the abstract) | SUSTech | [D][406] |
| 2026-04 | 384 ns check; erasure 2.54(1)×10⁻², residual 6.0(2)×10⁻⁴, bias 42(1) | AWS | [D][85] |
| 2026-08 | CZ ~500 ns; erasure ≈0.5%/gate, Pauli 0.029(6)%, bit-flip 2.8(4)×10⁻⁶ | Quantum Circuits | [D][84] |
| 2025 | Photonic dual-rail: fusion Bell 99.22(12)%, SPAM 99.98(1)% | PsiQuantum | [D][169] |

Dominant term today: control-qubit dephasing during the gate in cavities, 3× the target's [D][84]; check exposure and false negatives in transmons [D][85]; loss in photonics.

## Manufacturing, materials & supply chain

Machined cavities (high-purity aluminium, sapphire-mounted ancillas) give the longest photon lifetimes and no foundry path — Quantum Circuits' line. Planar transmon pairs (AWS, SUSTech) inherit ordinary superconducting fabrication but take twice the die area per site and add a requirement bare transmons lack: the rails must be *matched* in frequency and coupling, so the frequency-collision problem that limits transmon yield now applies pairwise. No vendor publishes a dual-rail yield, cost or energy per qubit. Photonic dual-rail is the best case — path encoding is free in a waveguide — PsiQuantum's 300 mm silicon-nitride platform running 1.8(2) dB/m waveguide loss and 93.4% median detector efficiency at ~2 K [D][169].

Superconducting variants ride the export-controlled stack: refrigerators, amplifiers, microwave I/O (BIS ECCNs 3A904, 4A906, 3B904) [G][301] [G:BIS-QUANTUM-2024]. Photonics depends on a 300 mm CMOS-photonics foundry, barium-titanate switches and nanowire detectors — single-source risk at both.

## Control, readout & I/O burden

The encoding doubles control fan-out: two drive lines per qubit, or two cavities plus an ancilla transmon and its readout. AWS folds that back with one readout resonator coupled symmetrically to the pair, so the check is a single 384 ns pulse costing 8(3)×10⁻⁵ dephasing [D][85] [G:AWS-ERASURE-2026-04]; the cavity variant needs a number-splitting ancilla measurement, 1.82 µs standalone [D][404], now folded into the gate [D][84]. The system burden is the flag path: one bit per qubit per round must reach the decoder inside a syndrome cycle, against NVQLink's 3.84 µs round trip [G:NVQLINK-2025]. At 10³ qubits that is 2×10³ modes and 10³ flag channels; at 10⁴ the ~10 Gb/s flag bandwidth forces cold-stage aggregation; at 10⁶ only planar or photonic survives.

## Role in the stack

Dual-rail sits on two architectures: "Dual-rail erasure qubits", as the primary encoding (Quantum Circuits/D-Wave, AWS, OQC, SUSTech), and "Fusion-based photonic (FBQC)", as an alternate (PsiQuantum, Quandela, QuiX). It requires a mid-circuit erasure check and is what that check reads; without one it is merely a lossier qubit. It replaces bare encoding at 2× the modes and conflicts with the plain surface code, which discards heralds. It buys error *structure* with area, not error *rate* with coherence.

Derived clock = sum of the syndrome round: gate layers + transport + readout + reset: 2.8×10⁻⁶ s on the dual-rail architecture — four 5.0×10⁻⁷ s CZ layers [D][84] over a 4.0×10⁻⁷ s check [D][85] — gate-set on the cavity and the transmon route alike. Switching away is cheap in hardware, expensive in software: decoder, calibration and benchmarks assume heralds. Neighbouring empty slots: a dual-rail *logical* memory over repeated rounds, and the erasure-biased code consuming heralds and bias.

## Evidence — how the numbers were measured

Every headline number here is post-selected: erasure rates come from heralded tomography or interleaved benchmarking with flagged shots discarded, so a "99.9% gate" is a conditional fidelity whose companion figure, the survival fraction, decides whether the device is useful. The protocols miss correlated two-rail loss, heating into |11⟩, rail-asymmetry drift, and the erasure fraction under *two-qubit gates in a repeated cycle* rather than idling. False negatives, the least-reported quantity, set the leakage floor the decoder never sees.

Replication is real: transmon AWS 2023 → SUSTech 2025 → AWS 2026; cavity Yale 2023 → 2025 → Quantum Circuits 2026. Conflicts: the 2026 Nature gate is post-selected Pauli < 0.1% (0.12% at depth) with erasure fraction ≈80% in the main report, 0.029(6)% per gate cited from the same paper, "below 0.1%" in the arXiv abstract [D][84] — per-gate versus depth-extrapolated, quoted rather than merged. Second, PsiQuantum waveguide loss is 0.5 dB/m in the main report against 1.8(2) dB/m in Nature [D][169].

The ≈80% gate-level erasure fraction of the cavity CZ comes from the main report; the arXiv abstract states only ≈0.5% erasure per gate, and no primary source gives the fraction. OQC's erasure-qubit perspective [S][402] is a review by an industrial group, not a hardware commitment, and OQC's Series C release names no dual-rail target [C][60]. Not published: whether Quandela's and QuiX's path-encoded linear-optical qubits are dual-rail, so no numbers are attributed to them; a dated primary figure for Quantum Circuits' physical-to-logical overhead, reported elsewhere as 10–20 physical per logical and absent from its dual-rail explainer [C][411]; yield, cost or energy per dual-rail qubit, from any actor, superconducting or photonic; a dated patent-family count for dual-rail encodings; and the funding of the dual-rail programmes at AWS, SUSTech and Yale, apart from their parent institutions. Not published in the abstract of [84]: the cavity materials, quality factors and packaging of the 2026 Quantum Circuits device.

## Actors & economics

**Who.**

| Organisation | Role | Country | What they do with this encoding | Evidence |
|---|---|---|---|---|
| Quantum Circuits Inc. (D-Wave unit) | developer | US | Cavity dual-rail; Seeker; DR17–DR181 roadmap | [D][84] [C][86] [G:DWAVE-QCI-2026-01] |
| AWS Center for Quantum Computing | developer | US | Transmon dual-rail; symmetric-readout check | [D][400] [G:AWS-ERASURE-2026-04] |
| Yale University | research | US | Origin of the cavity encoding; C2QA | [D][399], [401], [403] [G:DOE-NQISRC-2025-11] |
| PsiQuantum | developer | US | Path-encoded dual-rail photonics, 300 mm | [D][169] [G:PSIQ-QBI-C-2026-07] |
| SUSTech | research | China | Four dual-rail transmons; logical Bell, CNOT | [D][406] [G:SUSTECH-DUALRAIL-2025] |
| Oxford Quantum Circuits | developer | UK | GENESIS, 16 dual-rail sites, deployed 2025-09; industrial erasure-qubit review | [S][402] [G:OQC-SERIESC-2026-06] |
| UMass Amherst | research | US | Transmon-qutrit erasure qubit | [D][405] |
| ORCA Computing | developer | UK | Linear-optical dual-rail GHZ patents | [G][407] |

**Money.**
- 2024-08-15 · Quantum Circuits · Series B · > $60 M · ARCH, F-Prime, Sequoia · ≈$84 M cumulative [P] · closed [G:QCI-FUNDING]
- 2025-09-10 · PsiQuantum · Series E · $1 B at $7 B · BlackRock · closed [G:PSIQ-1B-2025-09]
- 2025-11-04 · US DOE · NQISRC renewal, C2QA · $125 M of $625 M · awarded [G:DOE-NQISRC-2025-11]
- 2025-11-06 · DARPA QBI Stage B · up to $15 M each, eleven teams, no dual-rail vendor [G][65] [G:QBI-STAGEB-2025-11]
- 2026-01-07 · D-Wave · acquires Quantum Circuits · $550 M ($300 M stock + $250 M cash) · closed 2026-01-20 [G:DWAVE-QCI-2026-01]
- 2026-05-21 · D-Wave; PsiQuantum · US DoC CHIPS letters of intent · $100 M each · LOI [G:CHIPS-LOI-2026-05]
- 2026-06-03 · Oxford Quantum Circuits · Series C · £260 M · Bullhound · closed [C][60] [G:OQC-SERIESC-2026-06]
- 2026-07-22 · PsiQuantum · DARPA QBI Stage C expansion · $125 M · switch and cryogenics V&V [G:PSIQ-QBI-C-2026-07]
- 2026-08-06 · D-Wave · Q2-2026 · revenue $3.1 M, cash $546.2 M, $1.57 M NSF grant · reported [C][15] [G:DWAVE-Q2-2026-GATEMODEL]

**Market & supply chain.** Nobody sells the encoding; it is priced as hardware multiplicity — two modes plus an ancilla per site — plus the readout chain that reads the herald. On superconductors that is 2–3× die area or a machined cavity assembly with no foundry, so the suppliers that matter are the refrigerator and amplifier vendors under BIS control [G][301]. On photonics it is free, and the bill of materials is the foundry, the switch and the detector. G2 pays today for post-selected fidelity, which is what Seeker sells [C][86]; G3 and G4 pay once codes run 10⁵–10⁶ rounds; G6 pays on the photonic side; G1, G5 and G7 do not.

**IP & standards.** Amazon Technologies US 11,748,652 B1, heralded amplitude-damping decay for QEC (granted 2023-09-05), covers the transmon embodiment [G][336] [G:AMZN-ERASURE-PATENT]; Yale US 12,288,135, asymmetric-error-channel processing (granted 2025-04-29), sits with the cavity families that passed to D-Wave in January 2026 [G][408]; ORCA Computing holds US 12,437,225, linear-optical encoded GHZ measurements (2025-10-07) [G][407]. No dated patent-family count was obtainable from a named database; no standard exists, and Stim's HERALDED_ERASE is the de-facto decoder interface [P][397].

**Roadmaps & track record.**
- D-Wave/Quantum Circuits: promised 2026-06-01, restated 2026-08-06 · DR17 (17 qubits, 2× logical error reduction) 2026, DR49 at 20× 2027, DR181 at 2,000× 2028, 10 logical 2030, 100 logical 2032, Λ = 10 · undelivered as of 2026-09-03 [R][409] [G:DWAVE-QCI-2026-01].
- PsiQuantum: promised utility scale "before 2033" · Moreton Bay groundbreaking slipped to 2026-06-17 · at risk [G:PSIQ-1B-2025-09].
- AWS: no dual-rail product promised · three papers delivered 2022–2026 [D][85], [400]. Oxford Quantum Circuits: TITAN announced with the Series C · no dated dual-rail target [C][60].
Credibility: Quantum Circuits/D-Wave publishes the field's best channel numbers and has shipped only the 8-qubit Seeker; AWS publishes and promises nothing; PsiQuantum's components are the best-characterised anywhere, its systems slip.

**Strategic reading.** If dual-rail wins, the winners own long-lived modes and cheap area — cavity vendors and photonic foundries — and the losers are transmon roadmaps spending their whole budget on T1, since the encoding makes T1 a *detected* cost, not a fatal one. Substitution runs hard from inside the family: the transmon-qutrit erasure qubit needs one transmon and one ancilla, not two rails, at logical T1 > 500 µs against a physical ~55 µs [D][405]; dual-rail cat codes add bias to the same structure [S][410]. Bargaining power sits with platform vendors.

## Outlook & open questions

Confirm if, within 12–24 months: DR17 ships with a *measured* 2× logical error reduction; any group runs a code on ≥ 10 dual-rail qubits with Λ > 2 and publishes the survival fraction; someone reports the erasure fraction under two-qubit gates in a repeated cycle. Demote if none lands by end-2027, or if the qutrit erasure qubit matches dual-rail's bias at half the hardware. Best case by 2029: a 181-qubit machine at the promised suppression. Worst case: doubled modes and check dead time eat the threshold gain, and the encoding survives only where it is free, in photonics.

Open questions. (1) Does the erasure fraction hold under two-qubit gates at depth? (2) What is a production check's false-negative rate, and does it scale? (3) Can planar dual-rail reach cavity-grade lifetimes? (4) Is there a regime where doubling modes beats doubling code distance? Watch D-Wave's quarterly disclosures and the first repeated-round dual-rail memory paper.

## References
[15] D-Wave Quantum Inc., “D-Wave Reports Second Quarter 2026 Results,” Aug. 6, 2026. [Online]. Available: https://www.dwavequantum.com/company/newsroom/press-release/d-wave-reports-second-quarter-2026-results/ [C]
[60] A. Curbison, “OQC raises £260m in Europe's largest ever private quantum computing funding round,” OQC, Jun. 2, 2026. [Online]. Available: https://oqc.tech/company/newsroom/series-c [C]
[65] DARPA, “Stage B selection,” Nov. 6, 2025. [Online]. Available: https://www.darpa.mil/research/programs/quantum-benchmarking-initiative/stage-b-selection [G]
[84] N. Mehta *et al.*, “An entangling gate for dual-rail erasure qubits,” *Nature*, vol. 656, no. 8126, pp. 47–53, Aug. 2026, doi: [10.1038/s41586-026-10822-y](https://doi.org/10.1038/s41586-026-10822-y). [arXiv:2503.10935](https://arxiv.org/abs/2503.10935). [D]
[85] J. S.-C. Hung *et al.*, “Fast, High-Fidelity Erasure Detection of Dual-Rail Qubits with Symmetrically Coupled Readout,” [arXiv:2604.16292](https://arxiv.org/abs/2604.16292), Apr. 2026. [D]
[86] Quantum Circuits, “Quantum Circuits Makes Error-Detecting Qubits,” Nov. 19, 2024. [Online]. Available: https://quantumcircuits.com/resources/quantum-circuits-make-error-detecting-qubits/ [C]
[169] K. Alexander *et al.*, “A manufacturable platform for photonic quantum computing,” *Nature*, vol. 641, no. 8064, pp. 876–883, Feb. 2025, doi: [10.1038/s41586-025-08820-7](https://doi.org/10.1038/s41586-025-08820-7). [D]
[301] US Department of Commerce, Bureau of Industry and Security, “Commerce Control List Additions and Revisions; Implementation of Controls on Advanced Technologies Consistent With Controls Implemented by International Partners,” *Federal Register*, vol. 89, p. 72926, Sep. 6, 2024. [Online]. Available: https://www.federalregister.gov/documents/2024/09/06/2024-19633/commerce-control-list-additions-and-revisions-implementation-of-controls-on-advanced-technologies [G]
[334] A. Kubica *et al.*, “Erasure Qubits: Overcoming the T₁ Limit in Superconducting Circuits,” *Phys. Rev. X*, vol. 13, no. 4, Art. no. 041022, Nov. 2023, doi: [10.1103/PhysRevX.13.041022](https://doi.org/10.1103/PhysRevX.13.041022). [arXiv:2208.05461](https://arxiv.org/abs/2208.05461). [S]
[336] A. M. Kubica and A. Retzker, “Heralding of amplitude damping decay noise for quantum error correction,” Google Patents, Sep. 5, 2023. [Online]. Available: https://patents.google.com/patent/US11748652B1/en [G]
[337] E. Knill, R. Laflamme, and G. Milburn, “Efficient Linear Optics Quantum Computation,” *Nature*, vol. 409, pp. 46–52, Jun. 2000, doi: [10.1038/35051009](https://doi.org/10.1038/35051009). [arXiv:quant-ph/0006088](https://arxiv.org/abs/quant-ph/0006088). [S]
[397] quantumlib, “Gates supported by Stim,” GitHub. [Online]. Available: https://github.com/quantumlib/Stim/blob/main/doc/gates.md [P]
[398] I. L. Chuang and Y. Yamamoto, “Simple quantum computer,” *Phys. Rev. A*, vol. 52, Art. no. 3489, 1995, doi: [10.1103/PhysRevA.52.3489](https://doi.org/10.1103/PhysRevA.52.3489). [arXiv:quant-ph/9505011](https://arxiv.org/abs/quant-ph/9505011). [S]
[399] J. D. Teoh *et al.*, “Dual-rail encoding with superconducting cavities,” *Proc. Natl. Acad. Sci. USA*, vol. 120, no. 41, Art. no. e2221736120, Oct. 2023, doi: [10.1073/pnas.2221736120](https://doi.org/10.1073/pnas.2221736120). [arXiv:2212.12077](https://arxiv.org/abs/2212.12077). [S]
[400] H. Levine *et al.*, “Demonstrating a long-coherence dual-rail erasure qubit using tunable transmons,” *Phys. Rev. X*, vol. 14, no. 1, Art. no. 011051, Mar. 2024, doi: [10.1103/PhysRevX.14.011051](https://doi.org/10.1103/PhysRevX.14.011051). [arXiv:2307.08737](https://arxiv.org/abs/2307.08737). [D]
[401] K. S. Chou *et al.*, “Demonstrating a superconducting dual-rail cavity qubit with erasure-detected logical measurements,” [arXiv:2307.03169](https://arxiv.org/abs/2307.03169), Jul. 2023. [D]
[402] M. Violaris *et al.*, “Developments in superconducting erasure qubits for hardware-efficient quantum error correction,” [arXiv:2601.02183](https://arxiv.org/abs/2601.02183), Jan. 2026. [S]
[403] A. Koottandavida *et al.*, “Erasure Detection of a Dual-Rail Qubit Encoded in a Double-Post Superconducting Cavity,” *Phys. Rev. Lett.*, vol. 132, no. 18, Art. no. 180601, May 2024, doi: [10.1103/PhysRevLett.132.180601](https://doi.org/10.1103/PhysRevLett.132.180601). [arXiv:2311.04423](https://arxiv.org/abs/2311.04423). [D]
[404] S. J. de Graaf *et al.*, “A mid-circuit erasure check on a dual-rail cavity qubit using the joint-photon number-splitting regime of circuit QED,” *npj Quantum Inf.*, vol. 11, no. 1, Jan. 2025, doi: [10.1038/s41534-024-00944-4](https://doi.org/10.1038/s41534-024-00944-4). [arXiv:2406.14621](https://arxiv.org/abs/2406.14621). [D]
[405] B.-J. Liu *et al.*, “Hardware-Efficient Erasure Qubits With Superconducting Transmon Qutrits,” [arXiv:2604.08672](https://arxiv.org/abs/2604.08672), Apr. 2026. [D]
[406] W. Huang *et al.*, “Logical multi-qubit entanglement with dual-rail superconducting qubits,” *Nat. Phys.*, vol. 22, no. 4, pp. 591–597, Mar. 2026, doi: [10.1038/s41567-026-03211-9](https://doi.org/10.1038/s41567-026-03211-9). [arXiv:2504.12099](https://arxiv.org/abs/2504.12099). [D]
[407] ORCA Computing Limited, “Linear-optical encoded GHZ measurements and fault-tolerant quantum computation and communication,” Justia Patents, Oct. 7, 2025. [Online]. Available: https://patents.justia.com/patent/12437225 [G]
[408] Justia, “Shruti PURI Inventions, Patents and Patent Applications - Justia Patents Search.” [Online]. Available: https://patents.justia.com/inventor/shruti-puri [G]
[409] M. Abdel-Kareem, “D-Wave Demonstrates Two-Qubit Gate Breakthrough for Dual-Rail Erasure Qubits in Nature,” Quantum Computing Report, Aug. 6, 2026. [Online]. Available: https://quantumcomputingreport.com/d-wave-demonstrates-two-qubit-gate-breakthrough-for-dual-rail-erasure-qubits-in-nature/ [R]
[410] D. Biswas *et al.*, “Bias-Preserving Gates and Quantum Error Correction With Dual-Rail Cat Codes,” [arXiv:2607.00786](https://arxiv.org/abs/2607.00786), Jul. 2026. [S]
[411] Quantum Circuits, “What are Quantum Circuits' Dual-Rail Qubits and Why are They a Breakthrough?,” Sep. 17, 2024. [Online]. Available: https://quantumcircuits.com/dual-resonator-qubits-breakthrough/ [C]
[1041] S. Geller *et al.*, “Leakage benchmarking with decohering subgroups in the presence of preparation and measurement errors,” [arXiv:2610.19304](https://arxiv.org/abs/2610.19304), Oct. 2026. [P]
