# Socioeconomic & Public Health Causal Analysis Across Indian Districts (NFHS-5)

![Python](https://shields.io)
![Econometrics](https://shields.io)
![Spatial](https://shields.io)
![License: MIT](https://shields.io)

An end-to-end geospatial data science, dimensionality reduction, and econometric causal inference pipeline analyzing human development and child health outcomes across **341 Indian districts (20 States/UTs)** using **National Family Health Survey (NFHS-4 & NFHS-5)** data.

---

## 1. Problem Statement & Motivation

Evaluating public health and socioeconomic progress across Indian districts presents four core analytical and policy challenges:

1. **Multidimensional Measurement:** Individual survey indicators (literacy, antenatal care, immunization, sanitation, child nutrition) are heavily correlated, making single-metric rankings misleading for resource allocation.
2. **Spatial Spillovers & Regional Clustering:** District development rarely occurs in isolation; policymakers need to distinguish contiguous regional lagging belts from isolated local pockets.
3. **Correlation vs. Causation in Policy:** Observational health data suffers from severe confounding—districts with higher female literacy also tend to have better household infrastructure and stronger state governance. *Does female education causally reduce child stunting (`stunting_u5`) even after controlling for household living standards and state-level policies?*
4. **Identifying "Positive Deviants":** Standard rankings penalize poorer districts, hiding high-leverage success stories—districts achieving remarkably low child malnutrition despite severe structural deprivation.

---

## 2. Architecture & End-to-End Solution Pipeline

To address these questions rigorously without circularity or data leakage, the project is structured into a five-stage reproducible pipeline:

### Stage 0 & 1: Data Engineering, Feature Separation & Spatial Harmonization (`00` & `01`)
* **ID-Based Extraction:** Extracted **18 core indicators** by their exact leading numeric prefix (`1.` through `81.`) from the 104-indicator NFHS-5 survey table, preventing label collisions across identically worded male/female health metrics.
* **Zero-Circularity Feature Design:** Partitioned indicators into **14 Human Development features** (for PCA) and **4 Household Living Standards indicators** (`electricity`, `improved_water`, `improved_sanitation`, `clean_cooking_fuel`) to build an independent **Living Standards Deprivation Index (0–100)** for causal modeling.
* **Geospatial Entity Resolution:** Standardized state/district spelling variations and fuzzy-matched (`rapidfuzz`) all survey records against an India District GeoJSON (`EPSG:4326`).
* **Multivariate Imputation (MICE):** Imputed small-sample suppressed cells (`<25 unweighted cases`) via `IterativeImputer` and validated post-imputation distribution stability.

### Stage 2: Composite District Development Index via PCA (`02`)
* Validated factorability using **Bartlett’s Test of Sphericity** ($\chi^2 = 3,320.40, p < 0.0001$) and the **Kaiser-Meyer-Olkin (KMO)** measure ($\text{KMO} = 0.778$).
* Retained **3 principal components** satisfying the **Kaiser Criterion ($\lambda > 1.0$)** explaining **67.44% of total variance**, weighted them by explained variance, and constructed a normalized **0–100 District Development Index**.

### Stage 3: Spatial Econometrics & Development Tier Clustering (`03`)
* Built a row-standardized Queen-contiguity spatial weights matrix ($W$) from district polygons and quantified geographic clustering via **Global Moran's I** (999 spatial permutations) and **Local Indicators of Spatial Association (LISA)** hot-spot/cold-spot regimes.
* Benchmarked **K-Means** against **Hierarchical Ward Clustering** across $k \in \{3, 4, 5, 6\}$ using Silhouette, Calinski-Harabasz, and Davies-Bouldin indices to classify districts into **4 Development Tiers**.

### Stage 4: Causal Inference & Positive Deviant Diagnostics (`04`)
* **Progressive OLS with State Fixed Effects (`statsmodels`):** Estimated the impact of `female_literacy` on `stunting_u5` controlling for `ls_deprivation_index`, `anc_4visits`, `institutional_births`, and State Fixed Effects (`C(State)`) with state-clustered robust standard errors.
* **Panel First-Difference Model (NFHS-4 $\rightarrow$ NFHS-5, $n = 262$ Matched Districts):** Leveraged longitudinal district changes between 2015–16 and 2019–21 to estimate how within-district gains in women's 10+ years of schooling ($\Delta\text{Schooling}_{10+}$) affected child stunting ($\Delta\text{Stunting}$).
* **Propensity Score Matching (PSM):** Matched **196 high-literacy district pairs** ($\ge 75\%$ vs. $< 75\%$ female literacy) within a `0.05` living-standards propensity caliper to compute the non-parametric **Average Treatment Effect on the Treated (ATT)**.
* **Positive Deviant Spotlight:** Extracted **Externally Studentized Residuals ($r_i < -2.0$)** and **Cook's Distance ($D_i < 4/n$)** from a structural deprivation baseline to identify and profile impoverished districts outperforming expected nutritional outcomes.

---

## 3. Key Empirical Findings

### A. Multidimensional Development Decomposition (PCA)
* **Orthogonal Drivers:** `PC1` ($\lambda = 5.317, 37.87\%$ variance) captures female education and empowerment (`female_school_10yrs` loading `0.83`, `female_literacy` `0.81`), `PC2` ($\lambda = 2.847, 20.28\%$ variance) isolates maternal healthcare access (`institutional_births` `0.70`, `anc_first_trimester` `0.60`), and `PC3` ($\lambda = 1.304, 9.29\%$ variance) captures health insurance and child nutrition dynamics.
* **District Rankings:** **Kerala** swept all top 10 positions nationally, led by **Kozhikode (`100.00`)**, **Kollam (`96.61`)**, **Pathanamthitta (`96.49`)**, **Wayanad (`94.23`)**, and **Thrissur (`94.02`)**. Conversely, the bottom 10 comprised 8 districts in **Bihar** (led by **Purnia `0.00`**, **Saharsa `3.34`**, and **Araria `5.08`**) and 2 in **Nagaland** (**Kiphire `0.58`** and **Tuensang `3.87`**), illustrating how high literacy alone cannot offset severe maternal healthcare deficits.

### B. Causal Impact of Female Education on Child Stunting
* **State Fixed-Effects OLS ($R^2 = 0.568$):** Controlling for household living-standards deprivation, antenatal care, institutional births, and State Fixed Effects with state-clustered standard errors, `female_literacy` remains highly significant ($\beta = -0.266, p < 0.001$). A **10 percentage-point gain in female literacy reduces child stunting by ~2.66 percentage points** within the same state and at equal levels of household infrastructure.
* **Propensity Score Matching (`196` Matched Pairs):** Districts with $\ge 75\%$ female literacy achieved an **ATT of -2.59 percentage points** lower child stunting compared to matched peers with identical household deprivation (`17.0` vs. `17.1` deprivation index).
* **Longitudinal Panel Nuance ($n = 262$ Districts):** Five-year within-district changes in 10+ years of female schooling ($\beta = -0.0137, p = 0.927$) were statistically insignificant over a single NFHS wave, demonstrating that child stunting reflects cumulative, multi-year health capital rather than immediate short-term schooling shifts.

### C. "Positive Deviant" Districts ($n = 7$ Outperformers)
* Seven districts achieved externally studentized residuals $r_i < -2.0$ with low Cook's distance ($D_i < 4/341$): **Reasi** (`r = -3.03`) and **Ramban** (`r = -2.16`) in Jammu & Kashmir; **Bishnupur** (`r = -2.96`), **Imphal West** (`r = -2.42`), **Imphal East** (`r = -2.14`), and **Ukhrul** (`r = -2.04`) in Manipur; and **Cachar** (`r = -2.17`) in Assam.
* Despite slightly worse household living standards than comparable peers (`29.7` vs. `28.4` deprivation), Positive Deviants achieved **17.0 percentage points lower child stunting** (`21.2%` vs. `38.2%`), driven by a **+19.3 percentage-point advantage in 4+ antenatal care visits** (`69.2%` vs. `49.9%`) and **+9.6 percentage points higher female literacy** (`80.8%` vs. `71.2%`).

---

## 4. Visual Gallery

#### 1. Composite District Development Index (0–100 Scale)
![India PCA Development Index](outputs/figures/india_pca_index.png)

#### 2. Spatial Clustering: 4 District Development Tiers
![India Development Tiers](outputs/figures/india_development_tiers.png)

#### 3. Multidimensional Capability Profile Across Tiers
![Tier Radar Profile](outputs/figures/tier_radar_profile.png)

#### 4. Dimensionality Reduction: PCA Biplot (PC1 vs. PC2)
![PCA Biplot](outputs/figures/pca_biplot.png)

#### 5. Residual Diagnostics: Positive Deviant Districts
![Positive Deviants](outputs/figures/positive_deviants.png)

---

## 5. Policy Conclusions & Methodological Limitations

### Policy Recommendations
1. **Pair Infrastructure with Female Secondary Schooling:** Household electricity, sanitation, and clean fuel alone do not eliminate malnutrition; pairing infrastructure investments with female literacy and secondary schooling retention yields compounding reductions in child stunting (`-2.66 pp` per `10 pp` literacy gain).
2. **Scale Frontline Antenatal & Maternal Care:** Replicating the community health worker (ASHA/Anganwadi) outreach observed in positive deviant districts—specifically 4+ antenatal care visits (`+19.3 pp` advantage) and iron-folic acid supplementation—can substantially lower stunting even before structural household poverty is eradicated.
3. **Target Multi-Dimensional Bottlenecks:** District interventions must address local bottlenecks—such as maternal delivery infrastructure in high-literacy northeastern districts (Nagaland) versus simultaneous education, sanitation, and nutrition deficits in eastern belts (Bihar).

### Methodological Limitations & Future Roadmap

## Methodological Limitations & Future Roadmap

### 1. Current Methodological Limitations

1. **Sub-National Sample Coverage (`341` Districts vs. All-India `707` Districts):**
   * The ingested survey table (`NFHS-5-Districts_vgmtzl.csv`) covers **341 districts across 20 States/UTs** rather than all 707 districts nationwide (notably excluding large states such as Uttar Pradesh, Madhya Pradesh, Rajasthan, Tamil Nadu, and Odisha). Findings are therefore representative of these 20 surveyed States/UTs rather than a complete national census.
2. **Ecological Fallacy & District-Level Aggregation:**
   * All PCA indices, clusters, and econometric regressions are estimated on district-level aggregates. High district averages can mask sharp intra-district inequalities across rural vs. urban blocks, caste/tribal subgroups, and household wealth quintiles.
3. **Proxy Constraints for Economic Output & Health Infrastructure:**
   * Because NFHS-5 does not publish district-level GDP per capita or hospital bed density, structural living standards were proxied via a 4-indicator Household Living Standards Deprivation Index (`electricity`, `improved_water`, `improved_sanitation`, `clean_cooking_fuel`). Unmeasured local economic shocks (e.g., agricultural droughts, informal wage shifts) or supply-side hospital capacity could still act as omitted confounders.
4. **Cultural & Dietary Confounders in Positive Deviant Analysis:**
   * All **7 positive deviant districts** ($r_i < -2.0$) are located in **Manipur, Jammu & Kashmir, or Assam**. While our mechanism audit demonstrates substantial advantages in 4+ antenatal care visits (`+19.3 pp`) and female literacy (`+9.6 pp`), unmeasured regional dietary patterns (such as higher animal-source protein and fish consumption compared to predominantly vegetarian mainland states) also contribute to lower baseline stunting.
5. **Survey Wave Attrition & Boundary Splits (`341` $\rightarrow$ `262` Panel Districts):**
   * Newly carved districts created between NFHS-4 (2015–16) and NFHS-5 (2019–21) lacked baseline observations, reducing the longitudinal First-Difference panel from `341` to `262` matched districts. Additionally, NFHS-5 suppresses cells with `<25 unweighted cases`, requiring MICE imputation in small Union Territories and hilly districts.
6. **PCA Indicator Noise (`health_insurance`):**
   * `health_insurance` exhibited low individual sampling adequacy ($\text{KMO} = 0.381$) because state-sponsored insurance schemes (e.g., Arogyasri) vary independently of district socioeconomic development, slightly pulling the overall KMO to `0.778`.

---

### 2. Future Engineering & Analytical Roadmap

* **Full All-India NFHS-5 & NFHS-6 Panel Integration:**
  * Ingest the remaining 366 district fact sheets from IIPS and integrate **NFHS-6** tables to build a complete **707-district, 3-wave longitudinal panel (`2015–16` $\rightarrow$ `2019–21` $\rightarrow$ `2023–24`)**, using official **Local Government Directory (LGD)** parent-child crosswalks to harmonize split district boundaries.
* **Satellite, Environmental & Supply-Side Covariates:**
  * Merge **VIIRS Nighttime Lights (NTL)** radiance (via Development Data Lab's SHRUG platform) as an independent economic proxy, **Rural Health Statistics (RHS)** / **HMIS** records for hospital bed density and direct district Infant Mortality Rates (IMR), and **PM2.5 air pollution / climate anomaly** rasters.
* **Spatial Econometrics & Causal Machine Learning:**
  * Upgrade from State Fixed-Effects OLS to **Spatial Lag (SLM)** and **Spatial Error (SEM)** models (`spreg`) to formally quantify cross-border district spillover effects, and implement **Double Machine Learning (`EconML`)** to estimate non-linear heterogeneous treatment effects across states.
* **Quasi-Experimental Policy Evaluation (Aspirational Districts Programme):**
  * Apply **Staggered Difference-in-Differences** and **Synthetic Control** methods to evaluate whether NITI Aayog's *Aspirational Districts Programme* (launched in 2018) accelerated convergence among Tier 4 districts relative to matched control districts.
* **Interactive Web Application Deployment:**
  * Package `nfhs5_clustered.csv`, `positive_deviant_districts.csv`, and `india_districts_clean.geojson` into a deployed **Streamlit** policy simulator allowing users to compare district radar profiles and simulate stunting reductions under custom literacy and maternal care targets.


---

## Repository Structure

```text
indian_socio_economic_&_public_health_casual_analysis/
├── data/
│   ├── raw/                     # NFHS-5-Districts_vgmtzl.csv & india_districts_nfhs5.geojson
│   └── processed/               # Cleaned CSVs, PCA feature list & simplified GeoJSON
├── notebooks/
│   ├── 00_raw_data_exploration.ipynb
│   ├── 01_etl_and_targeted_eda.ipynb
│   ├── 02_pca_composite_index.ipynb
│   ├── 03_spatial_clustering_maps.ipynb
│   └── 04_causal_inference_deviants.ipynb
├── outputs/
│   └── tables/                  # image_development_tiers.png, india_pca_index.png, pca_biplot, postive_deviants.png,                    │                                   tier_radar_profile.png
│   ├── maps/                    # Interactive HTML choropleths (PCA Index, Tiers, LISA Hotspots)
│   └── tables/                  # positive_deviant_districts.csv
├── src/
│   └── utils.py                 # Indicator mappings & fuzzy geographic matching utilities
├── visual_highlights.ipynb      
├── LICENSE
├── .gitignore
├── requirements.txt
└── README.md
```

---

## How to Reproduce

1. **Clone the repository and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   ```
2. **Install dependencies and register the Jupyter kernel:**
   ```bash
   pip install -r requirements.txt
   python -m ipykernel install --user --name=nfhs5-venv --display-name="Python (nfhs5-venv)"
   ```
3. **Run the notebooks sequentially (`00` $\rightarrow$ `04`)** using the `Python (nfhs5-venv)` kernel. Interactive maps will export automatically to `outputs/maps/`.

---

## Data Sources & Citations
* **National Family Health Survey (NFHS-5, 2019–21 & NFHS-4, 2015–16):** International Institute for Population Sciences (IIPS) and Ministry of Health and Family Welfare (MoHFW), Government of India.
* **District Geospatial Boundaries:** NFHS-5 707-District Boundary GeoJSON (`EPS:4326`).