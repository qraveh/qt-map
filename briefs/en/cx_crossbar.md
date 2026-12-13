---
id: cx_crossbar
name: Crossbar shared-line control (spins)
layer: "4 Connectivity / transport"
status: emerging
since: 2023
one_line: Row- and column-shared plunger and barrier lines address a two-dimensional dot array with line count scaling as the square root of dot count, trading addressing granularity for wireability.
verdict: Removes the I/O wall on paper and in a 1,058-site chip, but no crossbar array has published a two-qubit gate, a crosstalk figure or an independent replication.
updated: 2026-12-13
---

Λ = error-suppression factor per code-distance step; QBI = DARPA Quantum Benchmarking Initiative (Stage A concept → B R&D plan → C government V&V); G1–G7 = the report's goal classes (see Actors & economics).

## Identity & lineage
A crossbar shares gate lines across rows and columns of a dot array: an n×m grid needs O(n+m) lines, not O(nm), at the price that every pulse reaches every dot on the line. Selectivity comes from cross-capacitance compensation and the operating-point spread between tiles: addressing becomes calibration. Proposed for spin qubits by Li et al. (QuTech, Sci. Adv. 2018); first demonstrated by Borsoi et al. (Veldhorst group, QuTech/TU Delft): 16 germanium dots on 23 lines, published online in August 2023, in the January 2024 issue [D][520]. Attributes: connectivity — shared row/column addressing, carrier immobile; control and error — low-frequency drive from room temperature, coherent shared-line crosstalk over ordinary charge noise, CMOS fabrication. Shared-line control is wider than the row/column grid: on a linear five-dot silicon array with each dot under its own plunger gate, one microwave line shared by all five qubits drove them in parallel at 99.82(7)–99.977(8)% per π/2 gate once the drive-induced AC Stark phase shifts were compensated from N(N−1) pairwise calibrations [D][1033] — coherent evidence for a shared drive line, not for a crossbar.

## Physics & limits
Line count follows a Rent exponent near 0.5: T = 6√g − 1 terminals for g dots [D][520], and n+m+7 = 53 lines for the 23×23 QARPET array, capacity 1,058 sites at 2×10⁶ tiles/mm² [D][521]. The binding constraint is uniformity, not wiring: one shared voltage must land inside every tile's operating window at once, so threshold spread sets how many tiles a line serves. QARPET's 38-of-40 addressable tiles show T2* 4.43–5.75 µs and Hahn-echo T2 10.11–12.69 µs, comparable to individually wired germanium devices: sharing lines costs no coherence [D][521]. What it adds is coherent error correlated along a whole row or column, the structure decoders assume away. On-chip demultiplexing would move the floor.

## Engineering state of the art
| year | figure | who | tag+key |
|---|---|---|---|
| 2023-08 | 16 dots on 23 shared lines, odd occupancy in all sites | QuTech/TU Delft | [D][520] |
| 2026-02-12 | 53 lines, 23×23 tiles, 1,058-site capacity; 40 tiles measured, 38 addressable | QuTech/TU Delft | [D][521] |

Dominant term: addressing coverage. Neither device published a two-qubit gate on a shared line.

Not published: a shared-line crosstalk figure for any crossbar array; the conflict with per-pair exchange calibration follows from the addressing scheme, not from a measurement.

## Manufacturing, materials & supply chain
Both devices are Ge/SiGe heterostructures made in a university cleanroom, not on a 300 mm line, and no foundry has announced a crossbar process step as of 4 Sep 2026 — GlobalFoundries' Quantum Technology Solutions unit, with cryogenic control ICs and packaging, is the closest named capability [C][353]. Control burden is the whole point, and its cost reappears as sequencing: one row and one column select at a time, so at 10³ tiles parallel operation needs on-chip decoding, and at 10⁴–10⁶ the wall is addressing bandwidth, not connector count. No demultiplexer has been demonstrated inside an array.

## Role in the stack
Requires a gate-defined quantum-dot spin carrier; replaces one-line-per-electrode wiring; conflicts with per-pair exchange calibration, since a shared barrier cannot deliver an independently tuned pulse to every pair at once. Belongs to the silicon and germanium quantum-dot spin architecture. Its clock contribution is a sequencing multiplier on derived clock = sum of the syndrome round: gate layers + transport + readout + reset (8.5 µs here, readout-set), unquantified in any publication. Verification: 1,058 is a site capacity, not a qubit count, and no crossbar has published a two-qubit fidelity, a crosstalk figure or a replication. The "only some pairs work" result often cited here — one of four pairs gated on imec's eight-qubit 300 mm device [D][197] — is individually wired, not a crossbar.

