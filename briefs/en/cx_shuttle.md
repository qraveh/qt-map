---
id: cx_shuttle
name: Spin shuttling (conveyor and bucket-brigade)
layer: "4 Connectivity / transport"
status: emerging
since: 2025
one_line: "Coherent transport of a spin qubit along a gate-defined conveyor, buying distance and layout sparsity with a dephasing budget rather than with wiring."
verdict: "Transport is no longer the limiting error in a shuttling circuit; the static exchange gates are. Demote if no 300 mm foundry conveyor link reaches 99% per 10 µm by end-2027."
updated: 2026-12-29
---

Λ = error-suppression factor per code-distance step; QBI = DARPA Quantum Benchmarking Initiative (Stage A concept → B R&D plan → C government V&V); G1–G7 = the report's goal classes (see Actors & economics).

## Identity & lineage

Conveyor-mode spin shuttling moves a single spin along a gate-defined channel on a travelling potential wave: overlapping clavier gates driven with fixed phase offsets by four sinusoids (eight two-tone), the carrier riding the moving minimum. Bucket-brigade shuttling needs one pulsed control per hop; a conveyor needs a control count set by the number of phases, not by distance. That is the node's whole economic case, and this brief is its price. Bluhm's group at RWTH Aachen and Forschungszentrum Jülich introduced it as the QuBus: 420 nm channel, four sinusoids, 99.42 ± 0.02% single-electron shuttling — charge, not spin [D][510]. Spin coherence at length followed at Delft [D][196].

The technology also covers bucket-brigade shuttling, in which a spin is handed from dot to dot by sequential gate pulses [P][898]. The hand-over can cross between planes as well as along one: in a germanium double quantum well, two wells separated by a 10 nm SiGe barrier, hole spins were shuttled coherently within each well and between the two [P][1036]. The tunnel coupling between the layers is fixed by that barrier and is weak, so an adiabatic transfer needs ramps of several microseconds, and the sub-microsecond ramps used for the coherent measurements carried over only part of the superposition [P][1036].

Attributes. **a — affinity:** fully fabricated, an electron in a lithographic ²⁸Si/SiGe well. **b — time:** ~2 × 10⁻⁷ s per 10 µm transit (cumulative, shuttled back and forth) [D][196]; entangling not applicable, this is transport. **c — readout:** none of its own, it borrows the register's charge sensor. **d — mobility:** transport, the node's entire function. **e — control:** no modality or placement of its own, one shared radio-frequency drive. **f — error as the code sees it:** coherent, dephasing and position-dependent rotations, no loss channel. **g — manufacturing:** CMOS, the same 300 mm line as the dots.

## Physics & limits

Gates at 180 nm pitch driven to 300 MHz make a moving confinement minimum; the carrier follows adiabatically at 36 m/s single-tone, 64 m/s two-tone [D][196]. Adiabaticity bounds transit time from below through orbital and valley splittings, spin coherence from above. Spin–orbit coupling and micromagnet gradients make transport a deterministic, position-dependent rotation — coherent, hence calibratable in principle — and motion also helps, Delft attributing the improved coherence of moving spins to motional averaging [D][193]. Charge noise and disorder pin the carrier and excite it at valley–orbit anticrossings [S][511]. Nothing thermodynamic bounds any of this, so the floor is materials: valley-splitting uniformity along a line, and charge noise. Moving it takes interface engineering, quieter gate stacks, echo during transport (in germanium, echo lifted the characteristic shuttle number from 64–77 to above 300 [D][512]) or confinement modulation [S][513]. Surface-code simulation gives a dephasing threshold of several percent and moderate overhead to ~1% error per shuttle [S][514] — forgiving, but conditional on gates and readout already sitting below threshold, which on spins they do not.

## Engineering state of the art

