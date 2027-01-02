---
id: ct_vio
name: Vertical (out-of-plane) signal delivery — VIO, coaxmon, 3D wiring
layer: "5 Control"
status: demonstrated
since: 2016
one_line: "Control and readout lines from room-temperature electronics reach each superconducting qubit through the face of the chip — coaxial pins, contact probes, superconducting vias or a stacked signal die — instead of being routed in the chip plane to its edge."
verdict: "Carries a 256-qubit processor (RIKEN/Fujitsu) and a >500-qubit wafer-scale package (OQC); it removes the edge-routing wall but not the line count; as of 2027-01-02 line crosstalk is published in a paper only for a four-qubit device, and as a company figure for QuantWare's 48-channel module."
updated: 2027-01-02
---

TSV = through-silicon via; MXC = mixing chamber, the coldest refrigerator stage; T1, T2e = relaxation and echoed dephasing times; G1–G7 = the report's goal classes (see Actors & economics).

## Identity & lineage
Lines still start in room-temperature racks (ct_rt); only the last centimetre changes. Instead of a coplanar line routed to a wire-bond pad at the die edge, the signal enters through the chip's face — a spring-loaded or coaxial pin, a contact probe, a superconducting via, or a bump-bonded signal die. Waterloo's quantum socket (2016) pressed spring-mounted coaxial wires onto the chip [D][532]; Oxford's coaxial circuit QED (2017) put qubit and resonator on opposite faces with all wiring perpendicular [D][533], the root of OQC's coaxmon. RIKEN chose backside superconducting vias over flip-chip interfaces that still bring pads to the edge [C][534] and reviewed the packaging this needs [G][535].
Attributes: microwave control at room temperature; coherent error; superconducting-lithography fabrication.

## Physics & limits
Edge routing. In an m × m lattice every line serving a qubit inside a ring crosses the ring's ~4m inter-qubit gaps; with k lines per qubit and c per gap, routing closes at m = 4c/k — for k = 2 and c = 3–5, N ≈ 36–100 [S]. That is the ~100-qubit plateau QuantWare cites [C][536], with "almost 90% of the chip" spent on routing [C][537]. A flip-chip signal die raises c, but lines still leave through a perimeter ∝ √N while their number grows ∝ N — polynomial, not the vendor's "exponential fan-out" [S]. Vertical entry keeps lines per unit area constant, so the lattice tiles.
The line. A vacuum coaxial hole is 50 Ω at a diameter ratio of 2.3 [S]. OQC's 50 ± 2.5 Ω pins end 0.9 mm (qubit) or 0.4 mm (resonator) from the circuit and couple evanescently below the hole's cutoff: control-line selectivity −40 to −60 dB at 2 mm pitch [D][538]. Non-galvanic pins carry no DC, so flux-tuned qubits and couplers need probes, vias or bumps [S].
Box modes. A 20 mm silicon die can resonate as low as ~3 GHz, inside the qubit band [S]; OQC's inductive pillar lifts the enclosure cutoff to 34.3 GHz and bounds parasitic coupling to |J|/2π < 250 kHz [D][538].
Heat is set per line, not by the route: OQC's fully wired wafer-scale package is estimated at ≤~3 µW on the MXC against 25–30 µW of cooling at 20 mK [D][311].

## Engineering state of the art
| Year | Figure | Who | Tag+key |
|---|---|---|---|
| 2016-05 | Spring-mounted coaxial wires, DC–8 GHz, contact ~150 mΩ, mismatch ~10 Ω | Univ. of Waterloo | [D][532] |
| 2017-08 | Superconducting TSVs, zero via-to-via resistance below aluminium's critical temperature | Rigetti | [D][539] |
| 2020 | 10 × 20 × 200 µm TSVs carry control and readout in a bump-bonded stack | MIT Lincoln Laboratory | [D][540] |
| 2021-11 | 127 qubits, wiring on "multiple physical levels" | IBM Eagle | [C][541] |
| 2022-04 | 2 × 2 coaxmons; T1 149(38) µs; single-qubit fidelity 99.982(4)% | Oxford / OQC | [D][538] |
| 2023-03 | 64 qubits, 2 cm chip, contact probes, 96 input + 16 output lines | RIKEN consortium | [C][542] |
| 2025-04 | 256 qubits; density ×4 in the same refrigerator | RIKEN / Fujitsu | [C][51] |
| 2026-02 | >500 qubits on a 3-inch die; median T1 97 µs, T2e 129 µs | OQC | [D][311] |
| 2026 | VIO-HDK, a 48-channel module: insertion loss below 1 dB, crosstalk isolation below −50 dB, median critical current 25 mA | QuantWare | [C][1115] |

