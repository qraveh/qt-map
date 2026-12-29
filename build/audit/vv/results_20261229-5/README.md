# results_20261229-5 — the single, random and static suites on the build that closes the third pass of review R4 (cloud thread, 29 Dec 2026)

`VV_PAGE=<abs path>/dist/Quantum-Technology-Atlas-2026.09.html python runner.py <suite> --out results_20261229-5/` for `single`, `random --n 15` and `static`, run from `build/audit/vv/` on the dist of the commit that carries this folder (English page, sha256 5e15c3c06f14e796…), with a Playwright 1.63 venv (Chromium of `/opt/pw-browsers`) in the cloud (`PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`).

A fresh folder, because the runner resumes from the `single.jsonl` it finds; `results_20261229-4/` holds the single suite on the build of the page-size commit, and the three commits of the pass that changed text and bibliography only ran no suite of their own or the single suite alone (`results_20261229-2/`, `results_20261229-3/`).

| suite | states | disagreements | seconds | note |
|---|---|---|---|---|
| single | 409 | 0 | ≈ 284 | all 409 run anew on this build (`new=409`); the same states as results_20261229-4 |
| random | 15 sequences, 312 states | 0 | ≈ 157 | |
| static | 6 checks | 0 | ≈ 159 | |

**What changed since the last full run (`results_20261229/`, the second pass).** Text, bibliography, the code of the page and one generator; no graph node, no edge and no register cell.

- Briefs: the four groups of the third pass (review ledger `data/reviews/R4-2026-12-18.json`, change ledger `data/changes/2026-12-29.json`), works 1088–1112 in the bibliography of the briefs, three sentences of §4.
- The code of the page: each main page carries only its own language's hints (`results_20261229-4/README.md`).
- The generator of chapter 8 (`build/machines_chapter.py`), with this commit: the result of H3 says that its integrated count is taken over the values of the field `control_placement` in all rows, and prints how many of the values stand on devices, how many of those name a demonstration or a plan in the value itself, and how many are the `on-chip microwave` of ion traps. The classifier, the test, the rule and the verdict of H3 are as they were, and so is forecast F5, which reads the same field.
- The ledgers, with this commit: two statements (a logical qutrit on ten ions at Innsbruck; circuits compiled with ancilla qubits on Helios) and five doubt items for the editor. The page shows a ledger's changelog only; no cell of the register changed.

`single.media-absent.txt` lists the pictures the cards ask for and this copy of `dist/` does not hold (`dist/media/` is filled at deploy, `build/DEPLOY.md`).

**The other checks of this commit**, all on the same tree.

- Two builds byte for byte equal: the 1,333 files of `dist/` and the generated files outside it (`data/graph.json`, `data/machines.json`, `CHANGELOG.md`, `README.md`, `.zenodo.json`, the three reports).
- The conclusions guard: `data/forecast-ledger.json` and `data/hypotheses-history.json` byte for byte as on main; the six verdicts as they were, four supported and two partly; each of the three reports differs from the previous commit's in one line, the result of H3, where the new sentences are an insertion and the rest of the line is unchanged.
- The CI list: `edges_check` 0 errors, `links_check` and `links_check --records` PASS, `briefs_meta_check` 0 differences, `records_check` 0 denials, `text_lint` 0 findings, `propagate --check` OK, `brief_refs --check` OK, `media --check` 0 problems, `manifest --check` up to date; also `machines_json_check` PASS, `zenodo_meta --check` up to date, `refs_check` no problems.
- The Russian main page is 9,936,574 bytes, under the 10,000,000 that the site's compression allows, with 63 KB to spare.

**A measurement that is not in this tree.** One doubt item of this commit asks whether three rows of component level count as devices. What flagging them would change was measured in a separate working copy, with one build: three devices fewer, no verdict changed, the present value of forecast F4 one lower. Nothing of that build is committed.