| Year | Figure | Who | Tag+key |
|---|---|---|---|
| 2021-08 | 420 nm conveyor, four controls, 99.42 ± 0.02% single-electron (charge) shuttling | RWTH Aachen | [D][510] |
| 2024-07-08 | Germanium holes, bucket-brigade: 99.97% per shuttle, basis states only, 312 µm effective | QuTech | [D][512] |
| 2025-06-09 | Conveyor: 10 µm effective (back and forth) in under 200 ns at 99.54 ± 0.03% spin fidelity | QuTech | [D][196][G:SHUTTLE-DELFT-2025-06] |
| 2026-05-06 | Controlled-phase gate between two *moving* spins: 98.86 ± 0.29%, 240 nm, 58 ns | QuTech | [D][193] |
| 2026-07-29 | Weight-four parity checks with a mobile ancilla on an effective five-qubit processor: parity-check accuracy 72.2(6)% (ZZZZ) and 67.0(7)% (XXXX); two-qubit gates 90–95%; shuttling fidelity 97.7(1)% per 1.2 µm round trip | QuTech | [D][349] |

The dominant error term is counter-intuitive: in the five-qubit parity device the limit is incoherent noise in the exchange interaction, dephasing during shuttling and idling being about a quarter of the total [D][349]. Transport has stopped being the worst thing in a shuttling circuit; the static gates are, and the route past 99% runs through changes to the device, the set-up and the gate stack, not faster conveyors. Typical-at-scale does not exist: every result above is on a research-fab heterostructure, and no conveyor link has been published on a 300 mm device.

Bucket-brigade hopping (a spin passed from dot to dot by sequential gate pulses, as opposed to conveyor-mode transport in a moving potential well) now crosses a two-dimensional array: in QuTech's 6×6 germanium hole-dot grid with one shared barrier gate, a spin crossed 26 dot-to-dot transitions over 5.2 µm, with lower bounds of 99.96 ± 0.01% per hop for basis states and 99.68 ± 0.04% for superpositions; the same shuttling tuned 30 of the 36 dots [P][898].

A conveyor now links two registers. In a germanium hole-spin device from QuTech the clavier gates of a 1.25 µm lane are connected on the chip, so the number of control terminals does not grow with the lane's length, and a spin crosses the 1.43 µm between dots of the two three-dot registers in about a hundred nanoseconds [D][1043]. At that speed the transfer is diabatic and spin–orbit coupling rotates the spin, so a calibrated recovery pulse follows each transfer; coherence decays over 15.08 ± 0.43 round trips, and Bell states shared between the registers reach 61.1–67.1% before correction for preparation, measurement and recovery errors [D][1043]. A move time quoted for such a link covers transport only, and has to say whether it is one way or a round trip.

## Manufacturing, materials & supply chain

Three overlapping gate layers at ~180 nm pitch over an enriched ²⁸Si/SiGe well, 7 nm thick at Delft [D][196] — nominally 300 mm-compatible, and the node's hard dependency is exactly that: uniform conveyor gates on a CMOS line. Dots need only resemble each other; a bus must be uniform along its whole length, because one pinning defect breaks the channel and a conveyor carries no redundancy. No yield or uniformity statistic has been published for conveyors, conspicuous beside Intel's 24,000-plus spin devices per wafer [D][199] and 96% tune-up yield on 232 devices of one wafer [D][766]. Supply: enriched ²⁸Si from a handful of isotope separators, the single point of failure the silicon-spin architecture already shares, and SiGe epitaxy and overlay at imec, Intel, GlobalFoundries and STMicroelectronics. Cost per bus is not quotable; no ECCN mapping of the quantum dual-use regime is asserted here.

## Control, readout & I/O burden

Four or eight shared radio-frequency lines drive an arbitrarily long bus, so line count scales with the number of buses, not with distance or stops served; a bucket-brigade link of equal reach needs one pulsed line per hop. Sparsity is what makes co-located electronics fit — the argument HRL's 4 K controller makes from the other end at ≤3.5 W and 366 DACs for 18 qubits [D][190][G:HRL-CRYOCMOS-4K-2026]. The node has no readout; a mobile ancilla is measured at a dedicated site [D][349]. Latency is not the binding constraint: 4 ns hops and 58 ns moving-spin gates sit two to three orders below spin readout at 1–100 µs, so shuttling does not lengthen the syndrome cycle. The walls: at 10³ qubits, channel uniformity on 300 mm; at 10⁴, phase calibration across thousands of drifting conveyors; at 10⁶, the dephasing budget — at 10⁻³ per µm, one micron of travel per syndrome extraction is affordable and one hundred is not.

