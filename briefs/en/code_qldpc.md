---
id: code_qldpc
name: Non-local qLDPC codes (bivariate bicycle, 'gross')
layer: "7 Code"
status: emerging
since: 2025
one_line: Sparse high-rate stabiliser codes on a degree-6 torus that cut physical-per-logical overhead roughly tenfold against the surface code.
verdict: Real overhead win, proven only at distance 3–5 on 32–40 physical qubits; without a delivered long-range-coupled module by end-2027 it stays a paper advantage.
updated: 2026-12-29
---

Λ = error-suppression factor per code-distance step; QBI = DARPA Quantum Benchmarking Initiative (Stage A concept → B R&D plan → C government V&V); G1–G7 = the report's goal classes.

## Identity & lineage

A bivariate bicycle (BB) code is a CSS stabiliser code whose two parity-check matrices are polynomials in a pair of commuting cyclic shifts, so the checks tile a torus: every check touches six qubits, every qubit sits in six checks. Four neighbours are near, two are long-range wraps — sparsity and high rate bought with non-planar connectivity. The lineage runs from MacKay's bicycle codes and Tillich–Zémor hypergraph products through Panteleev–Kalachev lifted products to Bravyi, Cross, Gambetta, Maslov, Rall and Yoder, Nature 627, 778 (2024-03-27), whose [[144,12,12]] "gross code" holds 12 logical in 288 physical qubits at a circuit-level threshold of 0.8%, against ≈3,000 physical for the same 12 logical in the surface code at p = 0.1% [D][248].

Attributes (technology graph): carrier affinity 0.5 — a code layer, indifferent between natural and fabricated carriers but inheriting their errors. Characteristic time: none of its own; entangling neither deterministic nor heralded here. Readout: none of its own — it consumes fast non-destructive mid-circuit syndrome measurement from the carrier. Mobility: long-range, the defining requirement. Control modality: none, at no placement. Error structure as the code sees it: Pauli. Manufacturing: none.

## Physics & limits

The code sets no energy scale, only an accounting rate: k/n and syndrome depth. The gross code encodes one twelfth of its data qubits, and its depth-7 syndrome circuit costs seven two-qubit layers plus a measurement per round — the surface code's depth, on a graph the hardware does not have [D][248]. The floor is the threshold, 0.8% under circuit-level depolarising noise [D][248]; below it, suppression per distance step beats the surface code because the block carries more logical qubits per unit of syndrome information, not because any qubit is better.

Two structural penalties are real. Distance is not free: distance 12 in 288 qubits needs the long-range wraps, and deleting them collapses the family to something a heavy-hex lattice can host, rate advantage gone. Decoding is harder: the Tanner graph has short cycles, so minimum-weight matching does not apply and plain belief propagation does not converge; the practical choices are BP with ordered-statistics post-processing (accurate, too slow) or Relay-BP [S][48]. The worst failure mode is anything the code does not see as Pauli — leakage, ion or atom loss — a sparse code having fewer redundant checks to localise a hyper-edge. Erasure conversion and leakage removal move this floor further than better gates.

## Engineering state of the art

