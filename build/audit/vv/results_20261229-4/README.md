# results_20261229-4 — the single suite on the build whose main pages carry only their own language's hints (cloud thread, 29 Dec 2026)

`VV_PAGE=<abs path>/dist/Quantum-Technology-Atlas-2026.09.html python runner.py single --out results_20261229-4/`, run from `build/audit/vv/` on the dist of the commit that carries this folder (English page, sha256 f82198835c9eb756…), with a Playwright 1.63 venv (Chromium of `/opt/pw-browsers`) in the cloud (`PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`).

A fresh folder, because the runner resumes from the `single.jsonl` it finds; `results_20261229-3/` holds the run on the previous commit's build.

| suite | states | disagreements | seconds | note |
|---|---|---|---|---|
| single | 409 | 0 | ≈ 290 | all 409 run anew on this build (`new=409`); the same states as results_20261229-3 |

The random and static suites are run on the last commit of the third pass, not on each of its steps.

**What changed.** Code of the page and of its generator, no data and no text: `build/build_html.py` (`tips_page()`, `LANG_JS`, the place of the hints script, the first line of each `dist/lang/<L>.js`) and the hints block of `build/audit/release_check.py`. Until this commit every main page carried the hints (`window.__TIPS`, 239 keys a language) of all three languages; now it carries its own language's, and the other two arrive with the language fragment the page already loads for everything else of that language. Until a fragment arrives, a hint of its language shows the page's own text.

| main page | bytes before | bytes now | saved |
|---|---|---|---|
| English | 8,160,430 | 8,011,291 | 149,139 |
| Russian | 9,993,098 | 9,883,336 | 109,762 |
| Hebrew | 9,004,176 | 8,875,889 | 128,287 |

The Russian page is the largest, and the site's content network compresses only objects of 1,000 to 10,000,000 bytes (the docstring of `mach_packed()` in `build/build_html.py`); it now has 116,664 bytes to spare where it had 6,902.

**What shows that nothing else moved.**

- Of the 1,333 files of `dist/`, ten differ from the previous commit's: the three main pages under their two names each, the three `lang/<L>.js` and `manifest.json`. Each page's inline hints equal the previous page's hints of its own language; with the hints script and the addition to `LANG_JS` taken out, the rest of each page is byte for byte the previous page. Each fragment is the previous file after one new first line.
- Two builds of this tree give the same 1,333 files (sha256 of each).
- `build/audit/tips_lang_check.py` (new with this commit, standalone, needs Playwright): for each of the three pages, the own hints inline, the others' after their fragments, a hover in each language showing that language's text, the fragments blocked (a hint of another language then shows the page's text), a stored choice of another language at load, and no script error — 49 checks, none failed.
- The hints block of `release_check.py`, run on the built pages and on two spoiled copies (a fragment whose hint differs from its page's; a page lacking a key that pages use): passes the first, refuses the other two.
- The UI suites: `c2_smoke.py` PASS; `table_check.py` 0 problems in the three languages; `mobile_check.py` fails only its three picture assertions, which need the `media/` folder that a cloud copy of `dist/` does not hold.
- The CI list on this tree: `edges_check` 0 errors, `links_check` and `links_check --records` PASS, `briefs_meta_check` 0 differences, `records_check` 0 denials, `text_lint` 0 findings, `propagate --check` OK, `brief_refs --check` OK, `media --check` 0 problems, `manifest --check` up to date; also `machines_json_check` PASS and `zenodo_meta --check` up to date.
- The conclusions guard: `data/forecast-ledger.json` and `data/hypotheses-history.json` byte for byte as on main; the three reports are untouched.

`single.media-absent.txt` lists the pictures the cards ask for and this copy of `dist/` does not hold (`dist/media/` is filled at deploy, `build/DEPLOY.md`).
