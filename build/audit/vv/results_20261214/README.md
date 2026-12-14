# results_20261214 — the single suite on the build of the answers of 14 Dec 2026 (cloud session, ticket 20261214-1)

`VV_PAGE=<abs path>/dist/Quantum-Technology-Atlas-2026.09.html python runner.py single --out results_20261214/` run from `build/audit/vv/` on the dist of the commit that carries this folder (English page), with a Playwright 1.63 venv (Chromium of `/opt/pw-browsers`) in the cloud (`PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers`).

| suite | states | disagreements | seconds | note |
|---|---|---|---|---|
| single | 402 | 0 | ≈ 372 | every lens value, every architecture, every technology, every machine alone — the graph's new technologies (dec_auton, enc_spincat, e_neon) and the register's new machine (infleqtion-shunkai) included |

**What changed.** No oracle, driver or generator code. The graph gained three technologies (dec_auton on the cat-and-GKP architecture, enc_spincat on the two trapped-ion architectures, e_neon on the superconducting one) and one alternate on an existing architecture (ro_reset on cat-and-GKP); the register gained one machine with its rows, and the two Nord Quantique machines' decoder cells moved from the gap ∅G-auton to dec_auton. The suite runs because the change-impact matrix asks it when the graph and the machine rows change. The oracle's self-test (`test_oracle.py`): 9 tests OK.

`single.console.txt` holds 144 lines `Failed to load resource: net::ERR_FILE_NOT_FOUND`: the pictures, which the cloud clone does not have (`dist/media/` is filled at deploy, `build/DEPLOY.md`), as in results_20261128.

Skipped: `c2_smoke` and `mobile_check` — no UI code and no page chrome changed.
