# results_20261229-6 — the single suite on the build that enters the five machines proposed by review R4 (cloud thread, 29 Dec 2026)

`VV_PAGE=<abs path>/dist/Quantum-Technology-Atlas-2026.09.html python runner.py single --out results_20261229-6/`, run from `build/audit/vv/` on the dist of the commit that carries this folder (English page, sha256 4b1e429e99d8f45e…), with a Playwright 1.63 venv (Chromium of `/opt/pw-browsers`) in the cloud (`PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`).

A fresh folder, because the runner resumes from the `single.jsonl` it finds; `results_20261229-5/` holds the three suites on the build that closed the third pass of the review.

| suite | states | disagreements | seconds | note |
|---|---|---|---|---|
| single | 414 | 0 | ≈ 361 | all 414 run anew on this build (`new=414`); five states more than results_20261229-5, one for each new machine |

The random and static suites were not run: no code of the page, no generator, no graph node and no edge changed.

**What changed since `results_20261229-5/`.** Register rows and hand-written text.

- Five machines enter the register on the editor's word of 29 Dec 2026 (206 machines, 152 devices): `arque-juniq-5q`, `qutech-shuttle-5q`, `sjtu-zhiyuan3`, `sapienza-qolossus3d`, `nec-aist-parametron-8q`, with their 50 cells, the evidence rows, 8 verified references and one row of the class table.
- The gaps register gains `G-parametron` and `G-molecule`; `G-thermo` and `G-twofab` name Qolossus 3D. No technology enters the map.
- Four organisation entries are spliced into the snapshot and QuTech's is replaced.
- The descriptions of three architectures (`spin_qd`, `anneal`, `ph_sampler`) and the briefs `g_anneal` and `g_lointer`, in three languages; five report sources and works 1113 and 1114.
- The ledgers: `data/changes/2026-12-29.json` (19 items and a paragraph of the changelog), one errata entry, `data/reviews/R4-2026-12-18.json`.

`single.media-absent.txt` lists the pictures the cards ask for and this copy of `dist/` does not hold (`dist/media/` is filled at deploy, `build/DEPLOY.md`).

**The other checks of this commit**, all on the same tree.

- Two builds byte for byte equal: the 1,360 files of `dist/`.
- The conclusions guard: `data/forecast-ledger.json` and `data/hypotheses-history.json` byte for byte as at `f870d88`; the six verdicts as they were, four supported and two partly; the section of the forecasts unchanged in the report. The counts of chapter 8 move with the five rows: 116 gate-capable devices of 152 (115 of 147), 52 devices with a published gate figure (51), the median width of the spin devices 8 over nine devices (11 over seven), 41 machines with no verified cell (40).
- The CI list: `edges_check` 0 errors, `links_check` and `links_check --records` PASS, `briefs_meta_check` 0 differences, `records_check` 0 denials, `text_lint` 0 findings, `propagate --check` OK, `brief_refs --check` OK, `media --check` 0 problems, `manifest --check` up to date; also `machines_json_check` PASS, `zenodo_meta --check` up to date, `refs_check` no problems.
- The record pages of the five machines and of the four new organisations exist in the three languages.
- The Russian main page is 9,971,329 bytes, under the 10,000,000 that the site's compression allows, with 28.7 KB to spare: the next rows need the next size lever first (the other languages' graph strings into `dist/lang/<L>.js`).
