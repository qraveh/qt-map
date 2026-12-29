---
id: fab_sc
name: Superconducting-qubit lithography (Al/AlOx/Al junctions, Nb wiring, 300 mm)
layer: "10 Manufacturing"
status: demonstrated
since: 2007
one_line: "300 mm junction lithography and post-fabrication frequency trimming (laser annealing, ABAA) set the frequency spread every superconducting architecture inherits."
verdict: "Real: 300 mm optical lithography yields 393/400 working qubits, at 5–7% frequency spread (10–14% in junction resistance); trimming lands 97.4% on target. Anderon is an LOI — demote if no non-IBM wafer ships by end-2027."
updated: 2026-12-29
---

Λ = error-suppression factor per code-distance step; QBI = DARPA Quantum Benchmarking Initiative (Stage A concept → B R&D plan → C government V&V); G1–G7 = the report's goal classes (see Actors & economics).

## Identity & lineage

A Josephson junction is two superconductors across a ~1–2 nm oxide barrier whose area and oxidation fix the critical current and hence the qubit frequency. This node is the process patterning those junctions and their niobium wiring at wafer scale — not a qubit. Lineage: e-beam Dolan-bridge Al/AlOx/Al junctions from the 2007 transmon (Koch et al., Yale), then 193 nm immersion lithography and etch on CMOS lines [D][293]. A gap-engineered variant widens the recipe without leaving it: junction leads of unequal thickness (18 nm and 100 nm of Al, a gap difference δΔ/h ≈ 10 GHz), a 150 nm sputtered Nb ground plane and island capped in situ with 10 nm of Au, and 300 nm low-gap Al bandages placed as quasiparticle traps away from the barrier; such a transmon took more than ten times the near-infrared optical power of an all-Al twin before excess relaxation appeared [P][939]. Out of scope here: the Nb/Al-AlOx/Nb multilayer processes of superconductor digital circuits, a separate process family [G][955].

Attributes. **Carrier affinity 1.0** — fully fabricated: the manufacturing step itself, with no carrier, mobility, readout or control. **Manufacturing** — Nb wiring and Al/AlOx junctions on 200→300 mm silicon or sapphire; the error passed downstream is coherent (frequency offset, collision), not stochastic.

## Physics & limits

Ambegaokar–Baratoff ties critical current to normal-state resistance, and $f_{01}\approx(\sqrt{8E_JE_C}-E_C)/h$, so $R_n$ spread reaches frequency at half weight. imec measured ~8% RSD in junction resistance across a 300 mm wafer (7,872 test structures) and ~4% within a die, both for large junctions; at qubit junction sizes the area scatter adds, and qubit frequencies spread 5–7% RSD — 10–14% in resistance [D][293]. That is a lattice problem, not a device problem: fixed-frequency neighbours must clear collision windows tens of MHz wide on a ~5 GHz qubit, so 5% spread (≈250 MHz, 1σ) leaves no collision-free yield at lattice scale. Trimming is a precondition, not an optimisation — alternating-bias assisted annealing moves junction resistance >70% and lands 97.4% of junctions on target [D][294]. At wafer scale the yield is a chain, not one number: on the one wafer reported, of 136 chiplets 83 pass the resistance screen and 74 come through tuning without a short, 54% of that wafer, while the 98.8% in the paper's abstract counts qubit components among the screened chiplets [P][1107].

The second floor is dielectric loss: amorphous AlOx and interface oxides host two-level systems capping $T_1$ in the tens-to-low-hundreds of µs. imec's 300 mm devices give median $T_1$ 75 µs, best 161 µs, best $T_{2e}$ 245 µs, over a 42–113 µs centre-to-edge gradient that is a process signature, not scatter [D][293]. TLS drift hourly, and quasiparticle bursts set a floor lithography cannot touch [D][G:WILLOW-QEC-2024-12]. What moves it: epitaxial barriers and Ta/Nb base metal; tuneable couplers ease the first floor's frequency collisions, not the loss. On Ta-on-Si transmons the two roles separate: hours-long $T_1$ excursions were traced to single strongly coupled TLS diffusing into resonance, which the authors place near the junction, while capacitor and substrate TLS set the average — so junction material is a lever distinct from the capacitor process [P][1012]. Cleaner stacks do not empty the bath: Ta-on-sapphire transmons with Al/AlOx/Al junctions host weakly coupled (kHz-range) TLS with intrinsic lifetimes above one second [P][1005].

## Engineering state of the art

Best on a genuine 300 mm CMOS line: 393 of 400 qubits functional [D][293] — but at the frequency spread above, so trimming or tuneability is still required downstream.

