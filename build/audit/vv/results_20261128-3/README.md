# results_20261128-3 — the single suite on the build of Part B (cloud thread, ticket 20261128-3, 28 Nov 2026)

`VV_PAGE=<abs path>/dist/Quantum-Technology-Atlas-2026.09.html python runner.py single --out results_20261128-3/` run from `build/audit/vv/` on the dist of the commit that carries this folder (English page), with a Playwright 1.63 venv (Chromium 158) in the cloud (`PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`).

| suite | states | disagreements | seconds | note |
|---|---|---|---|---|
| single | 398 | 0 | ≈ 258 | every lens value, every architecture, every technology, every machine alone — the same states as results_20261128 |

**What changed.** Generator code: the cards (build/cards.py, build/map_js.py) give a quantity's name its definition as a tooltip and print dB values with their unit; §7.9 and §7.10 (build/make_sections.py) gain a definitions table and a closing paragraph computed from the data. Data: fifteen record keys with their definitions (data/graph_data.py, data/i18n/graph_he.json), 24 technology and 16 machine records. No station, edge or node changed, so the lit sets are those of results_20261128; the suite runs because the change-impact matrix asks it for generator code. The oracle's self-test (`test_oracle.py`): OK.

`single.console.txt` holds 144 lines `Failed to load resource: net::ERR_FILE_NOT_FOUND`: the pictures, which the cloud clone does not have (`dist/media/` is filled at deploy, `build/DEPLOY.md`), as in results_20261128.

Also run on this build, because the cards' markup changed (the UI row of the matrix): `c2_smoke` PASS (308 checks); `mobile_check` passes everything but its three picture assertions, which need the `media/` folder and fail in the cloud by design. A first `c2_smoke` run had found the definitions table placed first in §7.9, where `build_html.SORT_TABLES` tags the date-sorted table; the table now follows the records table, and this folder is the run on that build.
