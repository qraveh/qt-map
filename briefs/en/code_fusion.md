---
id: code_fusion
name: Fusion-based fault tolerance
layer: "7 Code"
status: theory
since: 2030
one_line: "A fault-tolerant code assembled from destructive linear-optical fusions on pre-made photonic resource states, tolerating in theory 2.7% photon loss with 24-photon encoded states and 17.4% with 168-photon ones, and never run end-to-end."
verdict: "Real: loss thresholds derived in simulation, 2.7% ({2,2}-encoded 6-ring of 24 photons) to 17.4% ({7,4}-encoded 6-ring of 168 photons, adaptive fusion). Unproven: any hardware run of the scheme; only components exist. Demote if no fusion-lattice demonstration by 2029."
updated: 2026-12-16
---

Λ = error-suppression factor per code-distance step; QBI = DARPA Quantum Benchmarking Initiative (Stage A concept → B R&D plan → C government V&V); G1–G7 = the report's goal classes (see Actors & economics).

## Identity & lineage
A fault-tolerant architecture with no deterministic two-qubit gate: pre-made photonic resource states are consumed by destructive linear-optical fusions, and the code lives in the pattern of which fusions succeeded, failed or reported loss. Bartolucci, Birchall, Bombín and colleagues at PsiQuantum formalised it with thresholds in 2023 [S][179]. It replaces GKP-bosonic concatenation as photonics' route to fault tolerance. Attributes: flying photons, no native control modality and no clock of its own; pure-loss errors, no manufacturing precursor beyond fusion and resource-state generation.

## Physics & limits
Loss is the design variable: a lost photon turns a fusion into a heralded erasure at a known location; an intrinsic failure erases one of its two outcomes, and the decoder routes around both. Hence unusually high tolerances, which grow with the resource state — 2.7% loss per photon for a 6-ring whose six qubits are each {2,2}-Shor-encoded (24 photons, boosted fusion) [S][179], against 0.79% for the unencoded 6-ring; with adaptive fusion 7.5% for the same 24-photon state and 17.4% for a {7,4}-encoded 6-ring of 168 photons nobody can make [S][1022]. The catch sits below threshold. A 2026 re-analysis shows fusion failure alone, at zero physical loss, leaves a logical-error floor shrinking only with code distance, so being under threshold says nothing about the overhead for 10⁻¹⁰; emitter-mediated fusion raises the threshold to 7.0–7.3% against an unencoded 6-ring's 0.38–0.82% [S][264][G:SPARROW-SUBTHRESHOLD-2026-06]. Moving the floor takes lower-loss photonics, boosted fusion, or emitters. Many-body fusion lowers the overhead as well: a four-photon GHZ measurement on two four-mode Hadamard interferometers succeeds with probability 9/32 against 1/8, which cuts the 3-GHZ cost of the {2,2}-Shor-encoded 6-ring from 1,520 to about 1,140 and of the {2,2}-Shor-encoded 4-star from 256 to about 100, and a line decomposition of the Raussendorf lattice built on it tolerates a photon distinguishability of 7.36% against 4%, with half the emitters (theory) [S][1023].

## Engineering state of the art

| Date | Figure | Who | Tag |
|---|---|---|---|
| 2023-02 | FBQC framework; loss threshold 2.7% per photon ({2,2}-encoded 6-ring, 24 photons, boosted fusion) | Bartolucci et al., PsiQuantum | [S][179] |
| 2025-02 | Component fusion Bell fidelity 99.22% | PsiQuantum | [D][169] |
| 2025-06 | Adaptive fusion: 7.5% ({2,2}, 24 photons) to 17.4% ({7,4}-encoded 6-ring, 168 photons) | PsiQuantum, theory | [S][1022] |
| 2026-06 | Fusion-failure floor at zero loss; 7.0–7.3% emitter threshold; the 2.7% reproduced | Sparrow | [S][264] |

On the report's cross-platform table photonics scores zero on every fault-tolerance primitive: no below-threshold scaling, no logical qubit past break-even, no logical two-qubit gate, detection-only decoding [D][687].

The 6-ring loss thresholds differ by the resource state, not between sources: 2.7% per photon for the {2,2}-encoded 6-ring of 24 photons [179] against 0.38–0.82% (static bias) and 0.78% (random bias) for the unencoded 6-ring [264]; the independent 2026 analysis recovers the 2.7% for the encoded state [264], and PsiQuantum's own figure for the unencoded one is 0.79% [1022]. Every fusion threshold is a simulation and none is measured. As of 4 Sep 2026 PsiQuantum has published no response to the 2026-06 subthreshold critique and no 2026 hardware result; its progress is visible only through DARPA V&V contracting.

## Manufacturing, materials & supply chain
Nothing is manufactured for this code; it inherits the photonic-IC stack of its inputs (300 mm silicon at GlobalFoundries) [C][G:GF-QTS-2026-05]. No yield, cost or energy figure exists because nothing runs it. The burden it imposes is synchronisation: a {7,4}-encoded state means ~168 photons per round, each with a source, switch path and detector channel, against a record of 8 fused photons at 0.4–2.3 per minute [D][688]. At 10³ fusions/s the constraint is switch loss; at the 10⁶ a useful machine needs, cryogenic detector channels and GHz feed-forward, neither built. ECCN 4A906 covers the assembled machine [G:BIS-QUANTUM-ECCN-2024-09].

