---
id: dec_auton
name: Autonomous error correction (measurement-free recovery)
layer: "8 Decoder"
status: emerging
since: 2021
one_line: The correction loop without a measurement — an engineered unitary returns the state from the error space to the code space and a dissipatively reset auxiliary element carries the entropy away, so no syndrome is read, decoded or fed back.
verdict: Past break-even three times, by 4–18%, always on one logical qubit with no logical gate; it earns a place on layer 8 because it removes the readout–decoder–feedback chain, and it keeps that place only if a gain of 2 or a gate between two autonomously protected qubits follows.
updated: 2026-12-16
---

AQEC = autonomous quantum error correction; break-even = the lifetime of the best uncorrected physical qubit in the same device; Λ = the factor by which correction extends the lifetime over a stated reference; sBs = small-Big-small, the GKP stabilisation sequence; GKP = Gottesman–Kitaev–Preskill grid code.

## Identity & lineage

An ordinary correction cycle copies the syndrome onto an ancilla, measures it, lets a classical decoder choose the correction and applies it by feedback. Autonomous correction removes the measurement and the classical loop: a unitary operation, designed for the code, maps each correctable error state back into the code space and moves the entropy onto an auxiliary element, and engineered dissipation — a lossy resonator, or cooling of an ion — resets that element for the next round. It runs in two forms: continuously, under constant pumps [D][1057][D][1058], or in cycles of a unitary correction followed by an unconditional reset [D][1059][D][1004][D][1060][D][946][D][1061].

The lineage runs through bosonic cavities. In 2020 a dissipatively stabilised cat qubit corrected its bit flips continuously and autonomously, at the single-qubit level [D][1062]; that protection against one channel is what the cat encoding (`enc_cat`) is, and it stays there. In 2021 a truncated four-component cat corrected photon loss — the mode's dominant channel — autonomously, but "has not yet reached the QEC break-even point" [D][1058]. In 2022 a GKP state in an ion's motion was stabilised by dissipative pumping, "an increase in logical lifetime of a factor of three" over the unstabilised state [D][946]. In 2025–26 three experiments passed break-even, all on binomial codes in 3D cavities [D][1004][D][1059][D][1057].

What it is not. It is not measurement-based correction with a fast decoder: no syndrome leaves the device, so there is no readout latency, no readout error and no decoder — and no inner syndrome to hand to an outer code, which is left with its own checks. It is not the passive protection of a cat qubit: two-photon dissipation suppresses bit flips and leaves the dominant channel (photon loss, a phase flip) to an outer code, while autonomous correction corrects the dominant channel itself.

Attributes (technology graph): carrier affinity 0.5 — intermediate (cavities and ions). Characteristic time ~200 µs (the correction cycle in cavities), deterministic. Readout: none — that is the point. Mobility: none. Control: microwave pumps from room-temperature electronics acting at the millikelvin stage. Error structure: stochastic Pauli residuals and coherent (calibration of the correcting unitary). Manufacturing: none of its own.

## Physics & limits

The correcting unitary must be fast against the error rate and gentle on the code space, and the reset must empty the auxiliary element before the next error arrives; the logical lifetime is then set by the errors the code cannot correct, by errors of the auxiliary transmon during the correction, and by the residual excitation the reset leaves. The gains measured so far are small because these terms are not small: 1.04 in a device of three cavities and four transmons [D][1059], 1.18 with one cavity, one transmon and a reset resonator [D][1004], about 1.05 under continuous pumping [D][1057].

The price of having no measurement is information. The syndrome is dissipated, so an outer code receives nothing from the inner layer, and a decoder above it works without soft information. Nord Quantique's GKP work proposes the mitigation — an unconditional reset preceded by a measurement whose result is kept, not used for feedback [D][1060]. Its two-mode Tesseract experiment ran that scheme: a measurement before each reset, its outcomes used after the run to discard flagged shots and never for feedback [C][1078]. The other limit is the gate: no experiment has applied a logical gate under autonomous protection past break-even; the continuous-pumping and two-transmon experiments name it as future work [D][1057][D][1061].

## Engineering state of the art

Best demonstrated as of 14 Dec 2026: logical lifetime 2031 ± 65 µs against 1726 ± 34 µs for the best physical qubit in the same device, a gain of 1.18, binomial code in a 3D cavity, one logical qubit, no logical gate [D][1004]. Typical at scale: none — every result is one logical qubit in one device.

**Records timeline**

