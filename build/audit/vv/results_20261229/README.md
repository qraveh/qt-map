# results_20261229 — the single, random and static suites on the build that carries the second pass of review R4 (cloud thread, 29 Dec 2026)

`VV_PAGE=<abs path>/dist/Quantum-Technology-Atlas-2026.09.html python runner.py <suite> --out results_20261229/` for `single`, `random --n 15` and `static`, run from `build/audit/vv/` on the dist of the commit that carries this folder (English page, sha256 2f6ad5ef3849ce90…), with a Playwright 1.63 venv (Chromium of `/opt/pw-browsers`) in the cloud (`PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`).

| suite | states | disagreements | seconds | note |
|---|---|---|---|---|
| single | 409 | 0 | ≈ 293 | the same 409 states as results_20261228 |
| random | 15 sequences, 312 states | 0 | ≈ 145 | |
| static | 6 checks | 0 | ≈ 131 | |

**What changed.** Data, text and one generator; no code of the page and none of the suite (`data/reviews/R4-2026-12-18.json`, `data/changes/2026-12-29.json`).

- The graph: the description and the records of the ion–photon link (`ic_ionphoton`: a third record, the two-trap entanglement rate of 2020) and the definition of the record key `quops_rate`; the suites ran because the lit sets are computed from the graph.
- The generator of chapter 8 (`build/machines_chapter.py`): the result of H5 prints how many of the primary interconnect cells of its linked devices are verified (5 of 6). The test, the rule and the verdict are as they were.
- The register: cells and wording of five machines and one record; three cells gain their verification mark (758 of 2,181).

`single.media-absent.txt` lists the pictures the cards ask for and this copy of `dist/` does not hold (`dist/media/` is filled at deploy, `build/DEPLOY.md`).

**The other checks of this change**, all on the same tree.

- Two builds byte for byte equal: the 1,333 files of `dist/` and the generated files outside it (`data/graph.json`, `data/machines.json`, `CHANGELOG.md`, `README.md`, `.zenodo.json`, the three reports).
- The conclusions guard: `data/forecast-ledger.json` and `data/hypotheses-history.json` byte for byte as on main; the six verdicts as they were, four supported and two partly; the three reports compared with the previous commit's line by line, every difference an intended one (§2.3, the table of axis A in §3.1, §5.1, the gap sentence of §7.6, the records table, the definition of `quops_rate`, the counts of verified cells, the result of H5 and the list of machines with no verified cell, 40 where 41 stood).
- The CI list: `edges_check` 0 errors, `links_check` and `links_check --records` PASS, `briefs_meta_check` 0 differences, `records_check` 0 denials, `text_lint` 0 findings, `propagate --check` OK, `brief_refs --check` OK, `media --check` 0 problems, `manifest --check` up to date; also `machines_json_check` PASS, `zenodo_meta --check` up to date, `refs_check` no problems.
- The Russian main page is 9,955,020 bytes, under the 10,000,000 that the site's compression allows, with 45 KB to spare.
