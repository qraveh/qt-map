# results_20270102-3 — the single suite on the build that makes the courses visible from the main page (cloud thread, 2 Jan 2027)

`VV_PAGE=<abs path>/dist/Quantum-Technology-Atlas-2026.09.html python runner.py single --out results_20270102-3/`, run from `build/audit/vv/` on the dist of the commit that carries this folder (English page, sha256 96abd29cf4086cd7…), with a Playwright 1.63 venv (Chromium of `/opt/pw-browsers`) in the cloud (`PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`).

| suite | states | disagreements | seconds | note |
|---|---|---|---|---|
| single | 415 | 0 | ≈ 355 | all run anew on this build (`new=415`) |

The random and static suites were not run: no node or edge of the graph, no machine and no cell changed, and the selection logic of the map is as it was. The folder `results_20270102-2/` belongs to another branch of the same day, the lists of machines and companies.

**What changed since `results_20270102/`.** The page and its generator, not the data.

- A card in the masthead and an entry of the contents, both leading to the page of courses (`build/course.py`, `build/build_html.py`, `build/page_css.py`); on the map, a link on the card of an architecture whose course is open (`build/map_js.py`).
- The page of courses in three languages, `course/index.html` (`build/course.py`, `build/pages.py`), and «Courses» in the bar of every record page; the facts on the chapters in `data/course.json`.
- One sentence of the changelog, the ledger's item 17, one errata entry.

`single.media-absent.txt` lists the pictures the cards ask for and this copy of `dist/` does not hold (`dist/media/` is filled at deploy, `build/DEPLOY.md`).

**The other checks of this commit**, all on the same tree.

- Two builds byte for byte equal: the 1,366 files of `dist/`. `manifest.json` was written once more after them, when the page of courses left its counts of records.
- The conclusions guard: `report/`, `data/graph.json`, `data/forecast-ledger.json` and `data/hypotheses-history.json` are untouched; on the English main page 6 lines changed and 13 were added, none of them in a chapter of the report.
- The CI list: `edges_check` 0 errors, `links_check` and `links_check --records` PASS, `briefs_meta_check` 0 differences, `records_check` 0 denials, `text_lint` 0 findings, `propagate --check` OK, `brief_refs --check` OK, `media --check` 0 problems, `manifest --check` up to date; also `machines_json_check` PASS, `zenodo_meta --check` up to date, `refs_check` no problems, `table_check` 0 problems.
- `links_check --records` now follows the main pages' own links too and fails when one of them has lost its card or its entry of the contents; tried with the card taken out of the page, it names the nine missing ways.
- In the browser: `c2_smoke`, `sort_check`, `tips_lang_check` (49 checks) and `tablenum_check` PASS. `mobile_check` passes 69 checks and fails its three assertions on pictures, as it does in every cloud run without `dist/media/`.
- The ways to the courses walked in the three languages, at 1440×900 and on a phone of 390 px: the card (the whole of it the link, reached by the keyboard too), the contents and the phone's drawer, the link on the map's card, the bar of a record page, Find, and the card's link after each switch of the language in place.
- The place of the map, before and after: at 1025, 1280, 1440 and 1920 px the masthead's height, the map's top and its scale are the same in the three languages. On a phone of 390 px the masthead grows by 71 px in English and Hebrew and by 88 px in Russian; at 768 and 1024 px by 13 to 40 px, and the map's scale falls by 1 to 3 points.
- The Russian main page is 9,998,345 bytes, under the 10,000,000 that the site's compression allows, with 1,655 to spare.