| Year | Figure | Who | Tag+key |
|---|---|---|---|
| 2020 | Bit flips of a cat qubit corrected continuously and autonomously (one channel only; the cat encoding) | Lescanne et al. | [D][1062] |
| 2021 | Truncated four-component cat, photon loss corrected autonomously; below break-even, > 2× the uncorrected lifetime | UMass Amherst | [D][1058] |
| 2022 | GKP in an ion's motion by dissipative pumping: logical lifetime ×3 over the unstabilised state; below break-even | ETH Zurich | [D][946] |
| 2024 | "Star" code on two transmons: lifetime ×2.0, ×5.1 and ×1.4 over the uncorrected states; break-even not compared | University of Chicago | [D][1061] |
| 2024 | Microwave GKP with unconditional reset: lifetime +14% over the uncorrected grid state, 0.208(17) ms against 0.482 ms for the Fock encoding — below break-even | Nord Quantique | [D][1060] |
| 2025 | Four Zeeman levels of one ⁴⁰Ca⁺ ion with a cooling ion: Λ = 2.3 ± 1.4 in normal conditions, 12.9 ± 2.6 under added noise; the reference is not the ion's best physical qubit | USTC | [P][1017] |
| 2025 | Spin-cat encoding in one ⁴⁰Ca⁺ ion: Λ up to 1.53(7) over the ground-state qubit, one correction, up to 7% of trials marked as erasures | MIT Lincoln Laboratory | [P][396] |
| 2025 | Two-mode grid (Tesseract) code with autonomous sBs correction: 2.1(1)×10⁻² logical error per 2.77 µs round; with flagged shots discarded, 12.6(2)% per round, no decay resolved over 32 rounds; break-even not compared | Nord Quantique | [C][1078] |
| 2026 | Binomial code, three 3D cavities and four transmons: 1627 µs against 1565 µs, gain 1.04 | Tsinghua University / USTC | [D][1059] |
| 2026 | Binomial code, continuous pumping: 196 ± 1 µs against 186 ± 1 µs, about 5% past break-even | UMass Amherst | [D][1057] |
| 2026 | Binomial code, unitary correction + dissipative reset: 2031 ± 65 µs against 1726 ± 34 µs, gain 1.18 | International Quantum Academy, Shenzhen | [D][1004] |

Years are of publication, or of the first version for a preprint; the three binomial-code results of 2026 were first posted in September and October 2025 [D][1004][D][1059][D][1057].

Dominant error term: not established across the experiments — the auxiliary element's errors during the correction and the loss events the code cannot correct are the candidates (open question 1).

## Manufacturing, materials & supply chain

Nothing is manufactured for this technology itself: it is a control protocol on hardware that the carrier and fabrication layers already describe — machined 3D cavities and their transmons (`cavity`, `fab_3d`, `fab_sc`), trapped ions and their lasers (`ion`), and the lossy reset resonator of `ro_reset`. The supply-chain statement is that of its hosts.

## Control, readout & I/O burden

The control burden moves from the readout chain to the drive chain. A measurement-based cycle needs a readout resonator, an amplifier, digitisers and a decoder with feedback faster than the cycle; an autonomous one needs microwave pumps for the correcting unitary and for the reset, and no readout at all during the protection. The cycle in cavities is roughly 150–220 µs; with ions it is milliseconds. Readout remains for preparation and for the final measurement.

## Role in the stack

Layer 8, not layer 7 or 2: the code is the same whichever recovery is used. The binomial code of the Shenzhen group was corrected with measurement before and without it here [D][1004]; the sBs protocol for GKP runs with a measured reset at Yale and with an unconditional one at Nord Quantique [D][1060]. What is replaced is the chain syndrome readout → decoder → feedback, which is layer 8's function.

Architectures: an alternate decoder on the cat-and-GKP bosonic cavity architecture (`cat`), beside matching (`dec_mwpm`). The two Nord Quantique machines of the register — the single-mode grid qubit and the two-mode Tesseract — run no classical decoder at all [D][82][C][1078]; their decoder cells were an Atlas gap until this technology was recorded. It **requires** an auxiliary element that can be reset by dissipation (`ro_reset`) and a bosonic code the unitary is designed for — GKP (`enc_gkp`) or a binomial code in a cavity mode (`cavity`). It **conflicts** with an outer code that needs the inner syndrome: autonomous recovery dissipates it; the mitigation is a measured, unconditional reset [D][1060].

Boundaries. The two-photon stabilisation of cat qubits stays with `enc_cat`; in AWS's Ocelot, autonomous protection covers bit flips only, while phase flips are corrected by measurement in a distance-5 repetition code at 1.65(3)% per cycle [D][80]. Measurement-free logical gates on 16 ions — H, CNOT and CCZ on detection codes, the H gate at up to 81(3)% with 10% of runs kept — use coherent feedback onto fresh qubits rather than dissipative recovery, and are watched, not counted [P][1063].