| Year | Figure | Who | Tag+key |
|---|---|---|---|
| 2024-08 | ABAA trimming: 97.4% targeting success, >70% tuning range | Rigetti | [D][294] |
| 2024-09 | 300 mm optical-litho transmons: 393/400 functional, median $T_1$ 75 µs, frequency RSD 5–7% | imec | [D][293] |
| 2025-11 | Loon on 300 mm Albany: c-couplers, multilayer low-loss routing | IBM | [C][49] |
| 2026-02 | Wafer-scale package: >500 qubits per 3-inch sapphire die, readout 97.5% median (n=54) | OQC | [P][311] |
| 2026-05 | Anderon, pure-play 300 mm quantum foundry: $1 B CHIPS + $1 B IBM | IBM / US DoC | [G][798] |
| 2026-08 / 2026-12 | ABAA at wafer scale: of 136 nine-qubit chiplets on a 150 mm wafer 83 pass the room-temperature screen and 74 finish tuning without a short, 738 of 747 qubit components (98.8%); resistance precision σ = 0.50 ± 0.05%; on the one processor measured cold, frequency error 132 ± 30 MHz against 9 ± 12 MHz predicted | Rigetti | [P][1107] |

Dominant error term: coherent frequency error — spread, collisions, drift. TLS-limited $T_1$ is what the process cannot remove.

## Manufacturing, materials & supply chain

Dolan-bridge shadow evaporation still produces most published qubits; the CMOS route means 193i patterning, RIE, Nb wiring, TSVs, bump bonds. Its advantage is statistics and throughput, not coherence: imec's median $T_1$ matches e-beam devices, its metrology does not. Trade press claims ~30× device output versus 200 mm; IBM's release states no multiple [P][299]. Tooling is unremarkable, so the scarce asset is recipe and trimming capability; single points of failure are refrigerator capacity, high-resistivity silicon and sapphire, and Nb etch expertise shared with the SFQ chain. Cost per wafer is not quotable. Export exposure is indirect: the BIS rule of 2024-09-06 controls cryogenic wafer probers (3B904), sub-4.5 K cryogenic electronics (3A901) and quantum computers by qubit count and C-NOT error together, from 34 qubits at ≤ 10⁻⁴ to any error from 2,000 qubits (4A906) [G:BIS-3A901A-CRYOCMOS], but no ECCN names junction lithography [G][301]. Where the junction module sits in the flow matters as much as its recipe: forming the junctions before the shunting capacitors reduced the wafer-to-wafer variation in junction resistance, the earlier lithography and etch steps having damaged the substrate surface [D][1013]. In flip-chip modules the two dies take separate flows — thick resist, spacers and 20 µm indium bumps only on the control die, junctions before 200 nm indium pads on the qubit die — and the leaner qubit die keeps a single-photon $Q_{int}$ of (1.93 ± 0.40)×10⁶ against (0.90 ± 0.11)×10⁶ [P][1014]. The Al/AlOx/Al route also reaches the thick, µm²-area barriers of merged-element transmons without hours-long high-pressure oxidation: an extra aluminium layer under 1 nm, oxidised like the first (130 mbar, 20 min) inside the in-situ bandaged Niemeyer–Dolan process, tuned critical current density from 0.48 to 7.7 A cm⁻² (working point 2 A cm⁻² at 0.1 nm), with barriers estimated at 2.7–3.1 nm; at these areas the 4.1% mean spread in resistance coincides with the 4.1% spread in junction area, and four nominally identical qubits spread 0.98% in frequency [D][1039].

## Control, readout & I/O burden

No control or readout of its own; it sets the ceiling others hit, through escape density and frequency targeting. OQC's package is the current bound: >500 qubits on one die, out-of-plane coax, no wire bonds, 56 nine-to-one readout multiplexing cells — and no per-qubit control lines as measured [P][311], so it is a packaging result, not a processor. At 10³ per die the constraint is collisions; at 10⁴ escape density and routing, what Loon targets [C][49]; at 10⁶ no fabricated design exists.

## Role in the stack

Root node of the superconducting family: it requires nothing upstream and provides for transmon, fluxonium, the rf-SQUID flux qubit and planar bosonic modes, plus long-range c-couplers, millikelvin SFQ control, flux-DAC multiplexing, vertical signal delivery, multi-die packaging, multi-chip modules with l-couplers, and cryogenic microwave links. Architectures served: transmon, bosonic cat/GKP, dual-rail erasure, annealing. For a bosonic mode it is the planar alternative to machined 3D cavities. Fan-in is zero, yet its fan-out is the family's widest and every downstream node inherits its spread and yield. It adds nothing to the derived clock (derived clock = sum of the syndrome round: gate layers + transport + readout + reset, 0.65 µs on the transmon lattice) but bounds how many qubits reach it.

