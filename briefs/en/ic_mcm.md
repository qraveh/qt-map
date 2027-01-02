---
id: ic_mcm
name: Multi-chip modules / l-couplers (same cryostat)
layer: "9 Interconnect"
status: emerging
since: 2025
one_line: Splitting a superconducting processor across several dies inside one cryostat, joined by bump-bonded chiplet links or metre-scale superconducting l-couplers.
verdict: Chiplet tiling ships and costs fidelity — 99.5% at four chiplets, 99.1% at twelve; l-couplers reach a 94.75% mean distant CZ between two 120-qubit processors (best link 96.42%, Oct 2026 preprint). Demote if no two-module entangling figure by end-2027.
updated: 2027-01-02
---

Λ = error-suppression factor per code-distance step; QBI = DARPA Quantum Benchmarking Initiative (Stage A concept → B R&D plan → C government V&V); G1–G7 = the report's goal classes (see Actors & economics).

## Identity & lineage

A multi-chip module partitions one processor across several superconducting dies sharing a single dilution refrigerator, with quantum-coherent links between them. Two different links wear the label. The short one is a chiplet join: dies flip-chip mounted on a common carrier at sub-millimetre pitch, coupled through indium bumps or vacuum-gap capacitors, so an inter-die coupler is electrically a slightly longer on-chip coupler. The long one is IBM's "l-coupler", a superconducting cable of centimetre-to-metre length carrying a microwave mode between separately packaged modules under one mixing chamber. Both differ from inter-fridge links, which cross a room-temperature gap, and from on-chip long-range couplers, which never leave the die.

Lineage: Rigetti entangled qubits across four separate silicon dies in 2021-09, iSWAP 99.1 ± 0.5% and CZ 98.3 ± 0.3%, with a Bell violation between dies [D][747]; SUSTech linked five modules with aluminium coaxial interconnects in 2023-02 [D][748]; IBM says l-couplers were "first demonstrated in 2024" on Flamingo [C][481], and in 2024-09 published low-loss indium joins for the superconducting cables of such links, tested on 1 m of aluminium coax with no qubit measured through it [D][750]. The graph record dates the node to 2025, when tiling became a shipped product rather than a demonstration.

Attributes. Affinity: fully fabricated, a packaging structure with no natural counterpart. Characteristic time and determinism: not applicable — the node carries no entangling primitive, it inherits the gate it transports. Readout: none. Mobility: long-range, the property it exists to supply. Control: microwave at millikelvin. Error structure as the code sees it: coherent. Manufacturing: superconducting lithography plus packaging steps.

## Physics & limits

The short-link floor is frequency crowding, not loss. Each chiplet is a separate fabrication instance with its own junction-resistance distribution, so tiling k dies convolves k frequency distributions that were never co-targeted; collisions between qubit, coupler and inter-die modes are fixed at packaging time and cannot be tuned away. Hence the coherent error structure: a mis-set detuning is a deterministic phase, not a stochastic click. The bonds themselves are benign — Rigetti's multi-chip tunable couplers, built from vacuum-gap capacitors or indium bumps, reached a CZ of 99.13 ± 0.15% in 56 ns through a coupler bridging four chips, "at the same level" as a single-chip tunable coupler, with no coherence penalty from one or more bonds [D][749].

The long-link floor is cable loss and mode density. A metre-scale cable is a multimode resonator whose free spectral range is of order 100 MHz, so tens of modes fall in the 3–5.5 GHz band the qubits use [D][750]. Loss sets transfer error: at an internal quality factor of 1.24 × 10⁶ on an indium press-mold cable-to-chip join, photon lifetime is Q/ω ≈ 49 µs, so a 100 ns inter-module SWAP costs about 2 × 10⁻³ [S][750]. Joins dominate in practice — contact resistances of 6 × 10⁻⁴ Ω at an inner-conductor splice and 8.5 × 10⁻⁴ Ω cable-to-chip are the measured levers [D][750].

Underneath both is a yield argument: monolithic yield falls as y^N in qubit count, and tiling k chiplets of n qubits replaces one exponential with k smaller ones plus an assembly step. The price shows in the only shipped data, 99.5% at four chiplets against 99.1% at twelve [C][36], [751]. Moving the floor needs co-targeted junction trimming across a chiplet set [D][G:ABAA-2024-08] and joins whose loss and mode comb stay out of the way.