## Role in the stack

The node belongs to the silicon and germanium quantum-dot spin architecture (Intel, Diraq, Quantum Motion, HRL under IBM, QuTech, Quobly). It requires gate-defined dot spins to move and a 300 mm CMOS foundry for uniform conveyor gates, and provides nothing downstream: its value is realised inside the architecture it serves, which is why it will never be sold as a product. It replaces static nearest-neighbour exchange, which costs no transport error; a shuttled link buys distance with a dephasing budget and a calibration burden, worth paying only when control and readout electronics must be interleaved among the qubits. The node sits far from the fabrication cluster it depends on, its physics set by disorder in research heterostructures and its economics by a 300 mm line it has never run on. Derived clock = sum of the syndrome round: gate layers + transport + readout + reset: transport contributes 2.0 × 10⁻⁷ s and gates 5.8 × 10⁻⁸ s each, so the architecture stays readout-limited at 8.5 × 10⁻⁶ s, readout 6.3 µs of it and reset 1 µs. Empty neighbouring slots: transport across a die boundary, and a link with in-flight leakage detection.

## Evidence — how the numbers were measured

The silicon figure comes from interleaved randomised benchmarking of a shuttle "gate" over a 10 µm effective path, shuttled back and forth [D][196]; the germanium figure from exponential fits to a characteristic shuttle number [D][512]. Different observables, routinely quoted side by side: 99.97% per shuttle in germanium is basis-state only, 99.54% in silicon a spin fidelity over a path. Benchmarking a shuttle also assumes twirlability, questionable for a deterministic position-dependent rotation, since motional averaging can flatten the benchmark below the physical error at any single point. Neither protocol reports leakage out of the valley or orbital subspace, and no shuttling result has been cycle- or mirror-benchmarked, so the correlated error a code would see is unmeasured. Conveyor transport is shown at charge level by RWTH Aachen, at spin level by Delft; the 10 µm figure has no independent replication as of 3 Sep 2026.

The germanium "99.97% per shuttle" [512] is a basis-state figure, not comparable with the silicon conveyor spin fidelity [196]. Not published: ARQUE Systems' funding round, amount and investors [515], its headcount, and for the five-qubit system that Jülich reports as integrated into its JUNIQ infrastructure the date of that step, acceptance data and gate fidelities [1088]; and yield, channel-uniformity or per-bus cost data for conveyor structures on any 300 mm line.

## Actors & economics

**Who.**

| Organisation | Role | Country | What exactly they do | Evidence |
|---|---|---|---|---|
| QuTech | research | NL | Every conveyor spin record: 10 µm effective shuttle, moving-spin gate, mobile ancilla | [D][193], [196], [349] |
| RWTH Aachen | research | DE | Invented conveyor mode; SpinBus architecture | [D][510][S][514] |
| Forschungszentrum Jülich | research | DE | Conveyor co-parent; hosts ARQUE's first system | [C][515] |
| ARQUE Systems | developer | DE | Sells patented shuttling paths; five-qubit computer integrated into Jülich's JUNIQ infrastructure (reported 2026-11-24) | [C][515], [C][1088] |
| IBM | developer | US | Acquired HRL: exchange-only silicon plus 4 K cryo-CMOS | [G][10] |
| Diraq | developer | AU | 300 mm silicon MOS with imec; sparse layouts underpin its cost claim | [D][189] |
| Quantum Motion | developer | UK | 22FDX CMOS, full-stack system at NQCC | [C][355] |
| imec | supplier | BE | 300 mm spin line; would fabricate any foundry conveyor | [D][189] |

