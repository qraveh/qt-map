---
id: photon
name: Single photon (discrete variable)
layer: "1 Carrier"
status: demonstrated
since: 2001
one_line: "A qubit carried by one optical quantum in path, time-bin or polarisation modes; entangling is probabilistic and the dominant error is loss."
verdict: "Best component metrics of any platform, worst system result: no error-corrected photonic logical qubit exists as of 2026-09-03 and loss sits 20–24× above threshold."
updated: 2026-12-28
---

Λ = error-suppression factor per code-distance step; QBI = DARPA Quantum Benchmarking Initiative (Stage A concept → B R&D plan → C government V&V); G1–G7 = the report's goal classes (see Actors & economics).

## Identity & lineage

A discrete-variable photonic qubit encodes one bit in which of two optical modes a single quantum occupies — two waveguides (path/dual-rail), two time slots, or two polarisations. Nothing in it decoheres: at 1550 nm the quantum carries 0.8 eV, four orders above room-temperature thermal energy, so there is no T1 and no T2. The photon either arrives intact or does not, so the dominant error model is erasure with known location and the problem is transport, not isolation. Dual-rail as an error-suppressing encoding dates to Chuang and Yamamoto (1995); the platform starts with Knill, Laflamme and Milburn (2001), who proved linear optics, single-photon detection and feed-forward universal — at the price of making every two-qubit interaction probabilistic [D][337][G:DUALRAIL-LINEAGE].

Attributes, from the graph record:
- **a — affinity:** 0.25, near the fabricated end; the photon is natural, the mode defining the qubit is lithography.
- **b — time, entangling:** 10⁻⁷ s per layer, heralded — fusion succeeds with probability ≤ 1/2 unless boosted.
- **c — readout:** single-photon detection, ~10⁻⁸ s, destructive, no mid-circuit measurement.
- **d — mobility:** flying; transport is free, standing still is what costs.
- **e — control:** electro-optic, driven from room temperature though the chip sits near 2 K.
- **f — error structure:** loss, seen by the code as erasure.
- **g — manufacturing:** photonic integrated circuit.

## Physics & limits

Two indistinguishable photons meeting on a beamsplitter bunch, and detecting the right output pattern projects the remaining modes into an entangled state. Because the projection succeeds only sometimes, a fusion network must over-attempt and repair failures with redundancy in the resource state.

The floor is a loss budget and every element spends against it. In Omega: fibre-to-chip 52 ± 12 mdB, splitter 0.5 ± 0.2 mdB, barium-titanate switch 100 mdB insertion, single-mode SiN 1.8 ± 0.2 dB/m (0.5 dB/m multimode) [D][169][G:PSIQ-OMEGA-METRICS-2025]. Theory tolerates 2.7% per-photon loss with {2,2}-encoded 6-ring resource states of 24 photons [S][179], up to 17.4% with adaptive fusion on 168-photon states nobody can build [S][1022]. A photon crossing thirty switches has spent 3 dB — half of itself. Xanadu, on the continuous-variable side but with the same optics, quantifies the gap: 24.1× above threshold in 2026, targeting 1.0× in 2030 [C][178][G:XANADU-SPAC-2026-03].

The standard fix for probabilistic sources costs the budget it protects: spontaneous four-wave mixing (SFWM) must run at ~1% heralding probability to suppress multi-photon events, so near-determinism needs multiplexing depth around ten — ten times the switches at 100 mdB each. Deterministic quantum-dot sources break that circle, which is why 71.2% system efficiency, first above the 2/3 loss-tolerance threshold, is the most consequential source number on record [D][170]. Secondary failure modes: distinguishability (mismatch degrades HOM visibility and appears as Pauli rather than erasure error), multi-photon contamination, dark counts, and feed-forward latency — the photon waits in delay while a classical decision is made, and delay is loss.

Loss before the first lens cannot be recovered downstream, and extraction near unity is no longer peculiar to quantum dots: a single dibenzoterrylene molecule in a planar metallo-dielectric antenna at about 1.4 K sends (99.5 ± 12.5) million photons per second into an NA = 0.77 lens at (97 ± 2)% collection efficiency, about 91% per pulse over its full spectrum. The indistinguishable part is smaller: (91.2 ± 2.3)% indistinguishability holds only on the filtered zero-phonon line, which carries about a third of the emission [P][887].