## Engineering state of the art

Best demonstrated as of 2026-09-03: inter-module SWAP at the 99% level in under 100 ns between two modules in one cryostat, remote-entanglement error near 1% [D][752]. A direct gate through a cable stands beside it: CNOT 99.15 ± 0.02% and CZ 98.03 ± 0.04% by cross-entropy benchmarking between two single-transmon chips 30 cm apart in one cryostat, published in August 2025 [D][1111]. Typical at scale: Rigetti's Cepheus-1-108Q, 108 qubits from twelve 9-qubit chiplets, median two-qubit 99.1%, single-qubit 99.9%, ~60 ns gates [C][36]. No l-coupled processor exists; IBM's 2026 milestone is two coupled cryogenic cells with no qubits in them [C][50].

**Records timeline**

| Year | Figure | Who | Tag+key |
|---|---|---|---|
| 2021-09 | iSWAP 99.1 ± 0.5%, CZ 98.3 ± 0.3% across four dies; Bell violation | Rigetti | [D][747] |
| 2023-02 | five modules on Al coax, Q 8.1 × 10⁵, transfer and Bell 99%, 12-qubit GHZ 55.8 ± 1.8% | SUSTech | [D][748] |
| 2023-08 | CZ 99.13 ± 0.15% in 56 ns through a coupler bridging four chips | Rigetti | [D][749] |
| 2024-07 / 2025-08 | CNOT 99.15 ± 0.02% and CZ 98.03 ± 0.04% by cross-entropy benchmarking between two separately packaged single-transmon chips, through the standing-wave modes of a 30 cm aluminium coaxial cable in one cryostat | BAQIS | [D][1111] |
| 2024-09 | indium cable-to-chip join, Q 1.24 × 10⁶, contact resistance 8.5 × 10⁻⁴ Ω | IBM | [D][750] |
| 2024-11 | distant CNOT through an l-coupler at 96.5% on a test device in loopback — IBM's statement at QDC24 | IBM | [P][930] |
| 2025-02 | remote CNOT 93.3% by randomised benchmarking and state transfer 98.8% over a 60 cm coplanar-waveguide interconnect | IBM | [D][931] |
| 2025-06 | inter-module SWAP 99% in < 100 ns, remote entanglement error ≈ 1% | Illinois | [D][752] |
| 2025-07-16 | 36 qubits, four chiplets, median 2Q 99.5%, 2× error cut vs Ankaa-3 | Rigetti | [C][751] |
| 2026-04-07 | 108 qubits, twelve chiplets, median 2Q 99.1% | Rigetti | [C][36] |
| 2026-05 | Vertical tunable couplers in a 330 µm sapphire carrier chip join two four-qubit chips bonded to its two faces: CZ 97.5% on average over one in-chip and one cross-chip pair by interleaved randomised benchmarking, four of the eight qubits used | Nanjing University, Tencent | [P][1109] |
| 2026-08-19 | two cryogenic cells coupled; 0.53 m² wiring, 2.75 m³ vacuum per cell | IBM | [C][50] |
| 2026-09 | Proposed adiabatic CZ through a multi-mode 30 cm cable between two tunable transmons: infidelity 4.71×10⁻⁷ in 376.7 ns with no decoherence in the model (simulation) | BAQIS | [S][1112] |
| 2026-10-21 | four l-couplers between two 120-qubit Nighthawk R1 processors over 80 cm of aluminium coax: state transfer 99.00% mean (best 99.29 ± 0.07%), distant CZ 94.75% mean (best 96.42 ± 0.28%) | IBM | [D][932] |

The dominant term is not the interconnect. Rigetti's own comparison isolates it: same chiplet, same join, three times as many, 40 basis points of two-qubit fidelity lost [C][36], [751]. Nothing published attributes that loss, which makes frequency targeting across a tiled set the leading suspect and the leading unknown.

