---
id: dec_fpga
name: FPGA real-time decoders (LCD, Deltaflow)
layer: "8 Decoder"
status: demonstrated
since: 2025
one_line: Room-temperature FPGAs running clustering or matching decoders fast enough to clear surface-code syndromes inside the QEC cycle, ahead of GPU and cryogenic alternatives.
verdict: Throughput under 1 µs per round is published to d=17, but live surface-code decoding is documented only to d=5 and closed-loop correction to d=3; the accuracy gap to neural decoders is real.
updated: 2026-12-29
---

Λ = error-suppression factor per code-distance step; QBI = DARPA Quantum Benchmarking Initiative (Stage A concept → B R&D plan → C government V&V); G1–G7 = the report's goal classes (see Actors & economics).

## Identity & lineage
Classical hardware consuming syndrome bits and emitting corrections inside the code cycle. The lineage is the backlog argument: if mean decode time exceeds cycle time, undecoded rounds accumulate without bound and the classical hardware sets the logical error rate. FPGAs won for deterministic latency, not speed.
Attributes: a compute module, not a carrier (affinity 0.5); no time, readout, mobility, control or fabrication of its own.
Error structure it consumes: Pauli syndromes from the rotated surface code.

## Physics & limits
Throughput must clear one round per cycle — 1.1 µs on Willow-class hardware [D][1] — which Riverlane's clustering decoder meets to d=17 [D][238]. Reaction latency gates every non-Clifford gate and only a closed loop measures it: Shenzhen's closed one in 550 ns at d=3, inside a 1.25 µs cycle [D][729]. Accuracy pays for latency: LCD thresholds at 0.55% against 0.7% for software MWPM [D][238], and on identical Willow syndromes matching gave Λ = 2.04 where a neural decoder gave 2.14 [D][1]. Area is the other wall: LCD at d=17 takes ~6% of a Xilinx VU19P's logic LUTs (lookup tables) per logical qubit [D][238] — ~16 such logical qubits per top-end part.

## Engineering state of the art

| Date | Figure | Who | Tag |
|---|---|---|---|
| 2025-02-20 | Exact MWPM at 0.8 µs average, d=13, p=0.1%, 62 MHz | Yale (Micro Blossom) | [D][727] |
| 2025-12-17 | Clustering under 1 µs per round to d=17 on one FPGA | Riverlane | [D][238] |
| 2026-03-17 | Open-source control and decoding system on three RFSoC (radio-frequency system-on-chip) boards: 446 ns from the last syndrome bit to the decoded correction for a distance-3 surface code, Union-Find decoder; no qubits, the gate outputs looped back into the readout converters; d=21 under 1 µs is an extrapolation | University of Maryland, LBNL | [P][1105] |
| 2026-05-06 | First closed-loop neural FPGA decode on a live processor, 550 ns at d=3 | IQA Shenzhen | [D][729] |
| 2026-10-30 | Belief propagation with neither relay nor ordered-statistics post-processing (OSD) for a [[512,174,8]] 3D product code: one core on an AMD VU19P at 3.264 µs per iteration, 5.1 µs average and 97.9 µs worst case at p = 10⁻⁴ under a cap of 30 iterations; one syndrome round, timed on the chip, no processor; the 5×10⁻⁷ logical error at p = 10⁻³ needs three cores on three devices, not yet integrated | d-fine, Complutense Madrid, Aalto, DLR | [P][1106] |
| 2026-11-19 | A neural decoder designed for the FPGA, Rapids: 0.944 µs per round at d=19 on one AMD Versal Premium VP1802, decision latency 20.36 µs; placed-and-routed builds on simulated syndromes (simulation) | UC Berkeley, Harvard | [S][1103] |
| 2026-12-06 | Controller and decoder running logical phase estimation on a distance-3 surface code from replayed measurement records, no qubits: under 3.2 µs for 90% of shots and 2.84 µs for 75% at p = 0.3%, with matching on a CPU, both directions of the link and feed-forward but not readout integration; a lookup decoder inside the controller answers in 236 ns when every ancilla qubit reads 0 | Quantum Machines | [P][1104] |

IBM's Relay-BP for the gross code reports a 24 ns iteration and under 1 µs per cycle below p = 3×10⁻³, from simulated syndromes [S][48].

IBM's Relay-BP FPGA figures come from simulated syndromes, and the abstract's 24 ns / <1 µs conflicts with the 480 ns per 12-cycle window reported elsewhere [G:RELAYBP-LATENCY-CONFLICT]. Riverlane's Series C is $75 M in its 2024 release and $85 M in its 2026 roadmap. The IBM–AMD FPGA decoder collaboration is reported only by trade press; its terms are not published.