## Evidence — how the numbers were measured

Every gain is a ratio of lifetimes and depends on its reference. The three break-even results compare against the best physical qubit available in the same device — "surpassing that of the best physical qubit available in the system by 18%" [D][1004], "T_AQEC = 1627 μs … T_phys^best = 1565 μs" [D][1059], "about 5% beyond its breakeven reference" [D][1057]. The ion results use other references: the ⁴⁰Ca⁺ Λ is not against the ion's most dephasing-insensitive qubit, which in that system is encoded between the ground and the metastable state [D][1004][P][1017], and the spin-cat Λ is against the ground-state qubit and marks up to 7% of trials as erasures [P][396]. The Chicago factors are against the uncorrected states, not against break-even [D][1061]. The Nord Quantique +14% is against the uncorrected grid state; its own Fock reference lives longer [D][1060]. The Tesseract result is conditional: the logical error is 2.1(1)×10⁻² per round in autonomous operation and 3.5(3)×10⁻² per round once the flag measurement is added and left unused, and "no observable logical decay over 32 QEC rounds" holds for the about 1.3% of shots in which no flag fired; no break-even reference is given [C][1078]. A gain without its reference is not a figure.

A three-cavity design study predicts gains of 1.2–1.8 "using numerical simulations"; it is a design, not a measurement [S][1064].

## Actors & economics

**Who.**

| Organisation | Role | Country | What they do with it | Evidence |
|---|---|---|---|---|
| International Quantum Academy (Shenzhen) | research | CN | Unitary correction + dissipative reset of a binomial code; gain 1.18 | [D][1004] |
| Tsinghua University / USTC | research | CN | Binomial code on three cavities and four transmons; gain 1.04 | [D][1059] |
| UMass Amherst | research | US | Continuous AQEC: four-component cat (2021), binomial past break-even (2025) | [D][1058][D][1057] |
| Nord Quantique | developer | CA | Autonomous GKP stabilisation; machines with no classical decoder | [D][1060][D][82] |
| University of Chicago | research | US | "Star" code on two transmons | [D][1061] |
| USTC (ions) | research | CN | Autonomous correction with a pair of ⁴⁰Ca⁺ ions | [P][1017] |
| MIT Lincoln Laboratory | research | US | Spin-cat encoding in one ⁴⁰Ca⁺ ion | [P][396] |
| ETH Zurich | research | CH | GKP in an ion's motion by dissipative pumping | [D][946] |

**Money.** No dated money is attached to autonomous correction as such; Nord Quantique's financing is recorded with the GKP encoding and the cavity carrier.

**Market & supply chain.** No product sells it; Nord Quantique's machines use it as their only correction. Its market is whatever the bosonic-cavity architecture's becomes.

**IP & standards.** No patent search was made for this record. No standard.

**Roadmaps & track record.** No roadmap of record names autonomous correction as a milestone. Nord Quantique's roadmap is carried by the GKP encoding [R][93].

**Strategic reading.** The technology answers whether a bosonic qubit needs a fast classical loop at all. If autonomous recovery reaches a gain of 2, or protects two logical qubits with a gate between them, the cavity architectures lose the decoder and its latency from their budget; if it stays near break-even, it remains an inner layer under a measured outer code — which is where the GKP and cat designs already put their bets.

## Outlook & open questions

Confirm within 12–24 months if any of three triggers is met: two autonomously protected logical qubits in one device with a gate between them; a gain of 2 or more over break-even; an autonomous inner layer under a measured outer code in hardware. Demote if none is met by end-2028 and the measured-correction route on the same cavities passes it on gain. Best case by 2029: a bosonic module whose inner layer needs no decoder; worst case: a series of single-qubit memories.

Open questions: (1) what limits the gain — the auxiliary transmon's errors or the uncorrectable loss events? (2) can a logical gate run under autonomous protection without losing the gain? (3) how much information does the outer code lose, and does a measured reset recover it? (4) does the binomial code, with all three break-even results, need a technology of its own on layer 2?

## References