**Money.**
- 2022-09 · ARQUE Systems · spin-off founded by Bluhm and three colleagues · undisclosed · Jülich, RWTH Aachen · announced [C][515]
- 2025-11-06 · DARPA QBI Stage B · eleven teams including Diraq, Quantum Motion · up to $15 M each · announced [G][65][G:QBI-STAGEB-2025-11]
- 2026-05-07 · Quantum Motion · Series C · $160 M · DCVC, Kembara · closed [C][355][G:QM-160M-2026-05]
- 2026-05-21 · Diraq · CHIPS letter of intent · up to $38 M · US Commerce · LOI [G][300][G:CHIPS-LOI-2026-05]
- 2026-06-03 · Quobly · Series A · €115 M · Bpifrance, SEALSQ, STMicroelectronics · closed [C][350][G:QUOBLY-115M-2026-06]
- 2026-07-23 · IBM · acquisition of HRL Laboratories · undisclosed · announced; closed 2026-08-26 [G][10][G:IBM-HRL-2026-07][G:IBM-HRL-CLOSED-2026-08]
- 2026-11-24 · Forschungszentrum Jülich, ARQUE Systems · project Q-STAR.NRW (to the end of 2029): a quantum computer of up to 200 qubits · about €35 M · federal funds under the Coal Regions Investment Act 90%, Jülich's 10% funded by North Rhine-Westphalia · announced [C][1088][G:QSTAR-NRW-2026-11]

Apart from the last line, none of these is financing for shuttling as such: it is a feature funded inside spin-qubit companies, not a fundable line item. ARQUE is the exception — its own funding undisclosed, its project with Jülich, a machine built on the shuttling process, paid from public funds [C][1088].

**Market & supply chain.** Nobody sells a shuttle. Enabling supply is 300 mm lithography and overlay, SiGe epitaxy, enriched ²⁸Si substrates and multi-channel waveform generation. G3 and G4 pay for it, since sparsity only earns its dephasing cost at code scale; G7 marginally, through the Jülich installation; G1 and G5 nothing.

**IP & standards.** The conveyor family originates with RWTH Aachen and Forschungszentrum Jülich; ARQUE commercialises a patented shuttling mechanism [C][515]. No dated family count from a named database exists for this node, so none is quoted, and no standards body covers spin transport.