## Evidence — how the numbers were measured

Frequency is predicted from junction resistance via Ambegaokar–Baratoff, then confirmed spectroscopically after packaging, so the statistic that matters is $R_n$ RSD — published by nobody except imec [D][293]. RB, XEB and cycle benchmarking measure a calibrated lattice, blind to dies discarded and pre-trim collision rates. ABAA's 97.4% is a targeting-success rate from an optimised study, not a worst-case bound [D][294]. The 2026 wafer-scale study separates prediction from cold measurement, on one four-chiplet processor: 9 ± 12 MHz of frequency error predicted from room-temperature resistance against 132 ± 30 MHz measured, the difference dominated by an offset common to all four chiplets, which the authors attribute to the charging energy of the assembled flip-chip device and to the calibration of the Ambegaokar–Baratoff coefficient; inside a chiplet the spread is 20.0 MHz against 6.6 MHz predicted. A chiplet that leaves tuning without a short is thus not yet a chiplet qualified cold [P][1107]. OQC's numbers are sub-sampled: readout over 54 of >500 sites, 105/108 operational on the characterised subset [P][311]. Conflict: OQC's abstract gives a ~100 µs median for $T_1$ and $T_{2e}$ together; its body gives $T_1$ 97 µs and $T_{2e}$ 129 µs over 105 qubits [P][311].

IBM's 2026-05-21 release gives Anderon as a letter of intent subject to definitive documents, with no execution announced by 4 Sep 2026, yet IBM's 2026-08-26 HRL release already calls Anderon "its quantum wafer foundry". The "≈30× device output versus 200 mm" appears only in trade press [299]; IBM's own release states no multiple. The PatSnap H10N 60 counts [312] are portfolio-wide patent records. Not published: a per-wafer or per-qubit cost for any 300 mm superconducting-qubit line; a dated patent family specific to Nb/Al junction lithography at 300 mm; whether Google's Goleta purchase is fab capacity, and the wafer size of its Santa Barbara fabrication facility [805]; and whether the Nb wiring stack of imec's 300 mm line, which uses Al/AlOx/Al overlap junctions, matches IBM's approach. Coherence figures compare processes only with the protocol stated: on one flux-tunable Al-on-Si transmon the median Q of eight repeats over three days spread by 74% at a single frequency, 37% over a 50 MHz sweep and 6% over a 2.7 GHz SWAP-spectroscopy sweep, and by 10–24% across four thermal cycles in 326 days [P][1015]. Surface treatments need the same care: atomic-layer etching of Nb leaves an oxyfluoride surface with 18 at.% fluorine against 1% untreated, validated by DC transport only, its microwave loss unmeasured [P][1016].

## Actors & economics

**Who.**

| Organisation | Role | Country | What exactly they do with this technology | Evidence |
|---|---|---|---|---|
| Anderon | supplier | US | Proposed pure-play 300 mm quantum wafer foundry | [G][798] |
| IBM | developer | US | Fabricates Nighthawk and Loon on 300 mm Albany | [C][49] |
| imec | research | BE | 300 mm optical-litho transmons, published yield | [D][293] |
| Rigetti | developer | US | ABAA junction trimming on its own line | [D][294] |
| OQC | developer | UK | Wafer-scale package, >500 qubits per die | [P][311] |
| GlobalFoundries | supplier | US | $375 M CHIPS LOI, multi-modality foundry | [G][300] |
| US Dept of Commerce | regulator | US | CHIPS letters of intent, $2.013 B | [G][300] |

**Money.**
- 2026-05-21 · Anderon · CHIPS LOI plus IBM equity · $1 B CHIPS + $1 B IBM cash and IP · US Dept of Commerce · within $2.013 B across nine firms · LOI, unexecuted [G][798][G:CHIPS-LOI-2026-05]
- 2026-05-21 · GlobalFoundries · CHIPS LOI, multi-modality foundry · $375 M · US Dept of Commerce · — · LOI [G][300]
- 2026-06-02 · IBM · commitment, quantum overall · >$10 B / 5 yr · — · announced [C][57]
- 2026-08-26 · IBM · HRL acquisition completed, naming an Anderon collaboration · undisclosed · — · completed [C][204]

