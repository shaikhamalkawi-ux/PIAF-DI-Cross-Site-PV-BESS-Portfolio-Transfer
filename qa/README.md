# HTML companion verification

`BROWSER_PARITY.json`: eight example comparisons (four cadences × two lattices), one no-positive-benefit check and three invalid-input rejection tests; 12/12 pass. The original Python core is the independent reference for candidate duties, dispatch, Pareto screening and the exact subset comparison. Maximum numeric difference for the compared outputs: 0.0 on these fixtures. This is not a universal proof of cross-runtime bit identity.

`BROWSER_UI.json`: 13 offline Chromium checks pass (default example, lattice switch, local file import, JSON export, example CSV export, invalid-input rejection, reset, and mobile overflow); no page errors or external network requests. The sandbox blocked local file navigation, so the exact standalone HTML was loaded with `set_content` for this local DOM/interaction test. Public Pages availability is a distinct deployment check.

`test_browser_parity.py` and `test_browser_ui.py` reproduce these local checks. The original empirical QA remains in the approved R6R8 archive and is not recast as application QA.

Companion 2.0 adds `test_extended_diagnostics.py` and `EXTENDED_DIAGNOSTICS.json`: eight independent example fixture checks across both lattices and four cadences, plus 120 random coverage-graph comparisons against SciPy MILP. The original engine is unchanged. CSV/JSON export and the print action are covered by the browser checks. Run with Node, NumPy, SciPy, Playwright and Chromium.