Two decoders of late 2026 widen what an FPGA decodes, neither with a qubit attached. One is belief propagation that is neither relay BP nor followed by OSD: an ensemble of serial min-sum decoders with memory, for a [[512,174,8]] product code, timed on the chip for one core and one syndrome round at a mean of 5.1 µs and a cap of 97.9 µs. A reaction deadline is set by the cap and a backlog by the distribution, never by the mean; the accuracy quoted for three cores needs three devices whose integration is left for later, and the eight-round results come from a floating-point decoder [P][1106]. The other is a neural decoder designed around the FPGA instead of ported to it: 0.944 µs per round at d=19 as a placed-and-routed build, 240 times fewer logical errors than Union-Find at p = 0.15% on simulated syndromes, and a decision that trails the readout by 20.36 µs (simulation) [S][1103].

## Manufacturing, materials & supply chain
No fab: a commercial FPGA card in the room-temperature rack. Every published real-time decoder runs on AMD/Xilinx silicon (VU19P for LCD [D][238], VMK180 for Micro Blossom [D][727]); the only merchant alternative changed hands when Intel's sale of 51% of Altera to Silver Lake at an $8.75 B valuation, announced in April 2025, closed on 2025-09-15 [G][735] — a duopoly with one side under private equity. High-end FPGAs sit inside US export-control scope. The I/O burden is the syndrome pipe: trivial at 10³ qubits, but at 10⁴–10⁶ the rate forces predecoding at 4 K or many parallel cards.

## Role in the stack
An alternate decoder on the transmon lattice with tunable couplers. Requires the rotated surface code and provides the correction stream fault tolerance needs; it replaces GPU decoding, whose tail latency is non-deterministic — 3.84 µs mean, 3.96 µs max just to cross NVQLink [C][324]. Its contribution to the derived clock is a floor, not a term: it must stay under the 1.1 µs cycle, and does. Verification: these are decoder-in-isolation figures on replayed or simulated syndromes; only two loops are live — the d=3 one and the in-loop clustering decoder on Rigetti Ankaa-2, the register's one carrier; Micro Blossom's quoted 367 ns is a repository figure in no paper, the published number being 0.8 µs [D][727]. Two system results of 2026 run the whole loop with no qubit and so move neither live record: a controller and a CPU-hosted matching decoder fed replayed measurement records returned within 3.2 µs for 90% of shots and 2.84 µs for 75%, readout integration excluded, the 236 ns of the controller's own lookup decoder being a different path, taken only when every ancilla qubit reads 0 [P][1104]; and three RFSoC boards with their gate outputs looped back into the readout converters returned a distance-3 correction 446 ns after the last syndrome bit, with d=21 under 1 µs an extrapolation [P][1105].

## Actors & economics
**Who.**

| Organisation | Role | Country | What exactly they do | Evidence |
|---|---|---|---|---|
| Riverlane | supplier | UK | LCD and Deltaflow, the only merchant QEC stack | [D][238] |
| AMD | supplier | US | The FPGA silicon under every published decoder | [D][238] |
| Google | user | US | 63 µs baseline at d=5 [D][1], then neural decoding at d=7 | [D][2] |
| IQA Shenzhen | research | CN | First closed-loop neural FPGA decode on a live processor | [D][729] |

**Money.**
2024-08-06 · Riverlane · Series C · $75 M · Planet First Partners lead · closed [C][661][G:RIVERLANE-FUNDING]
2025-09-15 · Intel/Altera · divestment of 51% · $8.75 B enterprise valuation · Silver Lake · closed (announced 2025-04-14) [G][735][G:ALTERA-SILVERLAKE-2025]

**Market & supply chain.** One merchant decoder vendor, one dominant FPGA vendor, NVIDIA pushing NVQLink as the alternative — open endpoint, single-sourced accelerator [C][324]. Riverlane's stack ships integrated with Qblox control hardware [C][659]. It pays into G3 and G4 only.

**IP & standards.** Riverlane GB 2641501 A "Quantum decoder" (published 2025-12-10) claims grouped processing elements running clustering on the decoding hypergraph — the LCD architecture itself [G][662]. No decoder standard exists.

**Roadmaps & track record.** Riverlane (2026-03-12 · megaquop before 2030, teraquop from 2033 · LCD published on time [C][658]). IBM (2025-10 · FPGA gross-code decoding · still simulation as of 2026-09-04 [S][48]).

**Strategic reading.** Whoever owns the decoder sits between every superconducting QPU and fault tolerance — but the layer is thin enough that QPU vendors build it in-house, as IBM and Google did. AMD wins either way; the threat is NVQLink commoditising the interface.

## Outlook & open questions
Confirm by end-2027: an FPGA decoder closing the loop on live syndromes at d ≥ 7 — no live d=7 decode by any decoder is documented, Google's neural d=7 result [D][2] included — or Relay-BP on real gross-code hardware; demote if neither happens. Best case 2029: a portable interface with second-source silicon; worst case, per-vendor decoders nobody can compare. Does reaction latency or throughput bind first at d=17? Do decoder vendors survive QPU vendors building in-house? Does export control reach FPGAs?