Best demonstrated as of 3 Sep 2026: IonQ's eight codes on one 40-ion chain (June 2026, revised 14 Sep 2026) — break-even within error bars in one code the paper does not identify, 3.95 ± 0.68 s against 3.84 ± 0.48 s physical; the best bivariate bicycle lifetime in its Table II is [[24,4,4]]'s 3.39 ± 0.47 s, and [[18,4,3]], 4 logical qubits in 18 data ions, reaches 2.48 ± 0.40 s [D][109]. Typical at scale: nothing — no BB code has run on more than 40 physical qubits (IonQ's [[30,4,5]], ancillas included), and logical gates exist in one experiment only: Clifford gates acting on the whole [[18,4,4]] block of a 36-qubit transmon processor, with no gate between two blocks and none outside the Clifford group [P][1079].

**Records timeline**

| Year | Figure | Who | Tag+key |
|---|---|---|---|
| 2024-03 | [[144,12,12]]: 288 physical for 12 logical, threshold 0.8%, ≈10× fewer qubits than surface code | IBM | [D][248] |
| 2025-05 | First BB code on hardware: [[18,4,4]] on 32 transmons, 8.91 ± 0.17% per logical qubit per cycle — above physical error | Zhejiang University | [D][74] |
| 2025-06 | Modular architecture: 288-qubit module + 90-qubit logical processing unit, 5,000 physical → 121 logical at p = 10⁻³ | IBM | [S][496] |
| 2025-10 | Gross-code decoding on FPGA: 24 ns belief-propagation iteration, under 1 µs mean per cycle at p < 3×10⁻³ | IBM | [S][48] |
| 2026-06 / 2026-09 | First qLDPC break-even, within error bars: 3.95 ± 0.68 s in one code vs 3.84 ± 0.48 s physical (3.3 ± 0.9 s in the June version, revised in the arXiv version of 14 Sep 2026; leakage post-selected), 9× better logical error than the transmon run | IonQ | [D][109] |
| 2026-10 | Real-time decoder for a high-rate code outside the BB family: [[512,174,8]] 3D product code, rate 33.98%, a min-sum ensemble on FPGA at 5.1 µs mean and 97.9 µs at the cap for one core and one syndrome round at p = 10⁻⁴; no processor, and the feasibility of its syndrome-extraction circuit not analysed | d-fine, Complutense Madrid, Aalto, DLR | [P][1106] |
| 2026-12 | Bring's [[30,8,3]] hyperbolic code, a constant-rate qLDPC family outside the BB codes, on Helios: universal gate set with decoding during the run; block error per layer of Clifford gates 0.719(45)% against 10.79(48)% undecoded; post-selected, no break-even claimed | Quantinuum, NVIDIA | [P][1077] |
| 2026-12 | First logical gates reported inside a BB block: [[18,4,4]] on an unnamed 36-transmon processor from the groups that built Kunlun; memory 5.83 ± 0.09% per logical qubit per cycle; transversal Clifford gates add 1.17% per logical qubit per gate, shift automorphisms and a fold-Hadamard 6.69% on average; logical Bell-state fidelity between 68.6% and 77.0%; leakage post-selected; decoded offline, by Relay-BP with an exact minimum-weight fallback (memory and transversal gates) and by an exact maximum-likelihood decoder (single-cycle experiments) | Zhejiang University, Tsinghua University | [P][1079] |

Dominant error term: on the ion run, post-selected leakage and loss; on the transmon run, two-qubit error over a depth-7 round on couplers up to 6.5 mm [D][74], [109].

## Manufacturing, materials & supply chain

The code has no fab of its own, which is why it is a supply-chain question. On superconducting hardware it is unbuildable without multi-layer routing and long on-chip couplers: IBM's Loon, announced 2025-11-12 with six-way connections, longer c-couplers and low-loss routing layers, is the process vehicle, on 300 mm at Albany — no qubit count, coupler length or coupler fidelity published as of 3 Sep 2026 [C][49]. Zhejiang's Kunlun processor shows the alternative: 84 air-bridged overlapping couplers, links to 6.5 mm, on a conventional process — good enough at 32 qubits, not at break-even [D][74]. The single point of failure is a packaging and lithography capability held by two or three organisations: IBM/Albany, IQM's resonator hubs [C][487], the Chinese academic fabs. The ion route has no fab constraint — connectivity comes from the motional bus, which is why IonQ got there first [D][109]. Export-control exposure is indirect: the exposure sits in the hardware (US Export Administration Regulations ECCN 3A901; 3B904/3D901 for equipment and software), not the published mathematics.

## Control, readout & I/O burden

Each round needs one mid-circuit measurement with reset per check qubit — 144 for the gross code — giving 144 syndrome bits per cycle per module, ~144 Mbit/s at a 1 µs cycle, an order of magnitude above a distance-7 surface patch for twelve times the logical qubits. The binding constraint is decode latency, not bandwidth: the decoder must return inside the cycle or the backlog grows without bound, and BP+OSD (belief propagation plus ordered-statistics decoding) cannot. IBM's FPGA Relay-BP shows it can be met in principle — 24 ns per iteration, under 1 µs mean per cycle — but it is a simulation-driven study, not a decode of live syndromes [S][48]. A second FPGA decoder, for a [[512,174,8]] product code, was timed on the chip and is slower: 5.1 µs on average and 97.9 µs at its cap of 30 iterations for one syndrome round, measured against no platform's cycle [P][1106]. At 10³ qubits the burden is unremarkable; at 10⁴ (≈35 modules, ~500 logical) the aggregate rate is ~5 Gbit/s and the decoder must be co-located, making NVQLink-class fabric (3.84 µs round trip) or a cold-stage ASIC a prerequisite [P][324]. At 10⁶ nothing has been designed. On neutral atoms the binding term is transport, not decoding: a hardware-aware schedule for a [[510,16,24]] generalized-bicycle architecture computes a mean syndrome-extraction round of 11.7 ms, about 82% of it atom movement, where earlier estimates assumed 1 ms; breaking ECC-256 then takes 51.84 years on about 63,300 physical qubits, and the paper's headline of 180 days on about 101,900 qubits rests on five further improvements it assumes rather than computes [S][1048].

## Role in the stack

Architectures: primary code on three — trapped ions in a linear Paul trap with individual laser addressing (IonQ), trapped ions with electronic (laser-free, microwave-driven) gates and chip control (IonQ/Oxford Ionics) and colour-centre spin network nodes (Photonic Inc.); alternate on three — the transmon lattice with tunable couplers (IBM, IQM, Zhejiang), continuous-variable photonic GKP and silicon/germanium quantum-dot spins (Diraq). It requires millimetre-scale long-range on-chip couplers, ion shuttling, the ion-chain motional bus, or tweezer transport of atoms; it provides the syndrome stream Relay-BP-class decoders consume; it replaces the surface code; it conflicts with nearest-neighbour-only connectivity — heavy-hex is insufficient without c-couplers. Price of switching: ≈10× in qubits gained; planarity, matching decoders and the body of lattice-surgery technique lost, the BB replacement (adapters, logical processing units) existing only on paper [S][496]. It is one of the few code-layer nodes reaching superconducting, ion and photonic carriers at once, its value set by whichever delivers degree-6 connectivity first. Derived clock: it sets d₂ — seven gate layers — so the round on trapped ions with electronic gates is 1.52 ms, gate-set, against a measured ≈1–5 ms; the transmon lattice's round is 0.65 µs derived against the 1.1 µs QEC cycle [D][1]. Neighbouring empty slot: a hardware logical CNOT between two BB blocks.

## Evidence — how the numbers were measured

Break-even here is a memory comparison: logical lifetime against the best physical qubit on the same device, over repeated syndrome rounds and a destructive final readout. IonQ's 3.95 ± 0.68 s versus 3.84 ± 0.48 s (the physical baseline, 3·T2*: 3.3 ± 0.9 s in the June version, revised in the arXiv version of 14 Sep 2026) overlaps within one standard deviation, and is stated with leakage post-selection [D][109] — defensible for a memory claim, but it removes exactly the error class a sparse code handles worst, and the acceptance rate is not in the abstract. The protocol also misses what a code is for: until December 2026 no BB demonstration reported a logical gate, and the first one covers Clifford gates that act on a whole block: six transversal operations, two shift automorphisms and a fold-Hadamard on Zhejiang's 36-transmon processor. They can entangle logical qubits inside the block, do not generate the full Clifford group, cost 1.17% per logical qubit per transversal gate, and are leakage-post-selected and decoded after the run [P][1079]; so the overhead advantage is verified for storage and for a subset of in-block Clifford gates, not for universal computation. Logic inside a qLDPC block has also been run on a code outside the BB family: Bring's [[30,8,3]] hyperbolic code on Helios, with fold-transversal and teleported gates decoded during the run, at distance 3 and post-selected [P][1077]. Value conflict: the main report lists a Harvard/QuEra [[16,6,4]] run beside IonQ's; that is a high-rate block code, not a bivariate bicycle code, and no primary source was found — treat IonQ and the two Zhejiang processors as the only BB hardware results. IBM's July-2026 "70 logical qubits, 468 T gates" is an error-*detecting* spacetime code and does not belong here [D][46].

IonQ's 3.95 ± 0.68 s break-even lifetime follows the introduction of its arXiv version of 14 Sep 2026; that version's Table II lists no code at 3.95 s, and its best lifetime there is BB[[24,4,4]] at 3.39 ± 0.47 s. Not published: the code, round count and per-round logical error behind the 3.95 s figure, and a dated qLDPC patent-family count. Photonic Inc.'s "up to 20× fewer physical qubits" is a company claim with no stated logical error rate. IBM's blog "10× fewer qubits" rounds the Nature comparison of 288 against ≈3,000 physical qubits, a ratio that depends on the assumed physical error rate.

## Actors & economics

**Who.**

| Organisation | Role | Country | What they do with it | Evidence |
|---|---|---|---|---|
| IBM | developer | US | Invented the gross code; Loon connectivity chip, Kookaburra module, Relay-BP decoder | [D][248][S][48], [496] |
| IonQ | developer | US | Only qLDPC break-even claim on hardware — within error bars, in one code the paper does not identify; its [[18,4,3]] (4 logical in 18 ions) stays below the physical lifetime | [D][109] |
| Zhejiang University | research | CN | First BB code on hardware (32-qubit Kunlun) and first logical gates reported inside a BB block (36-qubit processor, Dec 2026) | [D][74][P][1079] |
| Photonic Inc. | developer | CA | SHYPS qLDPC family, "up to 20x fewer physical qubits" | [C][670][P][671] |
| IQM | developer | FI | Resonator hubs; qLDPC demonstrators promised 2027-28 | [C][487] |
| DARPA | funder | US | QBI Stage B funds IBM, IonQ, Photonic Inc. and eight others | [G][65][G:QBI-STAGEB-2025-11] |

**Money.**
- 2025-11-06 · DARPA · QBI Stage B, eleven teams · up to $15 M each (USD) · announced [G][65][G:QBI-STAGEB-2025-11]
- 2026-05-12 · Photonic Inc. · final close · $200 M at $2 B (USD) · Microsoft among returning investors · $350 M total · closed [P][186][G:PHOTONIC-200M-2026-05]
- 2026-05-21 · IBM/Anderon · CHIPS letter of intent · $1 B + $1 B IBM cash (USD) · Dept of Commerce · LOI [G][300][G:CHIPS-LOI-2026-05]
- 2026-06-02 · IBM · five-year quantum commitment · >$10 B (USD) · announced [C][57][G:IBM-10B-2026-06]
- 2026-07-31 · IonQ · SkyWater, captive ion-trap fab · ~$1.8 B (USD) · closed [C][19][G:IONQ-SKYWATER-2026]

**Market & supply chain.** Nobody sells qLDPC. What sells is the connectivity that makes it usable — multi-layer superconducting interconnect (IBM at Albany, IQM's resonator hubs), ion-trap chips (IonQ owns SkyWater [C][19]) — and the decoding that makes it affordable (IBM in-house, NVIDIA's fabric [P][324]). Concentration risk is extreme: one organisation holds both the code and the only connectivity vehicle built for it. Unit economics are the case, ~24 physical per logical against ~1,000 for a distance-25 surface patch [D][1], [248]. Only G3 and G4 pay for it.

**IP & standards.** No bivariate bicycle patent family appears in the Justia index under that phrase as of 2026-09-03 — IBM published rather than fenced [P][672]. Enforceable IP sits one layer down: IBM US 12,517,856 (granted 2026-01-06) and US 12,587,192 on resonator chains with tunable inductive couplers (granted 2026-03-24) [G][498][G:LRCOUPLER-PATENTS]. Decoder IP is filed by others: KAIST US 12,346,774 (2025-07-01), Princeton US 11,941,489 (2024-03-26), US 2026/0172053 on qLDPC decoders (2026-06-18) [G][672]. Stim, PyMatching and BP+OSD carry the field; no standard exists.

**Roadmaps & track record.** IBM: Kookaburra, qLDPC memory plus logical processing unit (promised 2025-06-10 · for 2026 · not delivered as of 2026-09-03); Cockatoo modules (2025-06-10 · 2027 · pending); Starling, 200 logical and 10^8 gates (2025-06-10 · 2029 · pending) [R][72], [481]. The 2022-05-10 roadmap had promised Kookaburra as a 1,386-qubit processor for 2025 [C][313][G:IBM-ROADMAP-2022]; IBM has shipped every published component of the stack except the code itself, so 2026 is optimistic and 2027 plausible. IQM: qLDPC demonstrators (2026-01-05 · 2027-28 · pending) [C][487]. Photonic Inc.: SHYPS announced 2025-02-11, peer-reviewed 2026-08, still no hardware [C][670][P][671].

**Strategic reading.** If BB codes work at scale, IBM wins the architecture argument it has made since 2024 and every surface-code roadmap absorbs a 10× overhead disadvantage or switches. Ions and photonic-linked platforms win incidentally; the loser is any platform whose only lever is planar lithography. Bargaining power sits with whoever controls high-degree interconnect, not the code's authors.

## Outlook & open questions

Confirm within 12–24 months if IBM demonstrates a gross-code memory below break-even with real-time decoding (Kookaburra, promised 2026), if any group performs a logical two-qubit gate between BB blocks, or if a BB result appears without leakage post-selection. Demote if Kookaburra slips past end-2027, or if Loon's c-coupler fidelity when published is poor enough to eat the 10× rate advantage. Best case by 2029: Starling-class machines, 200 logical qubits at ≈24–40 physical each, factoring estimates falling to the 10⁵-qubit range [S][7], [29]. Worst case: a 20-qubit laboratory curiosity, connectivity costing more fidelity than the rate saves.

Open questions: (1) what two-qubit fidelity does a millimetre-scale coupler cost, and does it exceed the rate advantage? (2) can Relay-BP hold its latency on live syndromes? (3) do BB logical gates via adapters beat lattice surgery once the logical processing unit is counted? (4) how does the threshold move under leakage and loss rather than depolarising noise? (5) does anyone outside IBM adopt this family? Watch the Loon fidelity disclosure and IQM's 2027 demonstrator.

## References
[1] Google Quantum AI and Collaborators, “Quantum error correction below the surface code threshold,” *Nature*, vol. 638, no. 8052, pp. 920–926, Dec. 2024, doi: [10.1038/s41586-024-08449-y](https://doi.org/10.1038/s41586-024-08449-y). [D]
[7] C. Gidney, “How to factor 2048 bit RSA integers with less than a million noisy qubits,” [arXiv:2505.15917](https://arxiv.org/abs/2505.15917), May 2025. [S]
[19] IonQ, “IonQ Completes Acquisition of SkyWater Technology,” Jul. 31, 2026. [Online]. Available: https://www.ionq.com/news/ionq-completes-acquisition-of-skywater-technology [C]
[29] P. Webster *et al.*, “The Pinnacle Architecture: Reducing the cost of breaking RSA-2048 to 100 000 physical qubits using quantum LDPC codes,” [arXiv:2602.11457](https://arxiv.org/abs/2602.11457), Feb. 2026. [S]
[46] S. Martiel *et al.*, “Sampling hard circuits with verifiably high fidelity,” [arXiv:2607.25941](https://arxiv.org/abs/2607.25941), Jul. 2026. [D]
[48] T. Maurer *et al.*, “Real-time decoding of the gross code memory with FPGAs,” [arXiv:2510.21600](https://arxiv.org/abs/2510.21600), Oct. 2025. [S]
[49] IBM, “IBM Delivers New Quantum Processors, Software, and Algorithm Breakthroughs on Path to Advantage and Fault Tolerance,” Nov. 12, 2025. [Online]. Available: https://newsroom.ibm.com/2025-11-12-ibm-delivers-new-quantum-processors,-software,-and-algorithm-breakthroughs-on-path-to-advantage-and-fault-tolerance [C]
[57] IBM Quantum, “Why IBM is investing $10 billion into quantum computing,” Jun. 2, 2026. [Online]. Available: https://www.ibm.com/quantum/blog/10-billion-investment-faq [C]
[65] DARPA, “Stage B selection,” Nov. 6, 2025. [Online]. Available: https://www.darpa.mil/research/programs/quantum-benchmarking-initiative/stage-b-selection [G]
[72] IBM, “Quantum Roadmap.” [Online]. Available: https://www.ibm.com/roadmaps/quantum/ [R]
[74] K. Wang *et al.*, “Demonstration of low-overhead quantum error correction codes,” *Nat. Phys.*, 2026, doi: [10.1038/s41567-025-03157-4](https://doi.org/10.1038/s41567-025-03157-4). [arXiv:2505.09684](https://arxiv.org/abs/2505.09684). [D]
[109] E. Tham *et al.*, “Breakeven demonstration of quantum low-density parity-check codes,” [arXiv:2606.06455](https://arxiv.org/abs/2606.06455), Jun. 2026. [D]
[186] M. Abdel-Kareem, “Photonic Inc. Reaches $2B Valuation with $200M Final Close,” Quantum Computing Report, May 12, 2026. [Online]. Available: https://quantumcomputingreport.com/photonic-inc-reaches-2b-valuation-with-200m-final-close/ [P]
[248] S. Bravyi *et al.*, “High-threshold and low-overhead fault-tolerant quantum memory,” *Nature*, vol. 627, no. 8005, pp. 778–782, Mar. 2024, doi: [10.1038/s41586-024-07107-7](https://doi.org/10.1038/s41586-024-07107-7). [arXiv:2308.07915](https://arxiv.org/abs/2308.07915). [D]
[300] National Institute of Standards and Technology, “Department of Commerce Announces Letters of Intent With 9 Companies for $2 Billion to Accelerate U.S. Leadership in Quantum Computing,” NIST News, May 21, 2026. [Online]. Available: https://www.nist.gov/news-events/news/2026/05/department-commerce-announces-letters-intent-9-companies-2-billion [G]
[313] J. Gambetta, “Expanding the IBM Quantum roadmap to anticipate the future of quantum-centric supercomputing,” IBM Quantum Blog, May 10, 2022. [Online]. Available: https://www.ibm.com/quantum/blog/ibm-quantum-roadmap-2025 [C]
[324] S. Caldwell *et al.*, “NVIDIA NVQLink Architecture Integrates Accelerated Computing with Quantum Processors,” NVIDIA Technical Blog, Nov. 17, 2025. [Online]. Available: https://developer.nvidia.com/blog/nvidia-nvqlink-architecture-integrates-accelerated-computing-with-quantum-processors/ [P]
[481] R. Mandelbaum *et al.*, “How IBM will build the world's first large-scale, fault-tolerant quantum computer,” IBM Quantum Computing Blog, Jun. 10, 2025. [Online]. Available: https://www.ibm.com/quantum/blog/large-scale-ftqc [R]
[487] F. Vigneau, “IQM Constellation: A New Quantum Processor Architecture for Scalable Error Correction,” IQM Quantum Computers, Sep. 30, 2025. [Online]. Available: https://iqm.tech/blog/iqm-constellation-a-new-quantum-processor-architecture-for-scalable-error-correction/ [C]
[496] T. J. Yoder *et al.*, “Tour de gross: A modular quantum computer based on bivariate bicycle codes,” [arXiv:2506.03094](https://arxiv.org/abs/2506.03094), Jun. 2025. [S]
[498] Justia Patents, “Patent search: ‘long-range coupler’ qubit (results as of Sep. 3, 2026).” [Online]. Available: https://patents.justia.com/search?q=%22long-range+coupler%22+qubit Also https://patents.google.com/patent/US12517856B2/en. Also https://patents.google.com/patent/US12587192B2/en. [G]
[670] Photonic Inc., “Photonic accelerates the timeline to useful quantum computing with breakthrough results in error correction,” Feb. 11, 2025. [Online]. Available: https://photonic.com/news/shyps-codes-announcement/ [C]
[671] M. U. Rehman, “Photonic Publishes SHYPS QLDPC Code Results in Nature Communications,” The Quantum Insider, Aug. 26, 2026. [Online]. Available: https://thequantuminsider.com/2026/08/26/photonic-shyps-quantum-error-correction-nature-communications/ [P]
[672] Justia Patents, “Patent search: ‘parity check’ quantum error correction code (results as of Sep. 3, 2026).” [Online]. Available: https://patents.justia.com/search?q=%22parity+check%22+quantum+error+correction+code Also https://patents.google.com/patent/US12346774B2/en. [P]
[1048] D. Zink and L. Vignoli, “Hardware-Aware Scheduling and Resource Estimates with qLDPC Codes on Neutral-Atom Arrays,” [arXiv:2612.07454](https://arxiv.org/abs/2612.07454), Dec. 2026. [S]
[1077] N. C. Brown *et al.*, “Real-time decoding of quantum kirigami for fast computation with a high-rate code,” [arXiv:2612.02257](https://arxiv.org/abs/2612.02257), Dec. 2026. [P]
[1079] G. Liu *et al.*, “Demonstration of low-overhead logical operations on a bivariate bicycle code,” [arXiv:2612.22522](https://arxiv.org/abs/2612.22522), Dec. 2026. [P]
[1106] A. Kell *et al.*, “Real-time BP decoding of a high-rate QEC code,” [arXiv:2610.41413](https://arxiv.org/abs/2610.41413), Oct. 2026. [P]