Among the register's carriers, beyond 256 gate-coupled qubits only claims exist: VIO-40K (VIO is QuantWare's vertical-wiring architecture), 40,000 lines for 10,000 qubits in chiplet modules, shipping 2028 [C][536], and Bass-D18K, 18,000 qubits with fixed couplers, shown under the same VIO 40K label with no date [C][545]; in November 2026 no processor of that scale worked yet [P][1116]. No Japanese machine has a two-qubit error in the register, and OQC's package reports coherence and readout, not gates [D][311].

A line through a chip is not a coupler through a chip. In a Nanjing University and Tencent device of May 2026, tunable couplers inside a sapphire carrier chip join qubits on the two chips bonded to its faces; what crosses the carrier chip is a two-qubit interaction, not a control or readout line, so the result is filed with ic_mcm and adds no machine to this family [P][1109].

## Manufacturing, materials & supply chain
Vias: MIT Lincoln Laboratory fabricates qubits on a TSV-bearing surface [D][540]; Rigetti's sloped walls let evaporated or sputtered films coat the via [D][539]. Pins: OQC's package manages differential thermal contraction across 3 inches with 0.5 mm pin gaps [D][311]. Stacks: QuantWare integrates "all signal conditioning components" [C][537]; KiloFab, its plant in Delft planned at 20× the 2025 capacity, was to open in 2026 [C][536] and was still being built in November 2026 [P][1116], with no report of an opening found as of 2027-01-02. Pin, via and bump yields at 10³–10⁴ contacts are unpublished as of 2026-09-26.

## Control, readout & I/O burden
Vertical delivery moves lines; it does not remove them. RIKEN's 64 qubits take 112 lines [C][542], 1.75 per qubit [S]; OQC's four-qubit device two per qubit [D][538]. For VIO-40K QuantWare announces 40,000 lines for 10,000 qubits [C][536], four per qubit [S], the same budget as its figure for a 100-qubit processor with tunable couplers, about 400 lines [C][1115]. Fixed couplers need fewer: 144 drive, flux and readout lines for the 64-qubit Tenor in Naples [C][1117], 2.25 per qubit [S]. OQC's wafer-scale package shares each line among nine qubits, control riding on readout [D][311] — ~0.11 per qubit [S]; the dimon, GENESIS's qubit [C][543], drives both modes through one control line [D][250]. At 10³ qubits that is 10²–4×10³ lines [S]; at 10⁴ QuantWare claims one cryostat [C][537]; at 10⁶ only cold multiplexing — ct_cryocmos, ct_sfq — closes the gap [S]. Loop latency is unchanged [S].

## Role in the stack
Slot 5 of "Transmon lattice with tunable couplers" and "Dual-rail erasure qubits". It **requires** ct_rt's electronics behind the vertical wiring and fab_sc's vias, pins and interposers; it and ct_rt **replace** one another ("edge-routed vs vertical signal delivery"); no **provides** edge is recorded. What it frees is the die edge, for chip-to-chip links between edge qubits [C][537] — a precondition for ic_multidie. {{N_T_CT_VIO_MACHINES_W_CAP}} register machines carry it ({{N_T_CT_VIO_PRIMARY}} as primary). RIKEN 64 and RIKEN–Fujitsu 256 are ✅ on vendor figures, VIO-40K on its announcement. The others are 🔎: Toshiko rests on the four-qubit paper and GENESIS on the dual-rail paper, and neither names the machine; for the Fujitsu 1,000-qubit machine the cited article names high-density packaging, not perpendicular wiring [P][546]; Bass-D18K's card on the D-line page pictures a module labelled "VIO 40K" (Baritone-D450's, one labelled "VIO 1K") and says nothing of the wiring [C][545]. The wiring of Fujitsu's 10,000-qubit machine is undisclosed. QuantWare's processors of 5 to 64 qubits are not among the carriers: Contralto-A is presented as "a cost-efficient upgrade path to QuantWare's VIO-powered QPUs", not as one [C][544]; Soprano-D5 and Contralto-D21 carry the label "Planar Architecture", lines routed in the chip plane [C][545]; on Tenor-D64 the sources disagree, a 2024 release naming the 176-line VIO-176 as the technology behind the 64-qubit Tenor [C][1118] and the foundry page selling 176 lines as planar [C][1119]. Gap G-vio, answered: lines per qubit span 0.11–4, the upper end a ratio of announced capacities; routing-layer count is undisclosed by every carrier.