Temporal mismatch between sources is becoming correctable in hardware rather than only by lossy filtering. A cold-⁸⁷Rb quantum memory (Welinq) stored a pulse and read it out into a programmed waveform, tuning the output bandwidth from 0.018 to 26 MHz for a 5.4 MHz input and raising the overlap with the 4.1 µs waveform of an ion-cavity photon from about 9% to 79.7(2)% and 82.3(2)% for two input shapes, at 86–87% storage-and-retrieval efficiency [P][1035]. The data were taken with weak coherent pulses of about one photon on average, not with single photons.

## Engineering state of the art

**Records timeline**

| Year | Figure | Who | Tag+key |
|---|---|---|---|
| 2023-11 | QD source system efficiency 71.2% — first above the 2/3 threshold | USTC (Ding et al.) | [D][170] |
| 2025-02 | Omega: purity 99.5%, HOM 99.5%, fusion Bell 99.22 ± 0.12%, chip-to-chip Bell 99.72 ± 0.04% over 42 m, on-chip SNSPD median efficiency 93.4%, ~2 K, 300 mm | PsiQuantum / GlobalFoundries | [D][169] |
| 2025 | Commercial QD source S1: 55.3% system efficiency, 26.2 MHz detected rate | Sparrow Quantum | [D][338] |
| 2025-10 | 12-qubit Belenos/Lucy delivered to CEA TGCC | Quandela | [C][176] |
| 2026 | QD source S3: raw HOM visibility 97.1 ± 0.1%, purity 99.9 ± 0.1% | Sparrow Quantum | [D][338] |
| 2026-05 | Gaussian boson sampling on squeezed light, 3,050 photon clicks | USTC (Jiuzhang 4.0) | [D][175] |
| 2026-07 | Core hardware of Carina, a universal MBQC system (no qubit count published), delivered to DLR QCI | QuiX Quantum | [C][177] |

Best-demonstrated and typical-at-scale are further apart here than on any other platform: component fidelities are excellent, the largest fielded universal DV machine is twelve qubits [C][176], and no error-corrected photonic logical qubit exists as of 2026-09-03: what has run is an encoding without correction — two logical qubits of a four-qubit error-detecting code on the spatial modes of two entangled photons, with errors introduced on purpose, runs with a detected error discarded and photon loss left out (USTC, 2022) [D][1082]. The dominant error term is not a fidelity but per-photon survival through the switch network.

## Manufacturing, materials & supply chain

Foundry detail belongs to the photonic-IC brief; specific to the carrier is that two incompatible source technologies compete. **SFWM** in SiN or Si rings is monolithic with the circuit, CMOS-compatible, III-V-free and runs at 2 K beside the detectors, but is probabilistic and buys determinism with multiplexing switches (PsiQuantum, Xanadu, QuiX). **Quantum dots** (InAs/GaAs in photonic-crystal waveguides) are near-deterministic — 71.2% in the lab [D][170], 55.3% shipped, 20–35% typical [D][338] — but need ~4 K, emit near 900–950 nm rather than telecom, grow at random positions and energies (a yield problem), and must be heterogeneously integrated (Quandela, Sparrow).

Single points of failure: one 300 mm line of record [C][G:GF-QTS-2026-05]; one merchant deterministic-source vendor [D][338]; a switch base on two small thin-film-lithium-niobate suppliers [P][G:TFLN-FUNDING-2024-09]. No vendor publishes a per-qubit cost or system price. Export exposure runs through the September 2024 US quantum controls and the EU dual-use list; the exact classification of single-photon sources is unverified.

## Control, readout & I/O burden

Drivers are room-temperature electro-optics and the chip sits at ~2 K, where a cryoplant has roughly a thousand times the cooling capacity available at 10 mK — the platform's real scaling advantage. The wall is channel count and latency, not power. Every operation ends in destructive detection, so channels scale with mode count: 10³ modes is ordinary cryogenic wiring, 10⁴ needs multiplexed readout, 10⁶ needs something like the row-column architecture behind the 400,000-pixel SNSPD camera [D][339] plus decision logic inside the cryostat. At 0.5 dB/m multimode SiN, holding a photon 100 ns costs ~20 m of waveguide and 10 dB, so feed-forward must be nanosecond-class. QuiX names fast feed-forward, with sources, as the two problems its 2026 system must solve [C][340].

## Role in the stack

