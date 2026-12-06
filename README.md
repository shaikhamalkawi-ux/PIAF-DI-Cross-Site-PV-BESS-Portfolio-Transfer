# PIAF-DI — Cross-site PV–battery candidate portfolio transfer

Public research companion for the study of representation limits and transfer-selection loss in solar-powered EV charging. The deposited R6R8 scientific baseline remains unchanged. The author-review manuscript is not redistributed here.

## Interactive HTML companion

**[Open the browser application (GitHub Pages)](https://shaikhamalkawi-ux.github.io/PIAF-DI-Cross-Site-PV-BESS-Portfolio-Transfer/)** — Pages deployment completed successfully on 2026-12-06 ([deployment record](https://github.com/shaikhamalkawi-ux/PIAF-DI-Cross-Site-PV-BESS-Portfolio-Transfer/actions/runs/47641866468)); the project owner confirmed that the public links work. You can also [download the standalone HTML file](https://raw.githubusercontent.com/shaikhamalkawi-ux/PIAF-DI-Cross-Site-PV-BESS-Portfolio-Transfer/main/docs/index.html) (save as `index.html` and open it in a browser). No Python, accounts, or server are needed to run the downloaded file.

The application starts with a clearly marked **synthetic 20-day example**. Choose either candidate lattice, a descriptive loss threshold, or import a complete-day interval-energy CSV. It calculates the frozen four-label loss, the exact same-budget percentile and the exact local floor, and separates selection excess from the floor. Inputs stay in the browser. This is a model-conditional research demonstration, not a battery-sizing recommendation, a physical installation design, or a prospective guarantee.

### Companion 2.0

The default example and original scientific engine remain unchanged. Added holdout energy totals, average daily power profiles, a modeled EV energy-supply comparison, exact retrospective budget curves for 1–4 labels, minimum nominal-label cardinality at the selected threshold, requirement-level coverage gaps, candidate filters, CSV/JSON export and browser print/PDF. All results are local to the browser. These are observed-response diagnostics, not future guarantees or battery recommendations.

## Scientific reproduction

- **[Download the complete approved R6R8 public reproducibility archive](reproducibility/R6R8_PUBLIC_REPRODUCIBILITY_LICENSE_CORRECTED_V04R2_20260922.zip)**. Exact SHA-256: `4017d7a3107832ef20deb54041dbc9663e73f3c774818e9c8978ff9264799e18`.
- Archival DOI recorded in the manuscript: [10.5281/zenodo.22894501](https://doi.org/10.5281/zenodo.22894501). This repository update does not create a new DOI or alter that archive.
- Read the [reproduction instructions](reproducibility/README.md), [source identities and hashes](data_manifest/SOURCE_LOCKS.csv), and [application verification](qa/README.md).
- For the original complete replay, extract the archive and follow its `README.md`; do not confuse the HTML example with empirical replication. Original third-party raw sources are obtained directly from their repositories.

## Licences and publication boundary

The archived author-approved release is component-licensed: MIT for original software, CC BY 4.0 for the eligible original documentation/contributions, CC BY-NC-SA 4.0 for the scoped SlimPark adaptations. Preserve the archive's [licence map and notices](LICENSES.md). The new HTML companion and Python companion are original software under the same MIT code licence; the synthetic example is a generated demonstration. The linked ZIP is **not** wholly MIT. No private Drive workspace identifiers, unpublished manuscript, confidential information, or additional third-party raw datasets are introduced in this update. Subsequent private research extensions are not promoted into the deposited manuscript or public archive.