**Market & supply chain.** No merchant superconducting-qubit foundry operates as of 4 Sep 2026: the 300 mm lines with published qubit data are IBM's captive Albany line and imec's research pilot, Google fabricates captively in Santa Barbara at an unpublished wafer size [P][805], and the proposed merchant line is funded by its prospective customers' largest competitor. Binding scarcities are refrigerator capacity and process know-how, not tools; unit economics are not quotable. G3 and G4 pay directly, G7 indirectly; G1, G2, G5, G6 fund nothing.

**IP & standards.** PatSnap's landscape of 2026-06-30 counts 783 IBM and 357 Google patent records in superconducting devices (IPC H10N 60) [P][312][G:PATSNAP-2026-06]. No patent family specific to 300 mm junction lithography carries a named assignee and year; no standards body governs these processes.

**Roadmaps & track record.** Anderon (promised 2026-05-21 · foundry serving vendors worldwide · status 2026-09-03: LOI only, yet IBM's 2026-08-26 release calls it "its quantum wafer foundry") [G][798][C][204]. Rigetti/ABAA (2024-08 · production frequency targeting · in use under the 108-qubit product, whose 99.5% two-qubit target slipped to "later 2026") [D][294][C][36]. IBM's fabrication milestones land on schedule; its merchant-access promise has no record.

**Strategic reading.** If 300 mm superconducting fab scales, IBM wins twice — vertically integrated, and landlord to everyone else's capacity. Fabless vendors win only with a neutral foundry, which does not exist. Losers are vendors whose differentiator is fabrication skill, not architecture. The threat is capture, not substitution: every superconducting architecture needs this node, and equipment suppliers have no bargaining power against its owner.

## Outlook & open questions

Confirm by end-2027 if Anderon executes definitive CHIPS documents and fabricates for a named non-IBM customer; demote the merchant-foundry framing if only IBM designs emerge. Best case by 2029: two or more independent 300 mm lines with published cross-foundry uniformity and post-trim residuals below 1% frequency RSD. Worst case: Anderon stays captive. Open questions: does any line publish post-trim collision yield; can epitaxial barriers lift median $T_1$ above 200 µs; does a merchant European or Asian line emerge?

## References
[36] Rigetti Computing, Inc., “Rigetti Announces General Availability of 108-Qubit System,” Apr. 7, 2026. [Online]. Available: https://investors.rigetti.com/news-releases/news-release-details/rigetti-announces-general-availability-108-qubit-system [C]
[49] IBM, “IBM Delivers New Quantum Processors, Software, and Algorithm Breakthroughs on Path to Advantage and Fault Tolerance,” Nov. 12, 2025. [Online]. Available: https://newsroom.ibm.com/2025-11-12-ibm-delivers-new-quantum-processors,-software,-and-algorithm-breakthroughs-on-path-to-advantage-and-fault-tolerance [C]
[57] IBM Quantum, “Why IBM is investing $10 billion into quantum computing,” Jun. 2, 2026. [Online]. Available: https://www.ibm.com/quantum/blog/10-billion-investment-faq [C]
[204] IBM, “IBM Completes Acquisition of HRL Laboratories to Accelerate the Future of Quantum,” Aug. 26, 2026. [Online]. Available: https://newsroom.ibm.com/2026-08-26-ibm-completes-acquisition-of-hrl-laboratories-to-accelerate-the-future-of-quantum [C]
[293] J. Van Damme *et al.*, “Advanced CMOS manufacturing of superconducting qubits on 300 mm wafers,” *Nature*, vol. 634, no. 8032, pp. 74–79, Oct. 2024, doi: [10.1038/s41586-024-07941-9](https://doi.org/10.1038/s41586-024-07941-9). [D]
[294] D. P. Pappas *et al.*, “Alternating-bias assisted annealing of amorphous oxide tunnel junctions,” *Communications Materials*, vol. 5, no. 1, Art. no. 150, Aug. 2024, doi: [10.1038/s43246-024-00596-z](https://doi.org/10.1038/s43246-024-00596-z). [D]
[299] L. James, “IBM spins off America's first quantum chip foundry with $2 billion in federal and private funding — newly-minted 'Anderon' foundry to offer 300mm quantum wafer fab and manufacturing services,” Tom's Hardware, May 26, 2026. [Online]. Available: https://www.tomshardware.com/tech-industry/quantum-computing/ibm-spins-off-americas-first-quantum-chip-foundry-with-2-billion-in-federal-and-private-funding [P]
[300] National Institute of Standards and Technology, “Department of Commerce Announces Letters of Intent With 9 Companies for $2 Billion to Accelerate U.S. Leadership in Quantum Computing,” NIST News, May 21, 2026. [Online]. Available: https://www.nist.gov/news-events/news/2026/05/department-commerce-announces-letters-intent-9-companies-2-billion [G]
[301] US Department of Commerce, Bureau of Industry and Security, “Commerce Control List Additions and Revisions; Implementation of Controls on Advanced Technologies Consistent With Controls Implemented by International Partners,” *Federal Register*, vol. 89, p. 72926, Sep. 6, 2024. [Online]. Available: https://www.federalregister.gov/documents/2024/09/06/2024-19633/commerce-control-list-additions-and-revisions-implementation-of-controls-on-advanced-technologies [G]
[311] O. W. Kennedy *et al.*, “Design and Operation of Wafer-Scale Packages Containing >500 Superconducting Qubits,” [arXiv:2602.12773](https://arxiv.org/abs/2602.12773), Feb. 2026. [P]
[312] PatSnap, “Quantum Computing Patent Landscape 2026,” Jun. 30, 2026. [Online]. Available: https://www.patsnap.com/resources/blog/rd-blog/quantum-computing-patent-landscape/ [P]
[798] IBM, “IBM and U.S. Department of Commerce Announce America's First Purpose-Built Quantum Foundry, Supported by Proposed $1 Billion CHIPS Award,” May 21, 2026. [Online]. Available: https://newsroom.ibm.com/ibm-and-u-s-department-of-commerce-announce-americas-first-purpose-built-quantum-foundry [G]
[805] I. Hamm, “Google Buys 83,000-Square-Foot Campus in Goleta for $32.5M,” The Santa Barbara Independent, Aug. 24, 2026. [Online]. Available: https://www.independent.com/2026/08/24/google-buys-83000-square-foot-campus-in-goleta-for-32-5m/ [P]
[939] T. H. Haug *et al.*, “A quasiparticle-protected superconducting qubit,” [arXiv:2610.12227](https://arxiv.org/abs/2610.12227), Oct. 2026. [P]
[955] M. Chen *et al.*, “A double-active-layer Nb-based fabrication process for superconducting digital integrated circuits,” *Supercond. Sci. Technol.*, vol. 39, no. 10, Art. no. 105024, Oct. 2026, doi: [10.1088/1361-6668/aeaeb2](https://doi.org/10.1088/1361-6668/aeaeb2). [G]
[1005] M. Féchant *et al.*, “Superconducting circuits host two-level systems with lifetimes exceeding one second,” [arXiv:2610.21853](https://arxiv.org/abs/2610.21853), Oct. 2026. [P]
[1012] A. Yang *et al.*, “Real-Time Correlation of Relaxation, Dephasing, and Two-level System Dynamics in Transmon Qubits,” [arXiv:2610.34485](https://arxiv.org/abs/2610.34485), Oct. 2026. [P]
[1013] H. K. Kim *et al.*, “Improvement of Josephson junction uniformity via early‐stage junction formation for scalable qubit production,” *Supercond. Sci. Technol.*, vol. 39, no. 10, Art. no. 105020, Oct. 2026, doi: [10.1088/1361-6668/aeaddc](https://doi.org/10.1088/1361-6668/aeaddc). [D]
[1014] L. Richard *et al.*, “Accurate gap control of 3D-integrated superconducting quantum circuits using asymmetric indium architecture and multi-angle flip-chip bonding,” [arXiv:2610.21435](https://arxiv.org/abs/2610.21435), Oct. 2026. [P]
[1015] J. Minguzzi *et al.*, “Reproducible distributions of energy-relaxation times in superconducting qubits from broadband SWAP spectroscopy,” [arXiv:2611.33854](https://arxiv.org/abs/2611.33854), Nov. 2026. [P]
[1016] L. B. H. Wyatt, A. A. Hossain, Y. Yan, and A. J. Minnich, “Atomic layer etching of niobium via alternating O2 and H2/SF6 plasma exposures,” [arXiv:2611.26735](https://arxiv.org/abs/2611.26735), Nov. 2026. [P]
[1039] E. Daum, B. Berlitz, S. Deck, A. V. Ustinov, and J. Lisenfeld, “Parasitic Two-Level Systems in Merged-Element Transmon Qubits,” *Phys. Rev. Appl.*, Oct. 2026, doi: [10.1103/g3nf-fp61](https://doi.org/10.1103/g3nf-fp61). [arXiv:2509.22593](https://arxiv.org/abs/2509.22593). [D]
[1107] X. Wang *et al.*, “Scaling Alternating-Bias-Assisted Annealing for Precision Transmon Frequency Targeting on Superconducting Quantum Processors,” [arXiv:2608.27789](https://arxiv.org/abs/2608.27789), Aug. 2026. [P]
