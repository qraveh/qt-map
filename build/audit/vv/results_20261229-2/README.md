# results_20261229-2 — the single suite on the builds that carry the third pass of review R4 (cloud thread, 29 Dec 2026)

`VV_PAGE=<abs path>/dist/Quantum-Technology-Atlas-2026.09.html python runner.py single --out results_20261229-2/`, run from `build/audit/vv/` on the dist of the commit that carries this folder (English page, sha256 4c570e1171fa0243…), with a Playwright 1.63 venv (Chromium of `/opt/pw-browsers`) in the cloud (`PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`).

A fresh folder, because the runner resumes from the `single.jsonl` it finds: pointed at `results_20261229/` it answered «new=0» in three seconds and verified nothing of this build.

| suite | states | disagreements | seconds | note |
|---|---|---|---|---|
| single | 409 | 0 | ≈ 305 | all 409 run anew on this build (`new=409`); the same states as results_20261229 |

The random and static suites are run on the last commit of the third pass, not on each of its groups.

**What changed** (first group of the third pass). Data and text; no code of the page, none of the generators and none of the suite (`data/reviews/R4-2026-12-18.json`, `data/changes/2026-12-29.json`).

- The graph: the description and the records of the shuttling path (`cx_shuttle`): the one record that gave a round trip's survival as the result of the parity checks is now two, the parity-check accuracy and the shuttling fidelity; the suite ran because the lit sets are computed from the graph.
- Three briefs in three languages (`cx_shuttle`, `g_exch`, `g_anneal`), four numbered works (1088–1091) and one dated fact.
- §4 of the report: goals G2, G6 and G7 gain their evidence.

`single.media-absent.txt` lists the pictures the cards ask for and this copy of `dist/` does not hold (`dist/media/` is filled at deploy, `build/DEPLOY.md`).

**The other checks of this change**, all on the same tree.

- The conclusions guard: `data/forecast-ledger.json` and `data/hypotheses-history.json` byte for byte as on main; the three reports compared with the previous commit's line by line, every difference an intended one (G2, G6 and G7 of §4, the two `cx_shuttle` rows of the records table, the two new notes of §9).
- The CI list: `edges_check` 0 errors, `links_check` and `links_check --records` PASS, `briefs_meta_check` 0 differences, `records_check` 0 denials, `text_lint` 0 findings, `propagate --check` OK, `brief_refs --check` OK, `media --check` 0 problems, `manifest --check` up to date; also `machines_json_check` PASS and `zenodo_meta --check` up to date.
- The Russian main page is 9,968,307 bytes, under the 10,000,000 that the site's compression allows, with 31 KB to spare.