## References
[1] Google Quantum AI and Collaborators, “Quantum error correction below the surface code threshold,” *Nature*, vol. 638, no. 8052, pp. 920–926, Dec. 2024, doi: [10.1038/s41586-024-08449-y](https://doi.org/10.1038/s41586-024-08449-y). [D]
[2] V. Sivak *et al.*, “Reinforcement learning control of quantum error correction,” *Nature*, vol. 655, no. 8124, pp. 879–884, Jul. 2026, doi: [10.1038/s41586-026-10759-2](https://doi.org/10.1038/s41586-026-10759-2). [D]
[48] T. Maurer *et al.*, “Real-time decoding of the gross code memory with FPGAs,” [arXiv:2510.21600](https://arxiv.org/abs/2510.21600), Oct. 2025. [S]
[238] A. B. Ziad *et al.*, “Local clustering decoder as a fast and adaptive hardware decoder for the surface code,” *Nat. Commun.*, vol. 16, no. 1, Art. no. 11048, Dec. 2025, doi: [10.1038/s41467-025-66773-x](https://doi.org/10.1038/s41467-025-66773-x). [D]
[324] S. Caldwell *et al.*, “NVIDIA NVQLink Architecture Integrates Accelerated Computing with Quantum Processors,” NVIDIA Technical Blog, Nov. 17, 2025. [Online]. Available: https://developer.nvidia.com/blog/nvidia-nvqlink-architecture-integrates-accelerated-computing-with-quantum-processors/ [C]
[658] Riverlane, “Riverlane publishes QEC Technology Roadmap that can accelerate quantum computing's path to utility scale by 3–5 years,” Mar. 12, 2026. [Online]. Available: https://www.riverlane.com/press-release/riverlane-publishes-qec-technology-roadmap [C]
[659] Qblox; Riverlane, “Qblox and Riverlane Demonstrate Integration Enabling Real-Time Quantum Error Correction,” PR Newswire, Mar. 17, 2026. [Online]. Available: https://www.prnewswire.com/news-releases/qblox-and-riverlane-demonstrate-integration-enabling-real-time-quantum-error-correction-302716254.html [C]
[661] Riverlane, “Riverlane raises $75 million to meet surging global demand for quantum error correction technology,” Aug. 6, 2024. [Online]. Available: https://www.riverlane.com/press-release/riverlane-raises-75-million-to-meet-surging-global-demand-for-quantum-error-correction-technology [C]
[662] A. B. Ziad, A. Zalawadiya, B. Barber, and L. Skoric, “Quantum decoder,” Google Patents, Dec. 10, 2025. [Online]. Available: https://patents.google.com/patent/GB2641501A/en [G]
[727] Y. Wu, N. Liyanage, and L. Zhong, “Micro Blossom: Accelerated Minimum-Weight Perfect Matching Decoding for Quantum Error Correction,” *Proc. 30th ACM Int. Conf. Architectural Support for Programming Languages and Operating Systems (ASPLOS '25)*, vol. 2, Mar. 2025, doi: [10.1145/3676641.3716005](https://doi.org/10.1145/3676641.3716005). [arXiv:2502.14787](https://arxiv.org/abs/2502.14787). Also https://github.com/yuewuo/micro-blossom. [D]
[729] X. Yang *et al.*, “Real-time Surface-Code Error Correction Using an FPGA-based Neural-Network Decoder,” [arXiv:2605.04892](https://arxiv.org/abs/2605.04892), May 2026. Also https://arxiv.org/html/2605.04892. [D]
[735] Altera, “Altera Closes Silver Lake Investment to Become World's Largest Pure-play FPGA Solutions Provider,” Sep. 15, 2025. [Online]. Available: https://www.altera.com/newsroom/news/press-release/altera-silver-lake [G]
[1103] C. Jin, S. F. Yelin, and A. Gu, “Scaling classical hardware for accurate real-time quantum error correction,” [arXiv:2611.26447](https://arxiv.org/abs/2611.26447), Nov. 2026. [S]
[1104] Y. Kurman *et al.*, “Real-Time Controller-Decoder Demonstration for Early Logical Non-Clifford Circuits,” [arXiv:2612.10090](https://arxiv.org/abs/2612.10090), Dec. 2026. [P]
[1105] J. Liu, Y. Lee, Y. Xu, G. Huang, and X. Wu, “A Scalable Open-Source QEC System with Sub-Microsecond Decoding-Feedback Latency,” [arXiv:2603.16203](https://arxiv.org/abs/2603.16203), Mar. 2026. [P]
[1106] A. Kell *et al.*, “Real-time BP decoding of a high-rate QEC code,” [arXiv:2610.41413](https://arxiv.org/abs/2610.41413), Oct. 2026. [P]