## Role in the stack
Requires linear-optical fusion and a resource-state generator (RSG), neither at code-relevant scale, and provides nothing downstream — it tops the photonic fusion architecture (PsiQuantum, Quandela, QuiX). It replaces GKP-bosonic concatenation, and the switch is total: different carrier, detectors, error model. Its MHz cycle is a design claim, not a measurement: the real cycle is resource-state supply, ~0.4–2.3 per minute [D][688]. Verification: the thresholds are decoder simulations under stated noise models, never measured; the 2026 re-analysis by an independent group reproduces the published thresholds and is the first published challenge to the framework's relevance, unanswered as of 4 Sep 2026.

## Actors & economics
**Who.**

| Organisation | Role | Country | What they do | Evidence |
|---|---|---|---|---|
| PsiQuantum | developer | US | Originated FBQC; sole roadmap bet on it | [S][179] |
| Quandela | developer | FR | Fields compatible linear-optical hardware | [C][G:QUANDELA-LUCY-HPC-2026-04] |
| Sparrow Quantum | research | DK | Published the 2026 subthreshold critique | [S][G:SPARROW-SUBTHRESHOLD-2026-06] |
| DARPA | investor | US | QBI Stage C V&V of PsiQuantum's stack | [G:PSIQ-QBI-C-2026-07] |

**Money.**
2024-04 · PsiQuantum · Australian federal and Queensland commitment · A$940 M · announced [P][G:PSIQ-BRISBANE-940M]
2025-09-10 · PsiQuantum · Series E · USD 1 B at USD 7 B · closed [G:PSIQ-1B-2025-09]
2026-05-21 · PsiQuantum · US CHIPS letter of intent · USD 100 M · non-binding [G:CHIPS-LOI-2026-05]
2026-07-22 · PsiQuantum · DARPA QBI Stage C expansion · USD 125 M · definitive [G:PSIQ-QBI-C-2026-07]

**Market & supply chain.** No product, no market: the asset is a roadmap plus government commitments; the suppliers that matter sit upstream. Pays for G3/G4 alone.

**IP & standards.** No dated patent family specific to the fusion-lattice code as of 4 Sep 2026; nearest is ORCA's US 12,437,225 [G:ORCA-DUALRAIL-PATENT-2025].

**Roadmaps & track record.** (2024-04 · Brisbane machine useful by end-2027 · at risk: site moved to Moreton Bay, groundbreaking slipped to 2026-06, Linde cryoplant not due for delivery until 2H 2027 [C][G:PSIQ-GROUNDBREAKING-2026-06]) [P][G:PSIQ-BRISBANE-940M]. Strong paper record, weak schedule.

**Strategic reading.** If the subthreshold critique holds, the largest privately funded photonics bet needs a far lower-loss network or a pivot to emitter hybrids — a redesign for a company already late. Winners if it works: PsiQuantum, its foundry, detector vendors; losers: bosonic GKP and anyone selling a fast gate rather than cheap erasure.

## Outlook & open questions
Confirm by 2028: an end-to-end fusion-lattice demonstration at any code distance with measured loss and logical error; demote if only component numbers persist. Best case 2029: a small working lattice. Worst case: it stays a paper and emitter hybrids inherit it. Open: does anyone rebut the 2026 critique; which threshold survives hardware; does Stage C publish a code-level number.

Fusion networks need not carry a whole computation: a 2026 construction confines them to the seam of distributed surface-code lattice surgery between matter-qubit processors, where 'hybrid checks' combine local ancilla readouts with the fusion outcomes of photonic resource states [P][893]. In simulation with no local noise, the seam tolerates erasure of 50% of fusion outcomes (38% and 32% with resource chains truncated to eight and five qubits) and the merge observable's interface distance rises from d + 1 to 2d + 1; at circuit and resource-state error rates of 10⁻³, local errors largely mask that advantage, and resource-state generation is not modelled [P][893].

## References
[169] K. Alexander *et al.*, “A manufacturable platform for photonic quantum computing,” *Nature*, vol. 641, no. 8064, pp. 876–883, Feb. 2025, doi: [10.1038/s41586-025-08820-7](https://doi.org/10.1038/s41586-025-08820-7). [D]
[179] S. Bartolucci *et al.*, “Fusion-based quantum computation,” *Nat. Commun.*, vol. 14, Art. no. 912, Feb. 2023, doi: [10.1038/s41467-023-36493-1](https://doi.org/10.1038/s41467-023-36493-1). [arXiv:2101.09310](https://arxiv.org/abs/2101.09310). [S]
[264] M. C. Löbl, L. A. M. Pettersson, J. Dragašević, S. X. Chen, and O. A. D. Sandberg, “The subthreshold issue of fusion-based quantum computing,” [arXiv:2606.28490](https://arxiv.org/abs/2606.28490), Jun. 2026. [S]
[687] R. Neeman, “Quantum Technology Atlas,” ed. 2026.09, Qodeh, Sep. 2026, §3.2. [D]
[688] P. Thomas, L. Ruscio, O. Morin, and G. Rempe, “Fusion of deterministically generated photonic graph states,” *Nature*, vol. 629, no. 8012, pp. 567–572, May 2024, doi: [10.1038/s41586-024-07357-5](https://doi.org/10.1038/s41586-024-07357-5). [D]
[893] F. Burt *et al.*, “Loss-tolerant distributed lattice surgery using fusion networks,” [arXiv:2610.01923](https://arxiv.org/abs/2610.01923), Oct. 2026. [P]
[1022] S. Bartolucci *et al.*, “Comparison of schemes for highly loss tolerant photonic fusion based quantum computing,” [arXiv:2506.11975](https://arxiv.org/abs/2506.11975), Jun. 2025. [S]
[1023] S. N. van den Hoven, L. A. Pettersson, A. S. Sørensen, and S. Paesani, “High-efficiency photonic GHZ measurements with linear optics,” [arXiv:2610.41524](https://arxiv.org/abs/2610.41524), Oct. 2026. [S]