[80] H. Putterman *et al.*, “Hardware-efficient quantum error correction via concatenated bosonic qubits,” *Nature*, vol. 638, no. 8052, pp. 927–934, Feb. 2025, doi: [10.1038/s41586-025-08642-7](https://doi.org/10.1038/s41586-025-08642-7). [D]
[82] S. Turcotte *et al.*, “Quantum error correction of a grid-state qubit with state preparation and measurement errors below 10⁻³,” [arXiv:2607.06718](https://arxiv.org/abs/2607.06718), Jul. 2026. [D]
[93] Nord Quantique, “Company website.” [Online]. Available: https://www.nordquantique.com/ [R]
[396] K. DeBry *et al.*, “Error correction of a logical qubit encoded in a single atomic ion,” *Nat. Phys.*, vol. 22, no. 9, pp. 1446–1452, Sep. 2026, doi: [10.1038/s41567-026-03315-2](https://doi.org/10.1038/s41567-026-03315-2). [arXiv:2503.13908](https://arxiv.org/abs/2503.13908). [P]
[946] B. de Neeve, T.-L. Nguyen, T. Behrle, and J. P. Home, “Error correction of a logical grid state qubit by dissipative pumping,” *Nat. Phys.*, vol. 18, no. 3, pp. 296–300, Feb. 2022, doi: [10.1038/s41567-021-01487-7](https://doi.org/10.1038/s41567-021-01487-7). [arXiv:2010.09681](https://arxiv.org/abs/2010.09681). [D]
[1004] Z. Ni *et al.*, “Extending qubit lifetime beyond break-even and enhancing quantum sensing by autonomous quantum error correction,” *Nat. Phys.*, 2026, doi: [10.1038/s41567-026-03493-z](https://doi.org/10.1038/s41567-026-03493-z). [arXiv:2509.26042](https://arxiv.org/abs/2509.26042). [D]
[1017] Y. Li *et al.*, “Beating the break-even point with autonomous quantum error correction,” [arXiv:2504.16746](https://arxiv.org/abs/2504.16746), Apr. 2025. [P]
[1057] S. Shirol, S. van Geldern, H. Xi, and C. Wang, “Passive quantum error correction of photon loss at breakeven,” *Phys. Rev. X*, vol. 16, no. 2, Art. no. 021042, May 2026, doi: [10.1103/nvbm-97vs](https://doi.org/10.1103/nvbm-97vs). [arXiv:2510.19794](https://arxiv.org/abs/2510.19794). [D]
[1058] J. M. Gertler, B. Baker, J. Li, S. Shirol, J. Koch, and C. Wang, “Protecting a bosonic qubit with autonomous quantum error correction,” *Nature*, vol. 590, pp. 243–248, 2021, doi: [10.1038/s41586-021-03257-0](https://doi.org/10.1038/s41586-021-03257-0). [arXiv:2004.09322](https://arxiv.org/abs/2004.09322). [D]
[1059] L. Sun *et al.*, “Extension of coherence time beyond breakeven point using only drives and dissipation,” *Nat. Phys.*, Nov. 2026, doi: [10.1038/s41567-026-03528-5](https://doi.org/10.1038/s41567-026-03528-5). [arXiv:2509.22191](https://arxiv.org/abs/2509.22191). [D]
[1060] D. Lachance-Quirion *et al.*, “Autonomous quantum error correction of Gottesman-Kitaev-Preskill states,” *Phys. Rev. Lett.*, vol. 132, Art. no. 150607, 2024, doi: [10.1103/PhysRevLett.132.150607](https://doi.org/10.1103/PhysRevLett.132.150607). [arXiv:2310.11400](https://arxiv.org/abs/2310.11400). [D]
[1061] Z. Li, T. Roy, D. R. Perez, K.-H. Lee, E. Kapit, and D. I. Schuster, “Autonomous error correction of a single logical qubit using two transmons,” *Nat. Commun.*, vol. 15, no. 1, Art. no. 1681, Feb. 2024, doi: [10.1038/s41467-024-45858-z](https://doi.org/10.1038/s41467-024-45858-z). [arXiv:2302.06707](https://arxiv.org/abs/2302.06707). [D]
[1062] R. Lescanne *et al.*, “Exponential suppression of bit-flips in a qubit encoded in an oscillator,” *Nat. Phys.*, vol. 16, no. 5, pp. 509–513, Mar. 2020, doi: [10.1038/s41567-020-0824-x](https://doi.org/10.1038/s41567-020-0824-x). [arXiv:1907.11729](https://arxiv.org/abs/1907.11729). [D]
[1063] F. Butt *et al.*, “Demonstration of measurement-free universal fault-tolerant quantum computation,” [arXiv:2506.22600](https://arxiv.org/abs/2506.22600), Jun. 2025. [P]
[1064] Q. R. Rahman, S. M. Girvin, and D. K. Weiss, “A measurement-free quantum error correction protocol for superconducting cavities,” [arXiv:2611.25095](https://arxiv.org/abs/2611.25095), Nov. 2026. [S]
[1078] Nord Quantique, “Suppressing Logical Errors with Multimode Quantum Error Correction,” Nord Quantique, May 2025. [Online]. Available: https://www.nordquantique.com/wp-content/uploads/2026/02/Nord_Quantique_-_Tesseract_Technical_Paper.pdf [C]

