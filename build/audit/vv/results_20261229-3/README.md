# results_20261229-3 — the single suite on the build that carries the second group of the third pass of review R4 (cloud thread, 29 Dec 2026)

`VV_PAGE=<abs path>/dist/Quantum-Technology-Atlas-2026.09.html python runner.py single --out results_20261229-3/`, run from `build/audit/vv/` on the dist of the commit that carries this folder (English page, sha256 71c6e94db4c0a5e3…), with a Playwright 1.63 venv (Chromium of `/opt/pw-browsers`) in the cloud (`PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`).

A fresh folder, because the runner resumes from the `single.jsonl` it finds; `results_20261229-2/` holds the run on the first group's build.

| suite | states | disagreements | seconds | note |
|---|---|---|---|---|
| single | 409 | 0 | ≈ 283 | all 409 run anew on this build (`new=409`); the same states as results_20261229-2 |

The random and static suites are run on the last commit of the third pass, not on each of its groups.

**What changed** (second group of the third pass). Data and text; no code of the page, none of the generators and none of the suite (`data/reviews/R4-2026-12-18.json`, `data/changes/2026-12-29.json`).

- The graph: the attributes and the one record of the node `enc_parity` (the cause of the short X-loop time of the tetron as its authors give it; the record's value names its protocol); the suite ran because the lit sets are computed from the graph.
- Eleven briefs in three languages (`donor`, `g_ddhf`, `ro_homodyne`, `enc_cat`, `g_catcnot`, `cx_qccd`, `src_resource`, `majorana`, `g_mbq`, `enc_parity`, `ro_qcap`) and eleven numbered works (1092–1102).

`single.media-absent.txt` lists the pictures the cards ask for and this copy of `dist/` does not hold (`dist/media/` is filled at deploy, `build/DEPLOY.md`).

**The other checks of this change**, all on the same tree.

- The conclusions guard: `data/forecast-ledger.json` and `data/hypotheses-history.json` byte for byte as on main; the three reports compared with the previous commit's, one line differs in each, the row of the records table for `enc_parity`.
- The CI list: `edges_check` 0 errors, `links_check` and `links_check --records` PASS, `briefs_meta_check` 0 differences, `records_check` 0 denials, `text_lint` 0 findings, `propagate --check` OK, `brief_refs --check` OK, `media --check` 0 problems, `manifest --check` up to date; also `machines_json_check` PASS and `zenodo_meta --check` up to date. `propagate --check` first refused a row of the brief `enc_cat` that named a company whose machine left the register in October; the row is attributed to the laboratory that built the device, and the check passes.
- The Russian main page is 9,993,098 bytes, under the 10,000,000 that the site's compression allows, with under 7 KB to spare: the next commit moves the other languages' hints out of each main page before any further text is added.