## Actors & economics
**Who.**
| Organisation | Role | Country | What they do | Evidence |
|---|---|---|---|---|
| QuTech/TU Delft | research | Netherlands | Built both crossbar devices, including QARPET | [D][521] |
| Groove Quantum | developer | Netherlands | Commercialises the germanium dot platform | [G:GROOVE-2026] |
| GlobalFoundries | supplier | USA | Cryogenic control ICs and packaging | [C][353] |
| Quantum Machines | supplier | Israel | Sequencing hardware for shared-line addressing | [C][449] |

**Money.** 2026-04-30 · Groove Quantum · venture round · €16 M · investors undisclosed · €26 M cumulative · closed [G:GROOVE-2026]. 2026-05-21 · GlobalFoundries · CHIPS letter of intent · $375 M · US Commerce · non-binding [G:CHIPS-LOI-2026-05].

**Market & supply chain.** No crossbar-specific equipment vendor exists; the scheme sets how many fridge lines an array needs, making cryogenic control ICs the contested layer [C][353]. Pays into G3 and G4 only — below ~10³ dots individual wiring is cheaper and better characterised.

**IP & standards.** No dated crossbar patent family found in a named database as of 4 Sep 2026; the shared-line principle is commodity-memory word-line addressing, long out of patent.

**Roadmaps & track record.** QuTech (2026-02-12 · QARPET as a shared benchmarking chip · delivered, no scaling roadmap) [D][521]. Diraq's 2029 roadmap names no wiring scheme [R][G:DIRAQ-FUNDING]. The demonstrations are modest and honestly stated; no vendor has committed to a crossbar.

**Strategic reading.** If crossbars scale, leverage shifts from rack-electronics vendors to whichever foundry can put demultiplexers at millikelvin; if uniformity blocks them, per-qubit wiring with cold multiplexing — the HRL/IBM route — wins and the rack vendors keep their position.

## Outlook & open questions
Confirm or demote in 12–24 months: two tiles gated independently through one shared line; a published crosstalk figure; a foundry crossbar step by 2027. Best case 2029: on-chip demultiplexing addresses >10⁴ dots with hundreds of lines. Worst case: crossbars stay a wireability demonstration while cold per-qubit multiplexing wins. Open: (1) what fraction of tiles stays addressable as arrays grow; (2) whether row-correlated error breaks decoder assumptions; (3) whether demultiplexers fit the millikelvin power budget.

## References
[197] A. Nickl *et al.*, “Eight-qubit operation of a 300 mm SiMOS foundry-fabricated device,” *Nat. Commun.*, vol. 17, no. 1, Art. no. 5878, Jul. 2026, doi: [10.1038/s41467-026-74597-6](https://doi.org/10.1038/s41467-026-74597-6). [D]
[353] GlobalFoundries, “GlobalFoundries launches Quantum Technology Solutions to scale U.S. quantum manufacturing,” May 21, 2026. [Online]. Available: https://gf.com/gf-press-release/globalfoundries-launches-quantum-technology-solutions-to-scale-us-quantum-manufacturing/ Also https://investors.gf.com/news-releases/news-release-details/globalfoundries-launches-quantum-technology-solutions-scale-us. [C]
[449] Quantum Machines, “Semiconductor Spin Qubits,” Aug. 11, 2026. [Online]. Available: https://www.quantum-machines.co/qubit-types/semiconductor-spin-qubits/ [C]
[520] F. Borsoi *et al.*, “Shared control of a 16 semiconductor quantum dot crossbar array,” *Nat. Nanotechnol.*, vol. 19, no. 1, pp. 21–27, Jan. 2024, doi: [10.1038/s41565-023-01491-3](https://doi.org/10.1038/s41565-023-01491-3). [D]
[521] A. Tosato *et al.*, “A crossbar chip for benchmarking semiconductor spin qubits,” *Nat. Electron.*, vol. 9, no. 3, pp. 324–333, Mar. 2026, doi: [10.1038/s41928-026-01569-5](https://doi.org/10.1038/s41928-026-01569-5). [D]
[1033] Y.-H. Wu *et al.*, “Simultaneous high-fidelity single-qubit gates in a spin qubit array,” *Nat. Phys.*, 2026, doi: [10.1038/s41567-026-03466-2](https://doi.org/10.1038/s41567-026-03466-2). [arXiv:2507.11918](https://arxiv.org/abs/2507.11918). [D]