Rigetti's wafer-scale tuning paper gives the first data on that suspect, for the four-chiplet processor only. On Cepheus-1-36Q the error of the detuning between neighbouring qubits is 1 ± 32 MHz against 2 ± 11 MHz predicted, with no significant difference between the edges inside a chiplet and the edges that cross between chiplets. The paper also says what the 99.5% is: interleaved randomised benchmarking on the 59 working edges, 48 inside chiplets and 11 of the 12 between them, the median taken over each edge's best CZ in one optimisation cycle in which pulse duration and rise time were tuned per edge. Best fidelity per edge follows detuning accuracy only weakly, a rank correlation of −0.24 with p = 0.07. Nothing comparable is published for the twelve-chiplet processor, so the 40 basis points remain unattributed [P][1107].

A vertical join is a different geometry with the same job. A Nanjing University and Tencent device stacks two four-qubit chips on the two faces of a sapphire carrier chip and couples them through tunable couplers in that carrier chip; of its eight transmons four were used, and the 97.5% is the average of two CZ gates that share a qubit, one inside a chip and one across the carrier chip, limited mainly by relaxation times near 20 µs and a long gate. It is a comparison of two edges, not a figure for a lattice, and it is not vertical signal delivery: what crosses the carrier chip is a two-qubit interaction, where ct_vio brings control lines through a chip [P][1109].

The 30 cm cable results are a third thing, neither l-couplers between processors nor a link between refrigerators: the CNOT at 99.15 ± 0.02% joins two packages that hold one transmon each, in one cryostat, and its assay is cross-entropy benchmarking [D][1111]. The adiabatic CZ proposed by the same laboratory for tunable qubits, an infidelity of 4.71×10⁻⁷ in 376.7 ns, is a calculation with no decoherence in it and fills no measured slot (simulation) [S][1112].

## Manufacturing, materials & supply chain

Superconducting lithography plus a packaging line: flip-chip bonding, indium bumps or press-mold joins, through-silicon vias, a carrier. IBM builds on 300 mm at Albany NanoTech [C][G:IBM-LOON-2025-11]; QuantWare offers 3D vertical integration as a product — a stack of chiplet modules with chip-to-chip connections targeting 10,000 qubits, first delivery 2028, with a Kilofab in Delft to raise capacity 20×, scheduled for 2026 [P][495][G:QUANTWARE-VIO] and still being built in November [P][1116]. Rigetti fabricates 9-qubit chiplets on its own line [C][751].

The single points of failure sit outside the fab. The cryostat is one: IBM's cell architecture is a bespoke refrigerator programme, and the merchant alternative is Bluefors' KIDE, quoted at more than 4,000 RF lines and "over 1000 qubits" on nine pulse tubes [C][G:BLUEFORS-KIDE]. Bump-bond and TSV capacity for superconducting stacks sits with a handful of lines — Albany, GlobalFoundries under its CHIPS letter of intent [G:CHIPS-LOI-2026-05], SkyWater now inside IonQ [G:IONQ-SKYWATER-2026] — with Kilofab still to come. Export exposure is uneven. The BIS rule of 2024-09-06 puts dilution refrigerators rated ≥ 600 µW at ≤ 0.1 K under ECCN 3A904, but a quantum computer under 4A906 only when its qubit count and its C-NOT (controlled-NOT gate) error fall in the same band — 34–99 qubits at ≤ 10⁻⁴, 100–199 at ≤ 10⁻³, the ceiling rising to 6 × 10⁻³ below 2,000 qubits, any error from 2,000 on [G:BIS-3A901A-CRYOCMOS]. Rigetti's 108 qubits at a median two-qubit error near 9 × 10⁻³ [C][36] fall outside 4A906, so a refrigerator of that class can be controlled while the tiled processor it cools is not.

## Control, readout & I/O burden

Packaging does not reduce lines per qubit; it relocates them and buys wiring area. At 10³ qubits one merchant cryostat suffices — KIDE's 4,000-plus RF lines cover it [C][G:BLUEFORS-KIDE]. At 10⁴ the choice is 40,000 lines through vertical I/O, QuantWare's 2028 promise [P][G:QUANTWARE-VIO], or cold multiplexing. At 10⁶ neither works: many cells plus on-chip control generation, whose published pointer is millikelvin SFQ control at 1Q > 99% [G:SEEQC-2026].

Latency is not the l-coupler's problem — the demonstrated inter-module SWAP is under 100 ns [D][752] against a 280 ns readout at 99.94% fidelity [D][38]. The decoder is: cross-module syndrome extraction must close inside a ~1 µs cycle while a parity check spans two packages, and no such demonstration exists as of 2026-09-03. NVQLink's 3.84 µs round trip [P][G:NVQLINK-2025] is a host-QPU budget, far too slow for an intra-cryostat check.

