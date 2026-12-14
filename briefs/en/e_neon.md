---
id: e_neon
name: Electron on solid neon (charge qubit)
layer: "1 Carrier"
status: emerging
since: 2022
one_line: "A single electron held 1–2 nm above a solid-neon film inside a superconducting circuit at about 10 mK, its motional state used as a charge qubit and read through a microwave resonator — 0.1 ms coherence, 99.97% single-qubit gates and 98.1% single-shot readout in 2023, directly coupled pairs and triples in 2026."
verdict: "One lineage of groups has taken it from a first qubit (2022) to 0.1 ms coherence with 99.97% single-qubit gates (2023) and to directly coupled electrons with cross-resonance and bSWAP operations (2026) — but no two-qubit fidelity is published, the trapping sites are set by the roughness of the neon surface, and no company builds it. Confirmed if a two-qubit gate fidelity is measured and electrons are trapped at designed positions; demoted if neither happens by end-2028."
updated: 2026-12-14
---

eNe = electron on solid neon; eHe = electron on liquid helium; cQED = circuit quantum electrodynamics; T₁, T₂*, T₂ = relaxation, Ramsey and echo coherence times; RB = randomised benchmarking; CR = cross-resonance; bSWAP = a two-qubit operation that drives |00⟩ ↔ |11⟩; g, J = qubit–resonator and qubit–qubit coupling strengths; TiN, NbTiN = titanium nitride, niobium titanium nitride.

## Identity & lineage

Neon freezes into a face-centred cubic crystal at its triple point, 24.556 K and 0.43 bar, while helium stays liquid down to zero temperature unless a pressure of at least 25 bar is applied [D][1069]. An electron on the neon surface floats about 1 nm above it, and at 10 mK it is "frozen within the ground-state subband of z-motion" [D][1069]; its motional states in the trap, coupled to the electric field of a superconducting resonator, form a charge qubit. The platform is a circuit-QED charge qubit whose carrier is one free electron rather than a Josephson circuit or a semiconductor dot.

The lineage is short and mostly one group's. Argonne and the University of Chicago reported the first qubit in 2022, with T₁ 15 µs and an echo T₂ of 220 ns [D][1069]; the same groups reached coherence of about 0.1 ms, 98.1% single-shot readout and 99.97% single-qubit gates in 2023 [D][1070]; in 2026 a Harvard-led team with Argonne, Chicago, Florida State and Notre Dame reported "the first experimental demonstration of coherent manipulation of multiple interacting electron-on-solid-neon (eNe) charge qubits" [D][1071]. Washington University in St. Louis studies how the electrons are trapped, and RIKEN builds resonators that tolerate a magnetic field, toward a spin qubit [P][1072][P][1073].

What it is not. It is not the electron on liquid helium, the older sister platform: on neon the electron "experiences a 30 % lower repulsive barrier but 4 times stronger attractive potential, and is much more tightly bound to the surface at only 1–2 nm mean distance" [D][1069], and RIKEN's authors write that on helium "an operational qubit has not yet been realized" [P][1073]. It is not a semiconductor quantum dot (`qd_spin`): the confining surface is a frozen noble gas condensed onto a superconducting chip, not a heterostructure. And it is not yet a spin qubit: the spin route is projected, not measured.

Attributes (technology graph): carrier affinity 0.75 — hybrid (a natural particle on a fabricated host). Characteristic time ~40 ns (single-qubit Gaussian pulses), deterministic. Readout: dispersive, through the resonator, with 5 µs pulses for single shot. Mobility: static — electrons sit at fixed trapping sites. Control: microwave, from room-temperature electronics. Error structure: stochastic Pauli and coherent (charge noise, frequency jumps). Manufacturing: superconducting lithography.

## Physics & limits

A charge qubit couples strongly to electric fields, which gives fast gates and strong coupling to the resonator — g/2π of 1.8–3.8 MHz [D][1070][D][1071] — and also exposes it to charge noise. Two things make it work on neon. At its charge sweet spot the qubit is "first-order insensitive to the low-frequency charge noise"; off it, T₂* falls from 42.8 µs to 0.32 µs in the same device [D][1070]. And the host is quiet: the measured high-frequency charge noise, "between 10⁻⁴ and 10⁻⁶ μV²/Hz at 0.01 to 1 MHz", is "comparable with common semiconductor hosts", and echo coherence stays above 1 µs up to 400 mK [P][1074]. A theory of the ideal surface puts the phonon-limited coherence at about 2.2 ms at 6.4 GHz, "at least one order longer than the observed ones"; the present limit is the real surface, which its authors suspect is imperfect, with "redundant electrons trapped on it" [S][1075].

