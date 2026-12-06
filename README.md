# District Development and Child Health in India
### An exploratory statistical analysis of NFHS-4 and NFHS-5 district indicators

How do education, household living standards, and access to maternal healthcare
relate to child health across Indian districts?

I used National Family Health Survey data to explore these relationships,
summarise development indicators, and identify districts whose health outcomes
differ from what a simple deprivation model would predict.

The project combines data cleaning, PCA, clustering, geographic visualisation,
and regression analysis. Its findings describe district-level associations,
not established causal effects.

**Status:** Core analysis implemented. Geographic matching, index sensitivity,
and statistical robustness checks are being reviewed.

---

## Problem Statement

A single indicator rarely captures how a district is doing. Two districts may
have similar overall development scores but very different challenges: one
may have low educational attainment, while another has relatively high literacy
but limited access to maternal healthcare.

This project investigates four questions:

1. How can several correlated health and education indicators be summarised?
2. What development profiles emerge when districts are grouped?
3. Is female literacy associated with lower child stunting after accounting
   for observed district characteristics and state differences?
4. Which districts have lower stunting than predicted by their household
   living standards, and warrant closer investigation?

The aim is to describe patterns and generate research questions—not to identify
a proven policy intervention.

---

## Data and Coverage

| Item | Coverage in this analysis |
|---|---|
| Primary source | NFHS district fact-sheet estimates compiled into a CSV |
| Survey waves | NFHS-4, 2015–16; NFHS-5, 2019–21 |
| Unit of analysis | District |
| NFHS-5 districts | 341 |
| States and Union Territories | 21 |
| Indicators in the source table | 104 |
| Selected indicators | 18 |
| Indicators used for PCA | 14 |
| Household living-standards indicators | 4 |
| Districts in the first-difference analysis | 262 |
| Initial geographic matches | 307 of 341; match accuracy remains under review |

This is a subset of Indian districts. Results should not be presented as
national rankings or estimates representative of all India.

Districts are identified using state–district combinations rather than
district names alone.

### Data sources

- **NFHS-4 and NFHS-5:** International Institute for Population Sciences
  (IIPS) and the Ministry of Health and Family Welfare, Government of India.