## Role in the stack

Three architectures use it: superconducting transmons, superconducting bosonic cat/GKP, superconducting dual-rail erasure. It requires superconducting-qubit lithography with multilayer routing and flip-chip packaging. It replaces inter-fridge cryogenic links, and the price is thermal: everything shares one cooling budget and one vacuum, so scaling stops at the fridge rather than at the network. Its contribution is manufacturability, not gate physics.

A fabricated carrier acquires far-range connectivity through packaging, where atoms and ions acquire it through motion. Derived clock = sum of the syndrome round: gate layers + transport + readout + reset for the architecture: 0.65 µs, readout at ≈ 280 ns its largest term, and the < 100 ns inter-module SWAP [D][752] is at most about 15% of the round (100 of 650 ns), so transport does not bind. Neighbouring empty slots: cross-module error correction, and a qLDPC code whose checks span modules — compilation for such machines exists only in simulation [S][753].

## Evidence — how the numbers were measured

Rigetti's 99.1% and 99.5% are company medians without error bars or a stated protocol [C][36], [751]; the 2021 die-to-die numbers carry explicit uncertainties [D][747]. SUSTech's 99% is a state-transfer and Bell-state fidelity, not a gate fidelity, and its 12-qubit GHZ at 55.8 ± 1.8% shows what five linked modules do at depth [D][748]. The Illinois figure is a SWAP *efficiency* with a separately stated ~1% error called threshold-level; the two should not be conflated [D][752]. IBM's coupled-cell result contains no qubits and no fidelity claim [C][50]. No value conflicts were found; the gap is that nothing explains the 99.5% → 99.1% step.

Neither arXiv:2308.09240 (Rigetti; cross-chip CZ 99.13 ± 0.15% in 56 ns) nor arXiv:2409.04634 (IBM Quantum, T. J. Watson Research Center; cable joins, no qubit measured) has a journal version as of 2026-09-30. The 40,000 I/O lines of QuantWare's Bass-A10K (VIO-40K) rest only on QuantWare's own release of 2025-12-08 [G:QUANTWARE-VIO] and its whitepaper of 2026 [C][1115]; the trade-press page of 2025-12-10 [P][495] omits them, and no delivered device confirms them. The whitepaper also claims an in-house chip-to-chip gate fidelity above 99.4%, naming no device, gate, protocol, number of pairs or statistic [C][1115], so the Atlas does not rank it. IBM's l-coupler fidelities came in steps: a 96.5% distant CNOT on a test device in loopback, the company's own statement at QDC24 [P][930]; a 93.3% remote CNOT by randomised benchmarking over a 60 cm coplanar-waveguide interconnect, with a 98.8% state transfer (Feb 2025, preprint) [D][931]; distant CZ gates at 94.75% mean (best link 96.42 ± 0.28%) between two Nighthawk R1 processors over 80 cm of aluminium coax (Oct 2026, preprint) [D][932] — the l-coupler "first demonstrated in 2024" on Flamingo [C][50], [481], whose cable joins were tested on 1 m of aluminium coax at internal Q ≈ 10⁶ [D][750]. Not published: a latency through an l-coupler, a journal version of either preprint, and a dated assignee record for Rigetti's chiplet-packaging and QuantWare's vertical-I/O patent families.

## Actors & economics

**Who.**

| Organisation | Role | Country | What exactly they do with this technology | Evidence |
|---|---|---|---|---|
| IBM | developer | US | l-couplers between modules and their cable joins; modular cryogenic cells; Cockatoo 2027, Starling 2029 | [C][50], [481] [D][750] [G:IBM-ROADMAP] |
| Rigetti | developer | US | only shipped multi-chip system with published figures: 4- and 12-chiplet processors | [C][36], [751] [G:RIGETTI-FIN-2026] |
| QuantWare | supplier | Netherlands | merchant 3D-integrated chiplet stacks, announced: VIO-40K for 2028, Kilofab Delft | [P][495] [G:QUANTWARE-VIO] |
| SUSTech | research | CN | five-module aluminium-coax interconnect network | [D][748] |
| Univ. of Illinois Urbana-Champaign | research | US | interchangeable modules, 99% inter-module SWAP < 100 ns | [D][752] |
| Bluefors | supplier | FI | KIDE platform, > 4,000 RF lines, the merchant multi-module fridge | [C][G:BLUEFORS-KIDE] |
| GlobalFoundries | supplier | US | multi-modality foundry under CHIPS letter of intent, $375 M | [G:CHIPS-LOI-2026-05] |
| DARPA | funder | US | QBI Stage B funds IBM's modular path; Rigetti not on the list | [G:QBI-STAGEB-2025-11] |

