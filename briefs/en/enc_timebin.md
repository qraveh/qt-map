---
id: enc_timebin
name: Time-bin / path photonic encoding
layer: "2 Encoding"
status: demonstrated
since: 1999
one_line: "Photonic dual-rail qubit in arrival-time bins or waveguide path; loss is the dominant error, and it is heralded — an erasure at a known location — rather than a silent error."
verdict: "The two halves have diverged: path encoding won on chip (PsiQuantum Omega), time-bin survives in fibre, because an on-chip delay costs 0.27 dB per ns. No fusion logical qubit by 2028 leaves it a communication encoding."
updated: 2026-12-16
---

Λ = error-suppression factor per code-distance step; QBI = DARPA Quantum Benchmarking Initiative (Stage A concept → B R&D plan → C government V&V); G1–G7 = the report's goal classes (see Actors & economics).

## Identity & lineage
One photon, two orthogonal modes: two arrival-time bins, or two waveguides. Nothing continuous decoheres, so the dominant error is loss — and a lost photon fails to herald, detectable where it happens. Time-bin entanglement came from Brendel, Gisin, Tittel and Zbinden at Geneva in 1999, built for telecom fibre [D][418]; path encoding is the on-chip descendant, and Omega says so plainly — "a path-encoded qubit using a heralded photon and two-mode interferometers" [D][169]. Attributes: no mobility, no control modality, no fabrication of its own; pure-loss error.

## Physics & limits
The floor is a loss budget, not an infidelity: every interferometer, coupler and switch removes amplitude, and the two halves of this node price it differently. A 1 ns time bin needs ~0.15 m of on-chip delay at group index 2, which at PsiQuantum's measured 1.8 ± 0.2 dB/m SiN loss [D][169] costs ~0.27 dB — over half a ~0.5 dB per-photon budget, against ~0.04 mdB in fibre. That is why chips are path-encoded and fibres time-bin encoded — one node only in the abstract. The erasure advantage needs a trusted herald: Omega's median on-chip detector efficiency is 93.4% [D][169], so about one heralded event in fifteen is an unflagged loss entering the code as ordinary error.

Over distance the two halves need different servos. Path-encoded entanglement was sent chip to chip through 80 km of two-core fibre, and it held a Bell-state fidelity of 85.7 ± 0.2% only with the relative phase between the two signal paths actively locked, using residual pump light as the reference; the authors name the fragility of phase coherence between spatial modes as what had kept path encoding off long links, and describe time-bin encoding as the robust one in fibre networks [D][1045].

## Engineering state of the art

| Date | Figure | Who | Tag |
|---|---|---|---|
| 2025-02 | Fusion Bell fidelity 99.22 ± 0.12%, chip-to-chip 99.72 ± 0.04% | PsiQuantum | [D][169] |
| 2025-02 | Single-mode SiN loss 1.8 ± 0.2 dB/m; on-chip SNSPD 93.4% | PsiQuantum | [D][169] |
| 2026-06-26 | Unencoded 6-ring loss threshold 0.38–0.82% | Löbl et al. | [S][264] |

No logical qubit exists in this encoding, and the threshold it must meet depends on the resource state that can be made: 0.38–0.82% per photon for an unencoded 6-ring [S][264], 2.7% for a {2,2}-encoded 6-ring of 24 photons [S][179] and 17.4% for a {7,4}-encoded one of 168 photons with adaptive fusion [S][1022] — an order of magnitude apart by the size of the state, with the sources in agreement [G:FBQC-THRESHOLD-CONFLICT-2026].

Time-bin modes can be synthesised on demand from one stored excitation: a cold-atom memory read a single 175 ns Gaussian pulse out as two, five or ten equal pulses at a storage-and-retrieval efficiency of 91(1)–93(1)%, and stored and retrieved two successive pulses at 86(1)% [P][1035]. The shaping is in amplitude only — phase shifts between the bins are anticipated, not shown — and the data were taken with coherent pulses of about one photon on average, so this is mode synthesis and not yet the preparation of a time-bin qubit [P][1035].