The anharmonicity is small — about 40 MHz in the first device, which "limits single qubit gate durations to tπ ≳ π/α ≈ 12 ns" [D][1069]. The structural limit is the trap: electrons are caught by the roughness of the surface, not placed. Devices with a rough etched-silicon surface (9.5 nm rms) trap strongly coupled electrons readily; a smooth sapphire one (0.4 nm rms) does not [P][1072]. The trapping potential differs from site to site, and a qubit's frequency can jump by 10–100 MHz, "less than 0.5 times per hour", which the authors attribute to "charge rearrangements of nearby weakly trapped electrons on neon" [P][1074].

## Engineering state of the art

Best demonstrated as of 14 Dec 2026: for one qubit, T₁ 48.2 µs, T₂* 42.8 µs and echo T₂ 92.9 µs at the sweet spot, 99.97% single-qubit Clifford fidelity by RB and 98.1% single-shot readout without a quantum-limited amplifier (2023) [D][1070]; for coupled qubits, a direct coupling of up to J/2π = 62.5 MHz, with cross-resonance and bSWAP operations driven by global microwaves and no two-qubit fidelity (2026) [D][1071]. Typical at scale: none — up to three electrons in one device.

**Records timeline**

| Year | Figure | Who | Tag+key |
|---|---|---|---|
| 2022 | First eNe qubit: T₁ 15 µs, echo T₂ 220 ns, strong coupling g/2π = 3.5 MHz | Argonne / University of Chicago | [D][1069] |
| 2023 | Echo T₂ 92.9 µs at the sweet spot; 99.97% single-qubit RB; 98.1% single-shot readout; two qubits on one resonator | Argonne / University of Chicago | [D][1070] |
| 2025 | Charge noise 10⁻⁴–10⁻⁶ µV²/Hz at 0.01–1 MHz; echo T₂ above 1 µs up to 400 mK | Argonne / Harvard / Notre Dame | [P][1074] |
| 2025 | Rough surfaces (9.5 nm rms) trap strongly coupled electrons, a smooth one (0.4 nm) does not | Washington University in St. Louis | [P][1072] |
| 2026 | Rabi frequencies up to 76 MHz on a NbTiN resonator that tolerates a magnetic field, toward spin qubits; echo T₂ 202 ns | RIKEN | [P][1073] |
| 2026 | Directly coupled eNe qubits: J/2π up to 62.5 MHz; cross-resonance (~0.8 µs) and bSWAP (π in ~2 µs) operations; no fidelity | Harvard / Argonne / University of Chicago / Florida State / Notre Dame | [D][1071] |

Years are of publication, or of the first version for a preprint; the 2023 work appeared online in October 2023 in a 2024 volume [D][1070].

Dominant error term: not established. The 2026 authors call "further optimization of the two-qubit gates and readout" crucial [D][1071]; the variation of the trapping sites is the platform's structural term [P][1074].

## Manufacturing, materials & supply chain

The chip is a superconducting circuit — a high-impedance titanium-nitride or niobium resonator with trap electrodes [D][1071] — made by the lithography of superconducting qubits (`fab_sc`). The new step is the neon. It is condensed onto the chip inside the refrigerator, held "at 10 K for 1 – 2 hours to anneal the solid and smooth out the surface", then cooled to about 10 mK; the film over the trapping region is "tens of nanometers" thick [D][1070]. Electrons are fired onto the chip at base temperature, and the mixing chamber warms to as much as 100 mK while they land [D][1071]. Neon is an industrial gas; natural neon carries 0.27% of ²¹Ne, which has a nuclear spin and "can be easily purified away" for a spin qubit [D][1069].

## Control, readout & I/O burden

Control is that of a superconducting qubit: microwave pulses from room-temperature electronics through the resonator, and DC voltages on the trap electrodes that set the sweet spot. Readout is dispersive — 5 µs pulses gave 98.1% single-shot fidelity without a quantum-limited amplifier [D][1070]. In the coupled devices only one electron is strongly coupled to the resonator; the other, "dark" one is read by a 0.7 µs pulse that makes the two qubits' frequencies cross and swaps their populations [D][1071]. The two-qubit operations use global microwave drives, not a line per qubit.

## Role in the stack

Layer 1: the electron is the qubit carrier. Architectures: an alternate carrier on the superconducting architecture (`sc`), beside the transmon and the fluxonium, because every other layer it uses is that architecture's — microwave control from room-temperature electronics, dispersive readout through a superconducting resonator (`ro_disp`), cross-resonance gates (`g_cr`) and superconducting lithography (`fab_sc`). It **requires** the resonator chip (`fab_sc`) and dispersive readout (`ro_disp`). No machine of the register uses it, and no code or decoder has run on it: those layers of the architecture are the transmon's until an eNe device runs a code.

Boundaries. A spin qubit on neon, if one is measured, stays with this record until it needs a technology of its own. The electron on helium is not recorded: it has no operating qubit [P][1073].

## Evidence — how the numbers were measured