**Money.**
- 2025-11-06 · IBM · DARPA QBI Stage B selection · up to $15 M each · DARPA · announced [G:QBI-STAGEB-2025-11]
- 2026-05-05 · QuantWare · Series B · $178 M (€152 M) · Intel Capital, In-Q-Tel, ETF Partners, no single lead · cumulative > $210 M · closed [P][G:QUANTWARE-SERIESB-2026-05]
- 2026-05-21 · Rigetti · CHIPS letter of intent · up to $100 M · Dept of Commerce, within a $2.013 B package (GlobalFoundries $375 M, IBM/Anderon $1 B) · LOI, non-binding [G:CHIPS-LOI-2026-05]
- 2026-07-31 · IonQ · acquisition of SkyWater Technology · ~$1.8 B at announcement · closed [G:IONQ-SKYWATER-2026]
- 2026-08 · Rigetti · Q2-2026 results · revenue $5.1 M, GAAP loss $52.6 M, cash $541.3 M · reported [G:RIGETTI-FIN-2026]

**Market & supply chain.** No one sells an l-coupler; it is a captive design block. The merchant layer is one company deep — QuantWare is the only vendor offering 3D-integrated multi-chip QPUs to third parties, for delivery in 2028 [P][495] — plus Bluefors for the enclosure and a short list of lines that can do superconducting flip-chip at volume. Who pays: G3 and G4 above all, since Starling depends on modules rather than a bigger die; G7 for deployable multi-cell systems; G2 through wider processors.

**IP & standards.** IBM holds US 12,517,856, "Modular quantum system with discrete levels of connectivity" (filed 2022-09-28, granted 2026-01-06), and US 12,587,192 on chains of resonators with tunable inductive couplers (granted 2026-03-24) [G:LRCOUPLER-PATENTS] — the l-coupler's cable joins are published [D][750], a gate fidelity through one is not. For Rigetti's chiplet packaging and QuantWare's vertical I/O, no dated patent fact was found within budget. There is no inter-module interface standard and no open-source packaging stack.