## Evidence — how the numbers were measured
Line crosstalk is published in full only as OQC's four-qubit selectivity matrix [D][538]. QuantWare gives one figure, below −50 dB on the 48-channel VIO-HDK, from cryogenic measurements with no frequency range, line pairs or statistic [C][1115]; RIKEN and Fujitsu publish none in the sources opened, as of 2026-09-26. OQC's package is the one many-qubit dataset: median T1, T2e ~100 µs over ~100 qubits, readout fidelity 97.5% and qubit temperature 36 mK over 54 [D][311]. Missing: simultaneous benchmarks over >100 lines; contact yield across thermal cycles.

Not published: whether IBM's Eagle-generation signals enter through the chip face; Rigetti Ankaa's signal delivery; QuantWare's impedance and yield data for VIO, and a measured heat load (the whitepaper's is a thermal simulation [C][1115]); and, for OQC's package with nine-way sharing over 56 cells, the number of lines entering the package and whether its qubits are coupled.

## Actors & economics
**Who.**

| Organisation | Role | Country | What exactly they do with this technology | Evidence |
|---|---|---|---|---|
| RIKEN | research | JP | Contact-probe package, 64 qubits | [C][542] |
| Fujitsu | developer | JP | 256-qubit unit-cell tiling; 1,000 qubits announced for 2026, no launch found as of 2027-01-02 | [C][51] |
| Oxford Quantum Circuits | developer | UK | Coaxmon on Toshiko and GENESIS; wafer-scale package | [C][543][D][311] |
| QuantWare | supplier | NL | VIO chip stack: the 48-channel VIO-HDK on sale, VIO-1K for 2027, VIO-40K for 2028 | [C][537][C][1115] |
| MIT Lincoln Laboratory | research | US | TSVs in bump-bonded stacks | [D][540] |
| Rigetti Computing | developer | US | Superconducting TSV process | [D][539] |
| IBM | developer | US | Multi-level wiring (Eagle) | [C][541] |

**Money.**
- 2026-05-05 · QuantWare · Series B naming VIO-40K and KiloFab; new investors Intel Capital, In-Q-Tel and ETF Partners, no lead named · USD 178 M · announced [C][547]
- 2026-06-02 · OQC · Series C led by Bullhound Capital, coaxmon not named · GBP 260 M · announced [C][60]

**Market & supply chain.** RIKEN/Fujitsu and OQC build their own packages; QuantWare sells VIO to "scale the qubit chiplets and designs of third parties" [C][547]. Serves G2–G4 (transmon) and G3–G4 (dual-rail).

**IP & standards.** OQC calls the coaxmon "patented" [C][543], no number traced; QuantWare pitches VIO-40K as the standard of its Quantum Open Architecture [P][495]. No standards body, as of 2026-09-26.

**Roadmaps & track record.** In July 2020 RIKEN aimed for a 64-qubit device "within the next three years" [C][534] and opened it on 2023-03-27 [C][542] — kept. Fujitsu scheduled 1,000 qubits for 2026 [C][51], or fiscal 2026, to March 2027 [R][G:FUJITSU-1000Q]; its quantum page no longer names them [C][75], and no launch was found as of 2027-01-02. QuantWare: VIO-HDK now, VIO-1K in 2027, VIO-40K in 2028 [C][1115], the last as in its release of 2025 [C][536]; its VP of Product expects the first 10,000-qubit systems to run by the end of the decade [P][1116].

**Strategic reading.** Past ~100 qubits vertical entry decides whether a die tiles, not whether a refrigerator can feed it; value moves to via, bump and pin capacity and to whoever first publishes crosstalk and yield at scale.