The node sits on the fusion-based photonic architecture (PsiQuantum, Quandela, QuiX) and is the alternate carrier of the boson sampler architecture. It requires the photonic-IC foundry for sources and waveguides, and provides photons to linear-optical fusion, the resource-state generator (RSG), time-bin and path encodings, and single-photon detection. It replaces continuous-variable squeezed light; switching costs the whole stack — different sources, homodyne rather than click detection, GKP rather than fusion codes. Derived clock = sum of the syndrome round: gate layers + transport + readout + reset: none is defined, the architecture being measurement-driven; the native 1.0×10⁻⁷ s clock stands instead, and multiplexing and fusion retries set the effective logical rate. Empty neighbouring slots are conspicuous: no deterministic photon–photon gate, no photonic memory good enough for multiplexing at scale (ORCA's rubidium hollow-core fibre is the only commercial attempt), no non-destructive mid-circuit measurement.

## Evidence — how the numbers were measured

HOM visibility, g²(0) by Hanbury Brown–Twiss, and fusion Bell fidelity by tomography on coincidence-post-selected data are the standard instruments. What they do not capture is loss: nearly every photonic fidelity is conditioned on the photons having been detected, so the error that dominates the machine is divided out of the number describing it. "Fusion Bell fidelity 99.22%" and "24× above the loss threshold" describe the same optics; treating the first as the platform's error rate mis-ranks it by two orders of magnitude.

Conflicts. (i) The main report's 0.5 dB/m is the multimode figure; single-mode SiN in Omega is 1.8 ± 0.2 dB/m [D][169][G:PSIQ-OMEGA-METRICS-2025] — both used here, labelled. (ii) QD efficiency 71.2% (lab) vs 55.3% (shipped) vs 20–35% (typical) is a lab-to-product gap; use the product figure [D][170], [338]. (iii) Jiuzhang 4.0's advantage is contested by loss-exploiting classical spoofing [D][175]. (iv) Sparrow's "highest HOM visibility to date" is an unreplicated vendor claim [D][338]. Omega has never been independently reproduced.

Theory has since narrowed the room for a sampling advantage under loss. For single-photon (Fock-state) boson sampling on Haar-random interferometers, a classical sampler runs in polynomial time at any fixed loss rate, however small, for every mode number M ≥ n and with all output collisions included, so a dilute mode count does not restore hardness; hardness is known to survive only where the mean number of lost photons grows no faster than log n, and the range between stays open [S][1019]. An independent result reaches the same conclusion under thermal loss and adds the layered case: with a fixed transmissivity per layer and a depth growing as log m, simulation takes polynomial time whenever the ideal output distribution is polynomially flat [S][1018]. Both bounds are asymptotic and average-case: neither shows that a given experiment can be spoofed, and the first states that structured interferometers such as Jiuzhang 4.0's lie outside it.

PsiQuantum's $31.8 M Stage C award is dated 2025-09 in some sources and placed inside a July 2026 package in others; the $125 M expansion date (2026-07-22) is firm. ORCA Computing's funding is known only as a secondary range (~£8–15 M Series A plus 2023–24 capital). Not published: the exact date and instrument mix (equity, loan or grant) of the A$940 M Australian commitment to PsiQuantum, beyond the total and the two governments [183]; Sparrow Quantum's Series A lead investor and cumulative funding; a primary release, cumulative total or valuation for ORCA Computing; the ECCN of single-photon sources and detectors under the September 2024 US quantum rule; and Quandela's cumulative funding, or any 2025–26 round after its €50 M of 2023-11-07.

## Actors & economics

**Who.**

| Organisation | Role | Country | What exactly they do | Evidence |
|---|---|---|---|---|
| PsiQuantum | developer | US / AU | Fusion-based DV on 300 mm GlobalFoundries; Omega chipset; Brisbane, Chicago | [D][169][G:PSIQ-QBI-C-2026-07] |
| Quandela | developer | FR | QD sources plus own processors; 12-qubit Lucy at CEA | [C][176][G:QBI-QBIT-2026] |
| QuiX Quantum | developer | NL | Universal MBQC photonic processors; Carina at DLR | [C][177][C][340] |
| ORCA Computing | developer | UK | Time-bin boson sampling with Rb memory; nine PT-1 units fielded | [P][341] |
| Xanadu | developer | CA | CV/squeezed route — the in-platform substitution threat | [C][178][G:XANADU-SPAC-2026-03] |
| Sparrow Quantum | supplier | DK | Merchant deterministic QD single-photon source chips | [D][338][P][342] |
| USTC (Pan group) | research | CN | Jiuzhang boson sampling (squeezed light); best QD source efficiency on record | [D][170][D][175] |
| Photonic Inc. | developer (adjacent) | CA | T centres in silicon: spin–photon interface, telecom-band links | [P][186][G:PHOTONIC-200M-2026-05] |
| GlobalFoundries | supplier | US | 300 mm photonic quantum manufacturing, integrated SNSPD | [C][G:GF-QTS-2026-05] |
| DARPA | funder | US | QBI Stage A/B/C and US2QC validation money | [G:QBI-STAGEB-2025-11] |
| CEA/GENCI, DLR QCI | users | FR / DE | Buy and host photonic systems for HPC centres | [C][176][C][177] |

**Money.**
- 2023-11-07 · Quandela · round, €50 M · Serena, Crédit Mutuel Innovation, EIC Fund, Bpifrance, OMNES, Quantonation; France 2030 · closed [C][343]
- 2024-04 · PsiQuantum · Australian federal + Queensland commitment, A$940 M · definitive [P][183]
- 2025-04-10 · Sparrow Quantum · Series A, €21.5 M ($24 M) · lead undisclosed · closed [P][342]
- 2025-07-10 · QuiX Quantum · Series A, €15 M · Invest-NL and EIC Fund co-lead; PhotonVentures, Oost NL, FORWARD.one · closed [C][340]
- 2025-09-10 · PsiQuantum · Series E, $1 B at $7 B · BlackRock, Temasek, Baillie Gifford · closed [G:PSIQ-1B-2025-09]
- 2025-09 · PsiQuantum · DARPA QBI Stage C via US2QC, $31.8 M · announced [P][181]
- 2026-05-12 · Photonic Inc. · round, $200 M at $2 B, $350 M cumulative · Microsoft among returning investors · closed [P][186]
- 2026-05-21 · PsiQuantum · CHIPS letter of intent, $100 M · US Dept of Commerce · LOI, non-binding [G:CHIPS-LOI-2026-05]
- 2026-06-16 · Quandela · DARPA QBI/QBIT Stage A selection · amount undisclosed · announced [G:QBI-QBIT-2026]
- 2026-06-19 · Sparrow Quantum · EuroHPC Grand Challenge (EU-SCALE), €300,000 · EuroHPC JU · in preparation [P][342]
- 2026-07-22 · PsiQuantum · DARPA QBI Stage C expanded agreement, $125 M · announced [G:PSIQ-QBI-C-2026-07]

**Market & supply chain.** The enabling layer is thin: one merchant 300 mm quantum-photonics offering [C][G:GF-QTS-2026-05], one merchant deterministic-source vendor [D][338], a switch base on two small TFLN suppliers [P][G:TFLN-FUNDING-2024-09], with open-access European capacity under PIXEurope (~EUR 400 M, 2024-11-24) [G:PIXEUROPE-2024-11]. Unit economics are unquotable: Quandela's machines for OVHcloud and CEA, QuiX's for DLR and the nine ORCA PT-1 units all sold at undisclosed value. G6 pays today, photons being the only carrier that moves; G1 and G5 pay marginally via sampling and optimisation demos; G4 is the whole PsiQuantum and Quandela thesis but is funded by governments, not customers; G3 pays photonics nothing, there being no logical qubit to sell.

**IP & standards.** The one dated grant surfaced is ORCA Computing US 12,437,225, "Linear-optical encoded GHZ measurements and fault-tolerant quantum computation and communication", filed 2023-10-16, granted 2025-10-07 [G:ORCA-DUALRAIL-PATENT-2025]. No dated patent count from a named database was obtained. Open-source stacks are vendor-led (Quandela's Perceval, Xanadu's PennyLane); no photonic interoperability standard exists.

**Roadmaps & track record.** PsiQuantum (promised 2024-04 · for end-2027 · commercially useful Brisbane machine; status: site moved to Moreton Bay Central, groundbreaking slipped to 2026-06, cryoplant delivery due 2H 2027 [C][G:PSIQ-GROUNDBREAKING-2026-06], no 2026 hardware publication) — the money and DARPA validation are real, the date is not. Quandela (promised · for 2025 · first logical qubit; missed) and (promised · for 2028 · 50 logical qubits; pending) — ships machines on schedule, misses fault-tolerance milestones. QuiX (promised 2025-07 · for 2026 · first-generation universal computer; status: Carina delivered 2026-07, commissioning pending) — credible on delivery, unproven on universality. ORCA (promised · for 2026 · PT-3; launched 2026-10-15 at Digital Realty's Innovation Lab, London — delivered, figures unpublished) — ships units, but non-universal ones. Xanadu (promised 2026-08-31 · for 2028–31 · fault tolerance 2028–29, 1,000+ logical by 2031) — the only photonic roadmap publishing its distance from threshold.

**Strategic reading.** If DV photonics works, value migrates to the fab, the detector base and whoever owns the low-loss switch; the loser is the cryogenic-electronics complex around millikelvin qubits, because 2 K is cheap. Substitution threats sit inside photonics as much as outside: CV/GKP (Xanadu) and spin–photon hybrids (Photonic Inc.) both claim to sidestep probabilistic sources, while atoms and ions already have logical qubits — so photonics must win on manufacturing volume, not physics. Bargaining power sits with the foundry and the few firms able to make a deterministic source; no platform vendor gains leverage until one shows an encoded qubit.

## Outlook & open questions

**Confirm** if PsiQuantum publishes a fusion-network result with measured end-to-end loss, or DARPA advances it past Stage C; if QuiX commissions Carina and runs a universal feed-forward MBQC circuit by mid-2027; if any group demonstrates an encoded photonic qubit with measured suppression of the hardware's own errors, photon loss included. **Demote** if there is no PsiQuantum hardware publication by end-2027 while Brisbane slips again; if Quandela reaches end-2027 without one logical qubit while holding a 50-logical-by-2028 target; if PT-3's modes, loops and loss stay unpublished through 2027.

Best case 2029: deterministic sources above 70% system efficiency on a foundry PIC, switch loss below 50 mdB, a first error-corrected photonic logical qubit, a utility-scale machine in commissioning. Worst case 2029: loss within 3× of today, no error-corrected logical qubit, the computing claim migrating to spin–photon hybrids while photonics consolidates into networking.

Open questions. (1) Can QD sources be integrated at foundry scale without breaking the 2 K budget or abandoning telecom wavelengths? (2) Is there a feed-forward technology whose optical delay costs less loss than the multiplexing it enables? (3) How much loss is heralded rather than silent? (4) Why has PsiQuantum published nothing since Omega? (5) Do RSGs scale sub-linearly in switch count?

## References
[169] K. Alexander *et al.*, “A manufacturable platform for photonic quantum computing,” *Nature*, vol. 641, no. 8064, pp. 876–883, Feb. 2025, doi: [10.1038/s41586-025-08820-7](https://doi.org/10.1038/s41586-025-08820-7). [D]
[170] X. Ding *et al.*, “High-efficiency single-photon source above the loss-tolerant threshold for efficient linear optical quantum computing,” [arXiv:2311.08347](https://arxiv.org/abs/2311.08347), Nov. 2023. [D]
[175] H.-L. Liu *et al.*, “Gaussian boson sampling with 1,024 squeezed states in 8,176 modes,” *Nature*, vol. 653, no. 8115, pp. 687–692, May 2026, doi: [10.1038/s41586-026-10523-6](https://doi.org/10.1038/s41586-026-10523-6). [arXiv:2508.09092](https://arxiv.org/abs/2508.09092). [D]
[176] Quandela, “Quandela delivers Lucy, the most advanced photonic quantum computer worldwide, to EuroHPC and GENCI at CEA's TGCC,” Oct. 23, 2025. [Online]. Available: https://www.quandela.com/about-us/newsroom/quandela-delivers-lucy-the-most-advanced-photonic-quantum-computer-worldwide-to-eurohpc-and-genci-at-ceas-tgcc/ [C]
[177] QuiX Quantum, “QuiX Quantum Delivers Carina Core Hardware Platform to DLR QCI, Advancing Europe's Universal Photonic Quantum Computing Roadmap,” Jul. 14, 2026. [Online]. Available: https://www.quixquantum.com/news/quix-quantum-delivers-carina-core-hardware-platformto-dlr-qci [C]
[178] Xanadu Quantum Technologies Limited, “Xanadu Charts Path to Over 1,000 Logical Qubits by 2031,” GlobeNewswire, Aug. 31, 2026. [Online]. Available: https://www.globenewswire.com/news-release/2026/08/31/3353211/0/en/xanadu-charts-path-to-over-1-000-logical-qubits-by-2031.html [C]
[179] S. Bartolucci *et al.*, “Fusion-based quantum computation,” *Nat. Commun.*, vol. 14, Art. no. 912, Feb. 2023, doi: [10.1038/s41467-023-36493-1](https://doi.org/10.1038/s41467-023-36493-1). [arXiv:2101.09310](https://arxiv.org/abs/2101.09310). [S]
[181] M. Abdel-Kareem, “PsiQuantum Secures $125 Million Expanded Agreement with DARPA under QBI Program,” Quantum Computing Report, Jul. 22, 2026. [Online]. Available: https://quantumcomputingreport.com/psiquantum-secures-125-million-expanded-agreement-with-darpa-under-qbi-program/ [P]
[183] D. Van Boom, “PsiQuantum ditches Brisbane Airport plan in bid to break ground on supercomputer,” Forbes Australia, May 20, 2026. [Online]. Available: https://www.forbes.com.au/news/innovation/psiquantums-stalled-quantum-plant-to-break-ground-after-location-switch/ [P]
[186] M. Abdel-Kareem, “Photonic Inc. Reaches $2B Valuation with $200M Final Close,” Quantum Computing Report, May 12, 2026. [Online]. Available: https://quantumcomputingreport.com/photonic-inc-reaches-2b-valuation-with-200m-final-close/ [P]
[337] E. Knill, R. Laflamme, and G. Milburn, “Efficient Linear Optics Quantum Computation,” *Nature*, vol. 409, pp. 46–52, Jun. 2000, doi: [10.1038/35051009](https://doi.org/10.1038/35051009). [arXiv:quant-ph/0006088](https://arxiv.org/abs/quant-ph/0006088). [D]
[338] J. C. Loredo *et al.*, “Deterministic quantum dot single-photon sources: operational principles and state-of-the-art specifications,” *Appl. Phys. Rev.*, vol. 13, no. 1, Mar. 2026, doi: [10.1063/5.0316046](https://doi.org/10.1063/5.0316046). [arXiv:2511.23232](https://arxiv.org/abs/2511.23232). [D]
[339] B. G. Oripov *et al.*, “A superconducting nanowire single-photon camera with 400,000 pixels,” *Nature*, vol. 622, no. 7984, pp. 730–734, Oct. 2023, doi: [10.1038/s41586-023-06550-2](https://doi.org/10.1038/s41586-023-06550-2). [D]
[340] QuiX Quantum, “QuiX Quantum Secures €15 Million to Deliver First-Generation Universal Photonic Quantum Computer,” Jul. 10, 2025. [Online]. Available: https://www.quixquantum.com/news/quix-quantum-series-a [C]
[341] M. Ivezic, “ORCA Computing,” PostQuantum.com, May 22, 2025. [Online]. Available: https://postquantum.com/quantum-computing-companies/orca-computing/ [P]
[342] M. Abdel-Kareem, “Sparrow Quantum Secures €21.5M ($24M USD) in Series A Funding to Advance Photonic Quantum Chip Production,” Quantum Computing Report, Apr. 10, 2025. [Online]. Available: https://quantumcomputingreport.com/sparrow-quantum-secures-e21-5m-24m-usd-in-series-a-funding-to-advance-photonic-quantum-chip-production/ [P]
[343] Quandela, “Quandela secures €50 million to support international expansion,” Nov. 7, 2023. [Online]. Available: https://www.quandela.com/about-us/newsroom/quandela-secures-e50-million-to-support-international-expansion/ [C]
[887] S. Luo *et al.*, “100 million photons per second from a single organic molecule,” [arXiv:2609.29736](https://arxiv.org/abs/2609.29736), Sep. 2026. [P]
[1018] A. Angrisani and H. Mhiri, “Polynomial-time classical simulation of boson and fermion sampling under thermal loss,” [arXiv:2611.08444](https://arxiv.org/abs/2611.08444), Nov. 2026. [S]
[1019] Y. Lim, “Boson sampling is fragile to loss,” [arXiv:2611.01434](https://arxiv.org/abs/2611.01434), Nov. 2026. [S]
[1022] S. Bartolucci *et al.*, “Comparison of schemes for highly loss tolerant photonic fusion based quantum computing,” [arXiv:2506.11975](https://arxiv.org/abs/2506.11975), Jun. 2025. [S]
[1035] J. Mohan *et al.*, “Deterministic photon waveform adaptation for quantum connectivity,” [arXiv:2609.26889](https://arxiv.org/abs/2609.26889), Sep. 2026. [P]
[1082] K. Sun *et al.*, “Optical demonstration of quantum fault-tolerant threshold,” *Light Sci. Appl.*, vol. 11, no. 1, Art. no. 203, Jul. 2022, doi: [10.1038/s41377-022-00891-9](https://doi.org/10.1038/s41377-022-00891-9). [arXiv:2012.08927](https://arxiv.org/abs/2012.08927). [D]