The main report's "waveguide loss 0.5 dB/m" is not the Omega single-mode silicon-nitride figure, 1.8 ± 0.2 dB/m [G:PSIQ-OMEGA-METRICS-2025]. Loss thresholds for 6-ring fusion span an order of magnitude with the encoding of the resource state, 0.38–0.82% unencoded against 2.7% at 24 photons, and the sources agree [G:FBQC-THRESHOLD-CONFLICT-2026]. No platform has demonstrated syndrome extraction with heralded loss. The 0.27 dB per nanosecond of on-chip delay is derived from published loss figures, not measured. Not published: whether Toshiba's 2025–26 deployments use time-bin encoding; its public pages do not say so [420].

## Manufacturing, materials & supply chain
No fabrication step of its own: the encoding rides its host — PsiQuantum's 300 mm silicon nitride, Quandela's III-V quantum dots, QuiX's SiN meshes. Control is inherited: no per-qubit drive line, but every interferometer needs a phase shifter and every output a detector — thousands of cryogenic channels and their fan-out at 10³–10⁴ qubits. Chokepoints are the detector vendors (Single Quantum, ID Quantique, Photon Spot) and the III-V and SiN foundries [P][G:SNSPD-VENDORS-2026]; ECCN 4A906 applies [G:BIS-QUANTUM-2024].

## Role in the stack
The encoding under the fusion-based discrete-variable architecture (PsiQuantum, Quandela, QuiX); it needs only a single-photon source, and its one rival there is the dual-rail encoding, primary on PsiQuantum's Omega and QuiX's Carina. Swapping path for time-bin trades interferometer phase stability for delay-line loss, unaffordable on chip. It also caps fusion: passive linear-optical Bell measurement on a dual-rail qubit succeeds at 50%, at least 75% with unentangled ancillae [S][419]. Verification: no group has run a syndrome cycle using heralded loss as an erasure flag, so the advantage is a design argument, not a measurement.

## Actors & economics
**Who.**

| Organisation | Role | Country | What they do | Evidence |
|---|---|---|---|---|
| PsiQuantum | developer | US | Path-encoded qubits on Omega | [D][169] |
| Quandela | developer | FR | Photonic QPUs on quantum-dot sources | [C][G:QUANDELA-LUCY-HPC-2026-04] |
| QuiX Quantum | developer | NL | Carina core delivered to DLR, dual-rail encoded | [C][340] |
| Sparrow Quantum | supplier | DK | Only merchant single-photon source vendor | [P][342] |

**Money.**
2025-04-10 · Sparrow Quantum · Series A · EUR 21.5 M · lead undisclosed · closed [P][342]
2025-09-10 · PsiQuantum · Series E · USD 1 B at USD 7 B · BlackRock, Temasek · closed [C][G:PSIQ-1B-2025-09]
2026-07-22 · PsiQuantum · DARPA QBI Stage C expansion · USD 125 M · DARPA · announced [P][G:PSIQ-QBI-C-2026-07]

**Market & supply chain.** Sparrow is the only merchant source vendor, shipping 20–35% system efficiency against a 71.2% laboratory record [P][342], so every fusion architecture pays a multiplexing tax set by one supplier's yield. Pays for G1/G2, is PsiQuantum's G3–G4 substrate, and pays separately for G6 through QKD.

**IP & standards.** ORCA holds US 12,437,225 on linear-optical encoded GHZ measurements (granted 2025-10-07), the only photonic dual-rail family a dated search surfaced [G][407]; no computing-side standard exists.

**Roadmaps & track record.** PsiQuantum has published no hardware result since Omega, so 2026 progress is legible only through DARPA V&V [P][G:PSIQ-QBI-C-2026-07]. QuiX promised a universal machine for 2026 and delivered the core, not the machine [C][340]. Quandela missed its 2025 first-logical-qubit milestone, still targeting 50 by 2028 [R].

**Strategic reading.** Whoever cuts system-level loss wins the fusion race — likely whoever controls detector efficiency and source multiplexing, not whoever designs the encoding, which is free where its host is not. QKD monetises the same physics, so a fusion failure strands PsiQuantum and Quandela but not QKD.