The 2023 figures come from more than one qubit: the qubit with T₁ = 82.8 µs was used for the single-shot readout and the RB, while the sweet-spot T₁, T₂* and echo T₂ belong to another [D][1070]. The 2026 couplings are spectroscopic — J is read from an avoided crossing that exceeds "the linewidth of the hybrid states" — and the two-qubit operations are population oscillations, not benchmarked gates [D][1071]. The 2026 devices are less coherent than the 2023 one: T₁ 1.8 µs for the bright qubit and 30.3 µs for the dark one [D][1071]. RIKEN's spin-qubit fidelities of up to 99.995% are a projection — "a conservative fidelity estimate" of 99.52% and a maximum beyond it — not a measurement [P][1073]. The theory's millisecond limits assume a perfect surface [S][1075].

## Actors & economics

**Who.**

| Organisation | Role | Country | What they do with it | Evidence |
|---|---|---|---|---|
| Argonne National Laboratory | research | US | First eNe qubit; coherence and charge-noise studies | [D][1069][D][1070] |
| University of Chicago | research | US | Co-developer of the platform | [D][1069][D][1070] |
| Harvard University | research | US | Directly coupled eNe qubits (2026) | [D][1071] |
| University of Notre Dame / Florida State University | research | US | Coupled qubits; theory of coherence on neon | [D][1071][S][1075] |
| Washington University in St. Louis | research | US | Surface morphology and trapping | [P][1072] |
| RIKEN Center for Quantum Computing | research | JP | Resonators that tolerate a magnetic field, toward spin qubits | [P][1073] |

**Money.** No dated money is attached to the platform in this record; the 2026 work names its grants — from AFOSR, DOE and NSF and a private foundation — without amounts [D][1071].

**Market & supply chain.** No product uses it, and no company was found commercialising it (one search, 14 Dec 2026).

**IP & standards.** Patents were not searched for this record. No standard.

**Roadmaps & track record.** No roadmap of record names the platform.

**Strategic reading.** The platform tests whether a qubit's host, rather than its circuit, limits a charge qubit: on neon one free electron reached a coherence that charge qubits rarely have, inside a superconducting stack that every superconducting laboratory already runs. Its way to a processor needs two things it has not shown — a measured two-qubit fidelity and deterministic trapping; until then it is a carrier studied in the superconducting architecture's laboratories, not an alternative to the transmon.

## Outlook & open questions

Confirm within 12–24 months if any of three triggers is met: a two-qubit gate fidelity measured by benchmarking; electrons trapped at designed positions with reproducible frequencies; a spin qubit on neon with measured coherence. Demote if none is met by end-2028. Best case by 2029: a small array of eNe qubits on one superconducting chip with benchmarked two-qubit gates; worst case: a record coherence for a charge qubit and no processor.

Open questions: (1) what holds coherence below the ideal-surface theory — roughness, stray electrons or the resonator? (2) can trapping be made deterministic on a smooth surface? (3) will the spin route, with ²¹Ne removed, deliver the coherence projected for it? (4) what two-qubit fidelity do global drives allow?

## References

[1069] X. Zhou *et al.*, “Single electrons on solid neon as a solid-state qubit platform,” *Nature*, vol. 605, pp. 46–50, 2022, doi: [10.1038/s41586-022-04539-x](https://doi.org/10.1038/s41586-022-04539-x). [arXiv:2106.10326](https://arxiv.org/abs/2106.10326). [D]
[1070] X. Zhou *et al.*, “Electron charge qubit with 0.1 millisecond coherence time,” *Nat. Phys.*, vol. 20, pp. 116–122, Oct. 2023, doi: [10.1038/s41567-023-02247-5](https://doi.org/10.1038/s41567-023-02247-5). [arXiv:2210.12337](https://arxiv.org/abs/2210.12337). [D]
[1071] X. Li, Y. Huang, X. Han, X. Zhou, A. Yacoby, and D. Jin, “Coherent manipulation of interacting electron qubits on solid neon,” *Nat. Phys.*, Nov. 2026, doi: [10.1038/s41567-026-03529-4](https://doi.org/10.1038/s41567-026-03529-4). [arXiv:2503.23738](https://arxiv.org/abs/2503.23738). [D]
[1072] K. Zheng, X. Song, and K. W. Murch, “Surface morphology assisted trapping of strongly coupled electron-on-neon charge states,” [arXiv:2503.01847](https://arxiv.org/abs/2503.01847), Mar. 2025. [P]
[1073] J. Wang *et al.*, “Fast coherent control of a charge qubit on solid neon with a spin-qubit-compatible resonator,” [arXiv:2605.31185](https://arxiv.org/abs/2605.31185), May 2026. [P]
[1074] X. Li *et al.*, “Solid neon as a noise-resilient host for electron qubits above 100 mK,” [arXiv:2502.01005](https://arxiv.org/abs/2502.01005), Feb. 2025. [P]
[1075] X. Li, S. Zou, Q. Chen, and D. Jin, “Electron charge coherence on a solid neon surface,” [arXiv:2507.20476](https://arxiv.org/abs/2507.20476), Jul. 2025. [S]

