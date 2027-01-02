# results_20270102 — the single suite on the build that enters review R5, the package on QuantWare's VIO-40K (cloud thread, 2 Jan 2027)

`VV_PAGE=<abs path>/dist/Quantum-Technology-Atlas-2026.09.html python runner.py single --out results_20270102/`, run from `build/audit/vv/` on the dist of the commit that carries this folder (English page, sha256 6db91570ae4b8c4b…), with a Playwright 1.63 venv (Chromium of `/opt/pw-browsers`) in the cloud (`PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`).

A fresh folder, because the runner resumes from the `single.jsonl` it finds; `results_20261229-6/` holds the suite on the build that entered the five machines of review R4.

| suite | states | disagreements | seconds | note |
|---|---|---|---|---|
| single | 415 | 0 | ≈ 425 | all run anew on this build (`new=415`); one state more than results_20261229-6, for the new machine |

The random and static suites were not run: no code of the page and no generator changed, and no node or edge of the graph was added, removed or moved.

**What changed since `results_20261229-6/`.** Register rows and hand-written text.

- One machine enters the register on the editor's word of 2 Jan 2027: `quantware-bass-d18k`, with its cells, evidence rows and references. The cells of `quantware-vio-40k`, `quantware-tenor-d64`, `quantware-contralto-d21`, `quantware-soprano-d5` and `quantware-contralto-a17` are corrected at their sources; the first three D-line processors become DEPLOYED.
- The class table gains two rows and the records table the line counts per qubit.
- The narrative of the architecture `sc` and the briefs `ct_vio`, `ic_mcm` and `cx_lr`, in three languages; one sentence on the graph node `ct_vio`; one dated fact; works 1115 to 1119.
- The ledgers: `data/changes/2027-01-02.json`, one errata entry, `data/reviews/R5-2027-01-01.json`, and the record of the second party's look in `data/reviews/R4-2026-12-18.json`.

`single.media-absent.txt` lists the pictures the cards ask for and this copy of `dist/` does not hold (`dist/media/` is filled at deploy, `build/DEPLOY.md`).

**The other checks of this commit**, all on the same tree.

- Two builds byte for byte equal: the 1,363 files of `dist/`.
- The conclusions guard: `data/hypotheses-history.json` byte for byte as at `99574b0`; in `data/forecast-ledger.json` two texts now name Bass-D18K (the basis of the width forecast and the list of candidates for control inside the cryostat), and no range moved; the six verdicts as they were, four supported and two partly.
- The CI list: `edges_check` 0 errors, `links_check` and `links_check --records` PASS, `briefs_meta_check` 0 differences, `records_check` 0 denials, `text_lint` 0 findings, `propagate --check` OK, `brief_refs --check` OK, `media --check` 0 problems, `manifest --check` up to date; also `machines_json_check` PASS, `zenodo_meta --check` up to date, `refs_check` no problems, `table_check` 0 problems.
- The record page of the new machine exists in the three languages.
- The Russian main page is 9,994,547 bytes, under the 10,000,000 that the site's compression allows, with 5.4 KB to spare: the next rows need the next size lever first (the other languages' graph strings into `dist/lang/<L>.js`).