## Outlook & open questions
Confirm if, by 2027-12-31, a vertically wired processor above 256 qubits publishes two-qubit errors with simultaneous crosstalk; demote if Fujitsu's 1,000-qubit machine passes 2026-12-31 undisclosed or VIO-40K slips past 2028. The first of these dates has passed with no launch found as of 2027-01-02; Fujitsu's fiscal 2026 runs to 2027-03-31. Open questions. (1) What pitch holds selectivity below −40 dB at 1 mm qubit spacing? (2) Can non-galvanic pins serve flux-tuned couplers? (3) What is contact yield per thermal cycle at 10⁴ pins? (4) Does nine-way line sharing survive coupled qubits and gates? (5) At what scale does the stack's own heat bind?

## References
[51] Fujitsu Limited and RIKEN, “Fujitsu and RIKEN develop world-leading 256-qubit superconducting quantum computer,” Fujitsu Global, Apr. 22, 2025. [Online]. Available: https://info.archives.global.fujitsu/global/about/resources/news/press-releases/2025/0422-01.html [C]
[60] A. Curbison, “OQC raises £260m in Europe's largest ever private quantum computing funding round,” OQC, Jun. 2, 2026. [Online]. Available: https://oqc.tech/company/newsroom/series-c [C]
[75] Fujitsu, “Fujitsu Quantum.” [Online]. Available: https://global.fujitsu/en-global/technology/research/quantum [C]
[250] J. Wills, M. T. Haque, and B. Vlastakis, “Error-detected coherence metrology of a dual-rail encoded fixed-frequency multimode superconducting qubit,” [arXiv:2506.15420](https://arxiv.org/abs/2506.15420), Jun. 2025. [D]
[311] O. W. Kennedy *et al.*, “Design and Operation of Wafer-Scale Packages Containing >500 Superconducting Qubits,” [arXiv:2602.12773](https://arxiv.org/abs/2602.12773), Feb. 2026. [D]
[495] M. Abdel-Kareem, “QuantWare Debuts VIO-40K™ Architecture to Enable 10,000-Qubit Superconducting Processors,” Quantum Computing Report, Dec. 10, 2025. [Online]. Available: https://quantumcomputingreport.com/quantware-debuts-vio-40k-architecture-to-enable-10000-qubit-superconducting-processors/ [P]
[532] J. H. Béjanin *et al.*, “The Quantum Socket: Three-Dimensional Wiring for Extensible Quantum Computing,” *Phys. Rev. Appl.*, vol. 6, Art. no. 044010, 2016, doi: [10.1103/PhysRevApplied.6.044010](https://doi.org/10.1103/PhysRevApplied.6.044010). [arXiv:1606.00063](https://arxiv.org/abs/1606.00063). [D]
[533] J. Rahamim *et al.*, “Double-sided coaxial circuit QED with out-of-plane wiring,” *Appl. Phys. Lett.*, vol. 110, no. 22, Art. no. 222602, May 2017, doi: [10.1063/1.4984299](https://doi.org/10.1063/1.4984299). [arXiv:1703.05828](https://arxiv.org/abs/1703.05828). [D]
[534] RIKEN, “Wiring a new path to scalable quantum computing,” Jul. 3, 2020. [Online]. Available: https://www.riken.jp/en/news_pubs/research_news/rr/20200703_2/index.html [C]
[535] S. Tamate, Y. Tabuchi, and Y. Nakamura, “Toward Realization of Scalable Packaging and Wiring for Large-Scale Superconducting Quantum Computers,” *IEICE Trans. Electron.*, vol. E105.C, no. 6, pp. 290–295, Jun. 2022, doi: [10.1587/transele.2021SEP0007](https://doi.org/10.1587/transele.2021SEP0007). [G]
[536] QuantWare, “QuantWare announces scaling breakthrough with VIO-40K™, delivering 10,000 qubit Quantum Processors for the first time,” Dec. 8, 2025. [Online]. Available: https://quantware.com/news/quantware-announces-scaling-breakthrough-with-vio-40k [C]
[537] QuantWare, “Technology — VIO™ 3D Scaling Architecture.” [Online]. Available: https://quantware.com/technology [C]
[538] P. A. Spring *et al.*, “High coherence and low cross-talk in a tileable 3D integrated superconducting circuit architecture,” *Sci. Adv.*, vol. 8, no. 16, Art. no. eabl6698, Apr. 2022, doi: [10.1126/sciadv.abl6698](https://doi.org/10.1126/sciadv.abl6698). [arXiv:2107.11140](https://arxiv.org/abs/2107.11140). [D]
[539] M. Vahidpour *et al.*, “Superconducting Through-Silicon Vias for Quantum Integrated Circuits,” [arXiv:1708.02226](https://arxiv.org/abs/1708.02226), Aug. 2017. [D]
[540] D.-R. W. Yost *et al.*, “Solid-state qubits integrated with superconducting through-silicon vias,” *npj Quantum Inf.*, vol. 6, Art. no. 59, 2020, doi: [10.1038/s41534-020-00289-8](https://doi.org/10.1038/s41534-020-00289-8). [arXiv:1912.10942](https://arxiv.org/abs/1912.10942). [D]
[541] J. Chow, O. Dial, and J. Gambetta, “IBM Quantum breaks the 100‑qubit processor barrier,” IBM Quantum Computing Blog, Nov. 16, 2021. [Online]. Available: https://www.ibm.com/quantum/blog/127-qubit-quantum-processor-eagle [C]
[542] NTT (joint release of RIKEN, AIST, NICT, Osaka University, Fujitsu and NTT), “Japanese joint research group launches quantum computing cloud service: Opening access to Japan's first superconducting quantum computer,” Mar. 24, 2023. [Online]. Available: https://group.ntt/en/newsrelease/2023/03/24/230324a.html [C]
[543] Oxford Quantum Circuits, “Devices – OQC,” OQC. [Online]. Available: https://oqc.tech/tech/devices/ [C]
[544] QuantWare, “Introducing Contralto-A: a QPU for quantum error correction,” Feb. 25, 2025. [Online]. Available: https://quantware.com/news/introducing-contralto-a-qpu-for-quantum-error-correction [C]
[545] QuantWare, “D-line QPUs — Build bigger, scale faster.” [Online]. Available: https://quantware.com/product/processors/d-line [C]
[546] M. Swayne, “How Fujitsu Is Tackling a 10,000-Qubit Quantum Computer for Practical Applications,” The Quantum Insider, Dec. 8, 2025. [Online]. Available: https://thequantuminsider.com/2025/12/08/how-fujitsu-is-tackling-a-10000-qubit-quantum-computer-for-practical-applications/ [P]
[547] QuantWare, “QuantWare Raises $178 Million to Build World’s Most Powerful Quantum Processors at an Industrial Scale,” May 5, 2026. [Online]. Available: https://quantware.com/news/quantware-raises-178-million [C]
[1109] X. Liao *et al.*, “Breaking the scalability barrier via a vertical tunable coupler in 3D integrated transmon system,” [arXiv:2605.11488](https://arxiv.org/abs/2605.11488), May 2026. [P]
[1115] QuantWare, “Hyperscaling quantum processors with VIO™,” QuantWare whitepaper, 2026. [Online]. Available: https://hs-9202776.f.hubspotemail.net/hubfs/9202776/Whitepaper_QuantWare.pdf Also https://quantware.com/articles/whitepaper-hyperscaling-quantum-processors-with-vio-tm. [C]
[1116] K. Loohuis, “Delft explores three paths from quantum lab to factory,” Techzine Global, Nov. 16, 2026. [Online]. Available: https://www.techzine.eu/blogs/infrastructure/145838/delft-explores-three-paths-from-quantum-lab-to-factory/ [P]
[1117] QTLab, University of Naples Federico II, “Quantum Computing Center.” [Online]. Available: https://www.qtlab.unina.it/labs/icsc-qc1-quantum-computing-ccenter/ [C]
[1118] QuantWare, “QuantWare introduces VIO to Foundry Services to provide fabrication of 100+ qubit devices to its customers,” Sep. 3, 2024. [Online]. Available: https://quantware.com/news/quantware-introduces-vio [C]
[1119] QuantWare, “Foundry Services — Hyper-scale your qubit chip design with VIO™.” [Online]. Available: https://quantware.com/product/foundry-services [C]