- **Compiled district table:** `NFHS-5-Districts_vgmtzl.csv`
  — [Source for NFHS-5 compiled district table](https://github.com/pratapvardhan/NFHS-5/blob/master/NFHS-5-Districts.csv).
- **District boundaries:** `india_districts_nfhs5.geojson`
  — [Source for NFHS-5 district boundaries](https://github.com/SaiSiddhardhaKalla/NFHS/blob/main/Districts.geojson).

The analysis uses published district estimates, not household-level microdata.
The CSV compilation and geographic boundaries should be cited separately
from the original survey.

---

## What I Did

### 1. Audited and prepared the survey data

- Checked the table structure, district coverage, missing values, and
  small-sample suppression notes.
- Extracted numeric indicator IDs to distinguish similarly worded indicators.
- Reshaped the long-format survey table into district-level datasets.
- Prepared observations from both survey waves for comparison.

### 2. Created separate indicator groups

I used 14 education, maternal-health, and child-health indicators for PCA.

Four infrastructure indicators were kept separate:

- Electricity
- Improved drinking water
- Improved sanitation
- Clean cooking fuel

Their average non-access rate forms a descriptive living-standards deprivation
index. It is a proxy used in this analysis, not an official poverty or MPI measure.

Keeping these indicator groups separate avoids direct feature overlap.
It does not make them statistically independent or eliminate confounding.

### 3. Handled missing values

I used `IterativeImputer` to fill missing values in the selected NFHS-5
indicators.

This is **iterative single imputation**, not a full multiple-imputation analysis.
The current models do not propagate imputation uncertainty.

### 4. Summarised development patterns

- Standardised the 14 PCA indicators.
- Examined the correlation structure using Bartlett's test and KMO.
- Retained three principal components using the eigenvalue-above-one rule.
- Constructed an exploratory, variance-weighted development index.
- Compared K-Means and Ward clustering for different numbers of groups.

The index's component weighting and ranking stability require sensitivity checks.
PCA captures variation in the selected indicators; it does not establish an
objectively correct definition of development.

### 5. Mapped district patterns

I matched survey records to district polygons and generated interactive maps
of the development index and cluster assignments.

The initial run matched 307 of 341 records. Unmatched records and possible
many-to-one matches need review before drawing firm spatial conclusions.

The current neighbourhood quadrant map is descriptive. It should not be
interpreted as a significance-tested LISA hotspot map.

### 6. Examined education and child stunting

The regression analysis includes:

- A bivariate literacy–stunting model.
- A model adding living-standards and maternal-care indicators.
- A model adding state fixed effects, with state-clustered standard errors.
- A first-difference model using changes between NFHS-4 and NFHS-5.
- An exploratory nearest-neighbour matching comparison.
- Residual diagnostics to identify districts for further investigation.

---

## Main Results

These results refer to the documented notebook run. Index-related results
may change following the planned sensitivity checks.

| Analysis | Result | Interpretation |
|---|---|---|
| PCA | Three components explained 67.44% of variation | Several dimensions are needed to describe the selected indicators |
| KMO | Overall KMO: 0.778; health insurance: 0.381 | The insurance indicator warrants particular review |
| Clustering | Four-cluster K-Means silhouette: 0.1929 | Groups overlap substantially; they are descriptive profiles, not clearly separated categories |
| State fixed-effects regression | Female literacy coefficient: −0.266; model R²: 0.568 | Higher literacy was associated with lower stunting, conditional on included controls |
| First-difference regression | Secondary-schooling change coefficient: approximately −0.014 | The fitted model did not detect a clear association with changes in stunting |
| Residual screening | Seven districts had externally studentized residuals below −2 | These are exploratory candidates for follow-up, not confirmed policy success stories |

### Interpreting the literacy coefficient

In the state fixed-effects model, a 10 percentage-point higher female literacy
rate was associated with approximately **2.66 percentage points lower child
stunting**, conditional on the included controls.

This is not an estimated intervention effect. Unmeasured district differences
could still explain part of the relationship.

### Why the cross-sectional and longitudinal results differ

The cross-sectional model uses female literacy. The first-difference model uses
women with 10 or more years of schooling because the literacy indicator has no
NFHS-4 values in this compiled file.

These are different education measures, and the models use different sources
of variation. Survey error and time-varying confounding may also affect the
longitudinal estimates.

The first-difference model additionally produced a positive coefficient for
changes in antenatal visits. This remains an interpretation question—not
evidence that antenatal care causes worse outcomes.

### Exploratory matching and residual analysis

The initial matching analysis compared districts above and below 75% female
literacy using living-standards deprivation alone. It reused control districts
and did not estimate uncertainty around the matched difference.

Similarly, selecting districts because they have unusually low residuals does
not establish why they performed differently. Any subsequent comparison of
their health outcomes is partly driven by that selection.

Both analyses are treated as exploratory.

---

## Conclusions

The analysis suggests that district development cannot be reduced to a single
indicator without losing important differences.

Female literacy was negatively associated with child stunting in the
cross-sectional models. However, the first-difference analysis did not establish
a corresponding relationship between changes in secondary schooling and stunting.

The practical contribution is a reproducible way to explore district profiles,
compare statistical specifications, and identify questions for further study.
It does not establish which intervention would reduce stunting, or by how much.

---

## Limitations

- **Partial coverage:** The dataset does not include all Indian districts.
- **District-level aggregation:** District associations cannot be interpreted
  as individual or household effects.
- **Survey uncertainty:** Estimates have different underlying sample sizes;
  the current analysis does not model their design-based sampling variances.
- **Single imputation:** Missing-data uncertainty is not propagated.
- **Geographic uncertainty:** Boundary compatibility and fuzzy matches need
  additional verification.
- **Index choices:** Indicator selection, component weighting, and scaling
  can affect rankings.
- **Limited state clusters:** Inference based on 21 state clusters requires
  caution and further small-sample checks.
- **Observational design:** Fixed effects and matching do not remove all
  confounding or establish causality.

---

## Future Work

### Immediate validation priorities

- [ ] Verify geographic matches, duplicate polygon assignments, and boundary years.
- [ ] Confirm that matched districts are geographically comparable across waves.
- [ ] Test index sensitivity to indicator selection and weighting choices.
- [ ] Compare complete-case and imputed analyses.
- [ ] Evaluate cluster stability rather than relying only on internal scores.
- [ ] Strengthen small-cluster inference and report confidence intervals.
- [ ] Review residual candidates under alternative baseline models.

### Further extensions

- [ ] Expand coverage using additional official district fact sheets.
- [ ] Estimate global and local spatial autocorrelation on verified boundaries,
      with permutation tests and appropriate multiple-testing treatment.
- [ ] Incorporate independently sourced economic and health-service indicators.
- [ ] Develop a more clearly identified policy-evaluation question if suitable
      intervention, comparison, and timing data become available.

---

## Repository Structure

```text
.
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
│   ├── 00_raw_data_exploration.ipynb
│   ├── 01_etl_and_targeted_eda.ipynb
│   ├── 02_pca_composite_index.ipynb
│   ├── 03_spatial_clustering_maps.ipynb
│   └── 04_causal_inference_deviants.ipynb
├── outputs/
│   ├── maps/
│   └── tables/
├── src/
│   └── utils.py
├── requirements.txt
├── LICENSE
└── README.md
```

Notebook 04 retains its original filename; its findings are interpreted as
exploratory observational analysis, not established causal estimates.

---

## Reproduce the Analysis

### 1. Clone the repository

```bash
git clone https://github.com/SakshiShrivastav12/india-socioeconomic-public-health-causal-analysis.git
cd india-socioeconomic-public-health-causal-analysis
python -m venv .venv
```

### 2. Activate the environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
python -m pip install jupyterlab
```

### 4. Prepare the input files

Place the following files in `data/raw/`:

- `NFHS-5-Districts_vgmtzl.csv`
- `india_districts_nfhs5.geojson`

Use the source links above and respect the original data providers' terms.

### 5. Run the notebooks

```bash
jupyter lab
```

Run notebooks **00 → 04** in order, restarting each kernel and executing all
cells from top to bottom.

Processed datasets are written to `data/processed/`, interactive maps to
`outputs/maps/`, and exported tables to `outputs/tables/`.

Download generated HTML maps and open them in a browser to view them
interactively.

---

## Tools

Python · pandas · NumPy · SciPy · scikit-learn · statsmodels · GeoPandas ·
Matplotlib · Seaborn · Plotly · RapidFuzz

---

## Author

**Sakshi Shrivastav**

Data analysis, statistical modelling, and applied quantitative research.

[GitHub](https://github.com/SakshiShrivastav12)

## License

See [LICENSE](LICENSE) for repository licensing.
Source datasets remain subject to their providers' terms.