## Outlook & open questions
Confirm by 2027: a hardware syndrome cycle consuming heralded loss as an erasure flag; absent that it stays theory. Best case 2029: a small fusion-based logical qubit; worst case, commercially real only in QKD. Open: can the 24-photon encoded resource state that the 2.7% threshold assumes be made at rate; can detector efficiency reach herald-trust levels at scale.

## References
[169] K. Alexander *et al.*, “A manufacturable platform for photonic quantum computing,” *Nature*, vol. 641, no. 8064, pp. 876–883, Feb. 2025, doi: [10.1038/s41586-025-08820-7](https://doi.org/10.1038/s41586-025-08820-7). [D]
[179] S. Bartolucci *et al.*, “Fusion-based quantum computation,” *Nat. Commun.*, vol. 14, Art. no. 912, Feb. 2023, doi: [10.1038/s41467-023-36493-1](https://doi.org/10.1038/s41467-023-36493-1). [arXiv:2101.09310](https://arxiv.org/abs/2101.09310). [S]
[264] M. C. Löbl, L. A. M. Pettersson, J. Dragašević, S. X. Chen, and O. A. D. Sandberg, “The subthreshold issue of fusion-based quantum computing,” [arXiv:2606.28490](https://arxiv.org/abs/2606.28490), Jun. 2026. [S]
[340] QuiX Quantum, “QuiX Quantum Secures €15 Million to Deliver First-Generation Universal Photonic Quantum Computer,” Jul. 10, 2025. [Online]. Available: https://www.quixquantum.com/news/quix-quantum-series-a [C]
[342] M. Abdel-Kareem, “Sparrow Quantum Secures €21.5M ($24M USD) in Series A Funding to Advance Photonic Quantum Chip Production,” Quantum Computing Report, Apr. 10, 2025. [Online]. Available: https://quantumcomputingreport.com/sparrow-quantum-secures-e21-5m-24m-usd-in-series-a-funding-to-advance-photonic-quantum-chip-production/ [P]
[407] ORCA Computing Limited, “Linear-optical encoded GHZ measurements and fault-tolerant quantum computation and communication,” Justia Patents, Oct. 7, 2025. [Online]. Available: https://patents.justia.com/patent/12437225 [G]
[418] J. Brendel, N. Gisin, W. Tittel, and H. Zbinden, “Pulsed Energy-Time Entangled Twin-Photon Source for Quantum Communication,” *Phys. Rev. Lett.*, vol. 82, no. 12, pp. 2594–2597, Mar. 1999, doi: [10.1103/PhysRevLett.82.2594](https://doi.org/10.1103/PhysRevLett.82.2594). [arXiv:quant-ph/9809034](https://arxiv.org/abs/quant-ph/9809034). [D]
[419] F. Ewert and P. van Loock, “3/4-Efficient Bell Measurement with Passive Linear Optics and Unentangled Ancillae,” *Phys. Rev. Lett.*, vol. 113, no. 14, Art. no. 140403, Sep. 2014, doi: [10.1103/PhysRevLett.113.140403](https://doi.org/10.1103/PhysRevLett.113.140403). [arXiv:1403.4841](https://arxiv.org/abs/1403.4841). [S]
[420] Toshiba Europe, “News Hub - The Latest Quantum Security News from Toshiba,” Toshiba Quantum Technology. [Online]. Available: https://www.toshiba.eu/quantum/news/ [C]
[1022] S. Bartolucci *et al.*, “Comparison of schemes for highly loss tolerant photonic fusion based quantum computing,” [arXiv:2506.11975](https://arxiv.org/abs/2506.11975), Jun. 2025. [S]
[1035] J. Mohan *et al.*, “Deterministic photon waveform adaptation for quantum connectivity,” [arXiv:2609.26889](https://arxiv.org/abs/2609.26889), Sep. 2026. [P]
[1045] D. Roux *et al.*, “Chip-to-chip entanglement distribution over 80-km multicore fiber link,” [arXiv:2604.26791](https://arxiv.org/abs/2604.26791), Apr. 2026. [D]
