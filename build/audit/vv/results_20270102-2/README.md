# results_20270102-2 — the single suite on the build that brings the two lists of the main page and the new cards of the organisations (cloud thread, 2 Jan 2027)

`VV_PAGE=<abs path>/dist/Quantum-Technology-Atlas-2026.09.html python runner.py single --out results_20270102-2/`, run from `build/audit/vv/` on the dist of the commit that carries this folder (English page, sha256 384d5185aaa4c529…), with a Playwright 1.63 venv (Chromium of `/opt/pw-browsers`) in the cloud (`PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`).

| suite | states | disagreements | seconds | note |
|---|---|---|---|---|
| single | 415 | 0 | ≈ 248 | all run anew on this build (`new=415`) |

The random and static suites were not run: no node or edge of the graph, no machine and no cell changed, and the selection logic of the map is as it was.

**What changed since `results_20270102/`.** The page and its generator, not the data.

- The stage of the map has two more buttons, «Machines» and «Companies»: each opens a list of the whole set (207 machines; 95 organisations, 59 of them companies) with search, filters with counts, sorting, groups, comparison, export and a card for each row (`build/lists.py`, `build/lists/`). The lists are loaded when they are opened (`dist/assets/`), and both also stand as pages of their own (`machine/index.html`, `organisation/index.html`).
- The page of an organisation is a card: what it is, its machines, its history, everything the Atlas holds on it (`build/org_card.py`, `build/org_knowledge.py`).
- The texts of the graph in the two other languages moved from each main page into `dist/lang/<L>.js`, which the page already loads when the language changes. The Russian main page is 9,861,347 bytes, 133 KB less than before.

`single.media-absent.txt` lists the pictures the cards ask for and this copy of `dist/` does not hold (`dist/media/` is filled at deploy, `build/DEPLOY.md`).

**The other checks of this commit**, all on the same tree.

- Two builds in two folders, byte for byte equal.
- The conclusions guard: the text of the eleven chapters of the report on the English page is the same as on the page of `0156381`; `data/forecast-ledger.json`, `data/hypotheses-history.json`, `report/`, `README.md` and `CHANGELOG.md` are untouched.
- The lists: `build/audit/lists_check.py` on the data (21 assertions) and in the browser (`--browser search desktop phone pages`, each language), no failure.
- The CI list: `edges_check` 0 errors, `links_check` and `links_check --records` PASS, `briefs_meta_check` 0 differences, `records_check` 0 denials, `text_lint` 0 findings, `propagate --check` OK, `brief_refs --check` OK, `media --check` 0 problems, `manifest --check` up to date; also `machines_json_check`, `table_check`, `tablenum_check`, `sort_check`, `tips_lang_check` and `c2_smoke` PASS. `mobile_check` fails its three assertions on pictures, as it does in every cloud run without `dist/media/`.