**Roadmaps & track record.** (promised 2021-08 · conveyor as a scalable bus · status 2026-09-03: single-channel level only, never on a foundry wafer). (ARQUE Systems, promised 2026 · five-qubit shuttling processor at Jülich · status 2026-11-24: integrated into the JUNIQ infrastructure by Jülich's account, no acceptance data or gate fidelities published [C][515], [C][1088]). (Forschungszentrum Jülich and ARQUE Systems, promised 2026-11-24 · a quantum computer of up to 200 qubits in the project Q-STAR.NRW, which runs to the end of 2029 · status: funded, about €35 M [C][1088]). (QuTech, stated 2026-07 · two-qubit gates above 99% in the shuttling architecture through changes to the device, the set-up and the gate stack · status: two-qubit gates at 90–95%, weight-four parity checks at 72.2(6)% and 67.0(7)%, shuttling at 97.7(1)% per round trip [D][349]). (Diraq, promised 2026-08-27 · 150 k physical and 1 k logical qubits by 2029 · status: eight-qubit foundry device with one working pair, its own July release saying "thousands by 2029" [C][G:DIRAQ-FUNDING][G:DIRAQ-8Q-2026-07]). QuTech is the strongest actor here; ARQUE has a five-qubit system integrated at Jülich with no performance data published, and the only publicly funded successor; Diraq's numbers move faster than its devices.

**Strategic reading.** If the conveyor reaches foundry uniformity, the winners are the CMOS spin vendors whose thesis is density-through-sparsity — IBM with HRL, Diraq, Quantum Motion, Quobly — and the cryogenic control suppliers, since sparse lattices are what make co-located electronics fit. Losers: dense nearest-neighbour exchange architectures, and foundries selling dot uniformity rather than line uniformity. Bargaining power sits with the 300 mm lines and the enriched-silicon suppliers; a transport primitive with no standalone product will be absorbed as an IP position, which is what the Aachen and Jülich patents already are.

## Outlook & open questions

Falsifiable milestones for 12–24 months. Confirm: a conveyor spin link on a 300 mm foundry device at ≥99% per 10 µm by 2027-09; two-qubit gates above 99% in a shuttling processor, the level that the Delft authors say changes to the device, the set-up and the gate stack should make possible [D][349]; independent replication by a group other than Delft. Demote: if shuttled-ancilla parity stays below ~90% through 2027 (it stood at 72.2(6)% and 67.0(7)% in 2026 [D][349]), the sparse-architecture argument loses its only experimental leg; or if valley-splitting variation along channels proves irreducible on foundry material. Best case by 2029, a distance-3 to distance-5 surface-code patch on a sparse spin lattice with shuttled syndrome extraction; worst case, shuttling stays a Delft and Aachen speciality on research heterostructures.

Open questions. (1) Is benchmarking of a shuttle a meaningful fidelity, or an artefact of motional averaging? (2) Does motional averaging survive foundry-level charge disorder, or invert into pinning? (3) What is the leakage rate at valley anticrossings? (4) Can conveyor phase calibration be automated across thousands of buses? (5) Can a spin cross a die boundary? Watch: any 300 mm shuttling result from imec, Intel, GlobalFoundries or STMicroelectronics; ARQUE's acceptance data at Jülich; QuTech's follow-up to the weight-four parity device.

## References
[10] IBM, “IBM to Acquire HRL Laboratories to Power the Future of Quantum,” Jul. 23, 2026. [Online]. Available: https://newsroom.ibm.com/2026-07-23-ibm-to-acquire-hrl-laboratories-to-power-the-future-of-quantum [G]
[65] DARPA, “Stage B selection,” Nov. 6, 2025. [Online]. Available: https://www.darpa.mil/research/programs/quantum-benchmarking-initiative/stage-b-selection [G]
[189] P. Steinacker *et al.*, “Industry-compatible silicon spin-qubit unit cells exceeding 99% fidelity,” *Nature*, vol. 646, no. 8083, pp. 81–87, Sep. 2025, doi: [10.1038/s41586-025-09531-9](https://doi.org/10.1038/s41586-025-09531-9). [D]
[190] Members of the HRL Quantum Team and Collaborators, “A digitally controlled silicon quantum processing unit,” [arXiv:2604.16216](https://arxiv.org/abs/2604.16216), Apr. 2026. [D]
[193] Y. Matsumoto *et al.*, “Two-qubit logic and teleportation with mobile spin qubits in silicon,” *Nature*, vol. 653, no. 8114, pp. 391–397, May 2026, doi: [10.1038/s41586-026-10423-9](https://doi.org/10.1038/s41586-026-10423-9). [D]
[196] M. De Smet *et al.*, “High-fidelity single-spin shuttling in silicon,” *Nat. Nanotechnol.*, vol. 20, no. 7, pp. 866–872, Jun. 2025, doi: [10.1038/s41565-025-01920-5](https://doi.org/10.1038/s41565-025-01920-5). [D]
[199] H. C. George *et al.*, “12-spin-qubit arrays fabricated on a 300 mm semiconductor manufacturing line,” *Nano Lett.*, vol. 25, no. 2, pp. 793–799, Dec. 2024, doi: [10.1021/acs.nanolett.4c05205](https://doi.org/10.1021/acs.nanolett.4c05205). [arXiv:2410.16583](https://arxiv.org/abs/2410.16583). [D]
[300] National Institute of Standards and Technology, “Department of Commerce Announces Letters of Intent With 9 Companies for $2 Billion to Accelerate U.S. Leadership in Quantum Computing,” NIST News, May 21, 2026. [Online]. Available: https://www.nist.gov/news-events/news/2026/05/department-commerce-announces-letters-intent-9-companies-2-billion [G]
[349] B. Undseth *et al.*, “Weight-four parity checks in a spin-shuttling architecture,” *Nature*, vol. 655, no. 8125, pp. 1160–1166, Jul. 2026, doi: [10.1038/s41586-026-10766-3](https://doi.org/10.1038/s41586-026-10766-3). [D]
[350] Quobly, “Quobly secures €115 million Series A to bring silicon-based quantum computers to market,” Jun. 3, 2026. [Online]. Available: https://www.quobly.io/press-releases/quobly-secures-e115-million-series-a-to-bring-silicon-based-quantum-computers-to-market [C]
[355] Quantum Motion, “Quantum Motion Raises $160 Million Series C to Deliver Quantum Computing's "Transistor Moment,” May 7, 2026. [Online]. Available: https://quantummotion.com/quantum-motion-raises-160-million-series-c-to-deliver-quantum-computings-transistor-moment/ [C]
[510] I. Seidler *et al.*, “Conveyor-mode single-electron shuttling in Si/SiGe for a scalable quantum computing architecture,” [arXiv:2108.00879](https://arxiv.org/abs/2108.00879), Aug. 2021. [D]
[511] N. Ciroth *et al.*, “Numerical simulation of coherent spin-shuttling in a QuBus with charged defects,” [arXiv:2512.03588](https://arxiv.org/abs/2512.03588), Dec. 2025. [S]
[512] F. van Riggelen *et al.*, “Coherent spin qubit shuttling through germanium quantum dots,” *Nat. Commun.*, vol. 15, Art. no. 5716, Jul. 2024, doi: [10.1038/s41467-024-49358-y](https://doi.org/10.1038/s41467-024-49358-y). [D]
[513] D. Q. L. Nguyen, M. Rimbach-Russ, and S. Bosco, “Suppressing spin qubit decoherence during shuttling via confinement modulation,” [arXiv:2605.00611](https://arxiv.org/abs/2605.00611), May 2026. [S]
[514] B. Yenilen, A. Sala, H. Bluhm, M. Müller, and M. Rispler, “Performance of the spin qubit shuttling architecture for a surface code implementation,” *Quantum*, vol. 10, Art. no. 2219, Sep. 2026, doi: [10.22331/q-2026-09-30-2219](https://doi.org/10.22331/q-2026-09-30-2219). [arXiv:2503.10601](https://arxiv.org/abs/2503.10601). [S]
[515] Forschungszentrum Jülich, “Jülich-Aachen Start-up Paves the Way for Scalable Quantum Computers,” fz-juelich.de, Apr. 8, 2026. [Online]. Available: https://www.fz-juelich.de/en/news/archive/press-release/2026/julich-aachen-start-up-arque-systems [C]
[766] S. F. Neyens *et al.*, “Probing single electrons across 300-mm spin qubit wafers,” *Nature*, vol. 629, no. 8010, pp. 80–85, May 2024, doi: [10.1038/s41586-024-07275-6](https://doi.org/10.1038/s41586-024-07275-6). [D]
[898] A. S. Ivlev *et al.*, “Sparse qubit operation in a 6×6 quantum dot array,” [arXiv:2610.07683](https://arxiv.org/abs/2610.07683), Oct. 2026. [P]
[1036] D. Denora *et al.*, “A Vertically Stacked Semiconductor Spin Qubit Array,” [arXiv:2612.15143](https://arxiv.org/abs/2612.15143), Dec. 2026. [P]
[1043] Z. Ademi *et al.*, “Distributing entanglement between distant semiconductor qubit registers using a shared-control shuttling link,” [arXiv:2510.26860](https://arxiv.org/abs/2510.26860), Oct. 2025. [D]
[1088] Forschungszentrum Jülich, “35 Million Euros for Next-Generation Scalable Quantum Computer,” fz-juelich.de, Nov. 24, 2026. [Online]. Available: https://www.fz-juelich.de/en/news/archive/press-release/2026/35-million-euros-for-next-generation-scalable-quantum-computer [C]