**Roadmaps & track record.**
- IBM: promised 2025-06-10 · l-couplers demonstrated on Flamingo in 2024 · claimed delivered; a vendor-stated 96.5% loopback CNOT (Nov 2024), then measured link fidelities in preprints of Feb 2025 and Oct 2026 [C][481] [P][930] [D][931], [932].
- IBM: promised 2025-06-10 · Cockatoo 2027, entanglement between modules via the universal adapter; Nighthawk on nine l-coupled modules for 1,080 qubits by 2028 · pending [R][481] [G:IBM-ROADMAP].
- IBM: promised 2022-05-10 · Kookaburra, a 1,386-qubit multi-chip processor, for 2025 [C][313]; re-promised 2025-06-10 for 2026 as the first module with a qLDPC memory [R][481] · not delivered as of 2026-09-30 [G:IBM-ROADMAP].
- Rigetti: promised 2025-07-16 · 100+ qubit chiplet system at median 99.5% before end-2025 · delivered 2026-04-07 at 99.1%, target moved to "later in 2026" [C][36], [751].
- QuantWare: promised 2025-12-08 · VIO-40K (VIO is QuantWare's vertical-wiring architecture), 10,000 qubits, first delivery 2028 · pending [P][G:QUANTWARE-VIO].

Credibility: IBM meets its single-chip processor dates but not its multi-chip one — Kookaburra, promised for 2025, is undelivered — and publishes packaging as architecture rather than measurement, so its modular claims stay unfalsifiable until Cockatoo; Rigetti ships what it describes, a fidelity step behind its own target; QuantWare has money and a fab under construction but no delivered multi-chip QPU at scale to judge.

**Strategic reading.** If multi-chip modules work, the decisive asset moves from lithography to packaging and cryogenics, and the winner is whoever controls bump-bond, TSV and fridge capacity — IBM by vertical integration, QuantWare by merchant supply, IonQ through SkyWater. The loser is any roadmap assuming a single ever-larger die. Substitution threats: on-chip long-range couplers, which buy connectivity without packaging risk, and inter-fridge links, which buy unlimited scale at the price of a room-temperature crossing. Supplier bargaining power is high: there are more credible qubit vendors than lines that can bond them.

## Outlook & open questions

Confirm within 12–24 months if: IBM's Cockatoo demonstrates entanglement between two l-coupled modules with a published fidelity by end-2027 [R][481]; Rigetti's 108-qubit system reaches median 99.5% [C][36]; anyone runs a stabiliser round whose checks cross a module boundary. Demote if no l-coupler fidelity is published by end-2027. Best case by 2029: a few thousand qubits in coupled cells with cross-module error correction at Λ comparable to monolithic. Worst case: tiling saturates near 10² qubits because frequency targeting across dies does not scale.

Open questions: what causes the 40-basis-point tiling tax, per-join or per-calibration? Can a metre-scale cable's mode comb be pushed out of band without shortening it? Will the l-coupler's distant CZ (94.75% mean, Oct 2026) close the gap to on-chip gates? Does a qLDPC check spanning modules survive the extra transport error? Watch Rigetti's roadmap update, IBM's first Cockatoo measurement, QuantWare's Kilofab yield, and any paper benchmarking a chiplet boundary as such.

## References
[36] Rigetti Computing, Inc., “Rigetti Announces General Availability of 108-Qubit System,” Apr. 7, 2026. [Online]. Available: https://investors.rigetti.com/news-releases/news-release-details/rigetti-announces-general-availability-108-qubit-system [C]
[38] F. Marxer *et al.*, “Above 99.9% Fidelity Single-Qubit Gates, Two-Qubit Gates, and Readout in a Single Superconducting Quantum Device,” *PRX Quantum*, vol. 7, Art. no. 020333, 2026, doi: [10.1103/n86s-2b88](https://doi.org/10.1103/n86s-2b88). [arXiv:2508.16437](https://arxiv.org/abs/2508.16437). [D]
[50] C. Dundon, S. Hall, M. Hollister, and A. Lindler, “IBM's new modular architecture for cryogenic systems,” IBM Quantum Computing Blog, Aug. 19, 2026. [Online]. Available: https://www.ibm.com/quantum/blog/modular-cryogenics [C]
[313] J. Gambetta, “Expanding the IBM Quantum roadmap to anticipate the future of quantum-centric supercomputing,” IBM Quantum Blog, May 10, 2022. [Online]. Available: https://www.ibm.com/quantum/blog/ibm-quantum-roadmap-2025 [C]
[481] R. Mandelbaum *et al.*, “How IBM will build the world's first large-scale, fault-tolerant quantum computer,” IBM Quantum Computing Blog, Jun. 10, 2025. [Online]. Available: https://www.ibm.com/quantum/blog/large-scale-ftqc [C]
[495] M. Abdel-Kareem, “QuantWare Debuts VIO-40K™ Architecture to Enable 10,000-Qubit Superconducting Processors,” Quantum Computing Report, Dec. 10, 2025. [Online]. Available: https://quantumcomputingreport.com/quantware-debuts-vio-40k-architecture-to-enable-10000-qubit-superconducting-processors/ [P]
[747] A. Gold *et al.*, “Entanglement across separate silicon dies in a modular superconducting qubit device,” *npj Quantum Inf.*, vol. 7, no. 1, Art. no. 142, Sep. 2021, doi: [10.1038/s41534-021-00484-1](https://doi.org/10.1038/s41534-021-00484-1). [arXiv:2102.13293](https://arxiv.org/abs/2102.13293). Also https://arxiv.org/abs/2102.13293. [D]
[748] J. Niu *et al.*, “Low-loss interconnects for modular superconducting quantum processors,” *Nat. Electron.*, vol. 6, no. 3, pp. 235–241, Feb. 2023, doi: [10.1038/s41928-023-00925-z](https://doi.org/10.1038/s41928-023-00925-z). [arXiv:2302.02751](https://arxiv.org/abs/2302.02751). [D]
[749] M. Field *et al.*, “Modular Superconducting Qubit Architecture with a Multi-chip Tunable Coupler,” [arXiv:2308.09240](https://arxiv.org/abs/2308.09240), Aug. 2023. [D]
[750] Y. Martin *et al.*, “Mechanically-intermixed indium superconducting connections for microwave quantum interconnects,” [arXiv:2409.04634](https://arxiv.org/abs/2409.04634), Sep. 2024. [D]
[751] Rigetti Computing, “Rigetti Demonstrates Industry's Largest Multi-Chip Quantum Computer; Halves Two-Qubit Gate Error Rate,” Rigetti Investor Relations, Jul. 16, 2025. [Online]. Available: https://investors.rigetti.com/news-releases/news-release-details/rigetti-demonstrates-industrys-largest-multi-chip-quantum [C]
[752] M. Mollenhauer, A. Irfan, X. Cao, S. Mandal, and W. Pfaff, “A high-efficiency elementary network of interchangeable superconducting qubit devices,” *Nat. Electron.*, vol. 8, no. 7, pp. 610–619, Jul. 2025, doi: [10.1038/s41928-025-01404-3](https://doi.org/10.1038/s41928-025-01404-3). [D]
[753] Z. Du *et al.*, “Hardware-aware Compilation for Chip-to-Chip Coupler-Connected Modular Quantum Systems,” [arXiv:2505.09036](https://arxiv.org/abs/2505.09036), May 2025. [S]
[930] J. Russell, “QDC24 Quick Hit: IBM Plows Ahead with Quantum Hardware Development,” HPCwire, Nov. 26, 2024. [Online]. Available: https://www.hpcwire.com/2024/11/26/qdc24-quick-hit-ibm-plows-ahead-with-quantum-hardware-development/ [P]
[931] K. Heya *et al.*, “Randomized benchmarking of a high-fidelity remote CNOT gate over a meter-scale microwave interconnect,” [arXiv:2502.15034](https://arxiv.org/abs/2502.15034), Feb. 2025. [D]
[932] N. M. Sundaresan *et al.*, “Meter-scale quantum interconnects between large quantum processors,” [arXiv:2610.29986](https://arxiv.org/abs/2610.29986), Oct. 2026. [D]
[1107] X. Wang *et al.*, “Scaling Alternating-Bias-Assisted Annealing for Precision Transmon Frequency Targeting on Superconducting Quantum Processors,” [arXiv:2608.27789](https://arxiv.org/abs/2608.27789), Aug. 2026. [P]
[1109] X. Liao *et al.*, “Breaking the scalability barrier via a vertical tunable coupler in 3D integrated transmon system,” [arXiv:2605.11488](https://arxiv.org/abs/2605.11488), May 2026. [P]
[1111] J. Song *et al.*, “Realization of High-Fidelity Perfect Entanglers between Remote Superconducting Quantum Processors,” *Phys. Rev. Lett.*, vol. 135, no. 5, Art. no. 050603, Aug. 2025, doi: [10.1103/npr7-b7kq](https://doi.org/10.1103/npr7-b7kq). [arXiv:2407.20338](https://arxiv.org/abs/2407.20338). [D]
[1112] S.-Y. Xu, Y.-R. Jin, W.-G. Zhang, and H.-F. Yu, “Remote Adiabatic Controlled-Z Gate between Distant Superconducting Qubits,” [arXiv:2609.18081](https://arxiv.org/abs/2609.18081), Sep. 2026. [S]
[1115] QuantWare, “Hyperscaling quantum processors with VIO™,” QuantWare whitepaper, 2026. [Online]. Available: https://hs-9202776.f.hubspotemail.net/hubfs/9202776/Whitepaper_QuantWare.pdf Also https://quantware.com/articles/whitepaper-hyperscaling-quantum-processors-with-vio-tm. [C]
[1116] K. Loohuis, “Delft explores three paths from quantum lab to factory,” Techzine Global, Nov. 16, 2026. [Online]. Available: https://www.techzine.eu/blogs/infrastructure/145838/delft-explores-three-paths-from-quantum-lab-to-factory/ [P]
