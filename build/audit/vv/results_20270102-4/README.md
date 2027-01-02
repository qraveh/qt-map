# results_20270102-4 — the single suite on the build that settles the second look at the lists and the cards (cloud thread, 2 Jan 2027)

`VV_PAGE=<abs path>/dist/Quantum-Technology-Atlas-2026.09.html python runner.py single --out results_20270102-4/`, run from `build/audit/vv/` on the dist of the commit that carries this folder (English page, sha256 61b6aac97bb9c09e…), with a Playwright 1.63 venv (Chromium of `/opt/pw-browsers`) in the cloud (`PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`).

| suite | states | disagreements | seconds | note |
|---|---|---|---|---|
| single | 415 | 0 | ≈ 327 | all run anew on this build (`new=415`) |

The random and static suites were not run: no node or edge of the graph, no machine and no cell changed, and the selection logic of the map is as it was.

**What changed since `results_20270102-2/`.** The lists, the cards of the organisations and the count of their mentions in the briefs. An independent reading of the lists' code found 25 faults; each is mended and has a check of its own.

- Search: figures as people write them («more than 100 qubits», «от 50 до 200», «since 2026»), names of machines that hold figures, code names in the three languages, the maker of a machine that stands at a centre (`build/lists/lists.js`, `build/lists.py`, `build/list_words.py`).
- The browser's Back: a card, the comparison and the phone's sheet of filters each take one step, and an address typed over an open card opens (`build/lists/lists.js`, `build/lists/stage.js`).
- The mentions of the organisations in the briefs are counted anew by `python3 build/orgs.py --mentions`: 26 of 95 change, no other field (`data/orgs/organisations.json`).
- The card: machines that only stand on an institute's site are not called its own; money, dates and plans are printed in one form (`build/org_card.py`, `build/org_knowledge.py`, `build/pages.py`).

`single.media-absent.txt` lists the pictures the cards ask for and this copy of `dist/` does not hold (`dist/media/` is filled at deploy, `build/DEPLOY.md`).

**The other checks of this commit**, all on the same tree.

- Two builds in two folders, byte for byte equal. The Russian main page is 9,860,779 bytes.
- The conclusions guard: the text of the eleven chapters of the report on the English page is the same as on the page of `0156381`; `data/forecast-ledger.json`, `data/hypotheses-history.json`, `report/`, `README.md` and `CHANGELOG.md` are untouched.
- The lists: `build/audit/lists_check.py` on the data (24 assertions) and in the browser (55 searches; 48 conditions on a desktop, 14 on a phone and 7 on the two index pages, each in the three languages), no failure.
- The CI list: `edges_check` 0 errors, `links_check` and `links_check --records` PASS, `briefs_meta_check` 0 differences, `records_check` 0 denials, `text_lint` 0 findings, `propagate --check` OK, `brief_refs --check` OK, `media --check` 0 problems, `manifest --check` up to date; also `machines_json_check`, `table_check`, `tablenum_check`, `sort_check`, `tips_lang_check` and `c2_smoke` PASS. `mobile_check` fails its three assertions on pictures, as it does in every cloud run without `dist/media/`.
