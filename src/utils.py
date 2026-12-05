import re
import numpy as np
import pandas as pd
from rapidfuzz import process, fuzz


# 4 Household Living Standards Indicators (Used as Economic/Deprivation Control, mirroring NITI Aayog MPI)
LIVING_STANDARDS_MAP = {
    7: "electricity",             # Population living in households with electricity (%)
    8: "improved_water",          # Households with improved drinking-water source (%)
    9: "improved_sanitation",     # Households using improved sanitation facility (%)
    10: "clean_cooking_fuel"      # Households using clean fuel for cooking (%)
}

# 14 Human Development Indicators (Used for PCA Composite Index - no overlap with Living Standards control)
PCA_INDICATOR_MAP = {
    1: "female_school_ever",      # Female population age 6+ ever attended school (%)
    12: "health_insurance",       # Any usual member covered under health insurance (%)
    14: "female_literacy",        # Women who are literate (%) [NFHS-5 only]
    15: "female_school_10yrs",    # Women with 10+ years of schooling (%)
    16: "child_marriage_women",   # Women age 20-24 married before age 18 (%) [INVERT]
    32: "anc_first_trimester",    # Antenatal check-up in first trimester (%)
    33: "anc_4visits",            # At least 4 antenatal care visits (%)
    35: "ifa_100days",            # Iron folic acid for 100+ days when pregnant (%)
    42: "institutional_births",   # Institutional births (%)
    49: "full_vaccination",       # Children 12-23 months fully vaccinated (%)
    72: "child_adequate_diet",    # Children 6-23 months receiving adequate diet (%)
    73: "stunting_u5",            # Children under 5 stunted (%) [INVERT]
    76: "underweight_u5",         # Children under 5 underweight (%) [INVERT]
    81: "anaemia_children"        # Children 6-59 months anaemic (%) [INVERT]
}

ALL_INDICATORS_MAP = {**LIVING_STANDARDS_MAP, **PCA_INDICATOR_MAP}

# Negative indicators where lower values = higher development
NEGATIVE_INDICATORS = [
    "child_marriage_women",
    "stunting_u5",
    "underweight_u5",
    "anaemia_children"
]

def normalize_geo_name(text: str) -> str:
    """Standardize Indian state and district strings for reliable fuzzy matching."""
    if pd.isna(text):
        return ""
    text = str(text).lower().strip()
    replacements = {
        "&": "and",
        "nct of delhi": "delhi",
        "andaman and nicobar island": "andaman and nicobar islands",
        "dadra and nagar haveli and daman and diu": "dnh and dd",
        "y.s.r.": "ysr kadapa",
        "sri potti sriramulu nellore": "nellore",
        "pashchim champaran": "west champaran",
        "purba champaran": "east champaran",
        "kaimur (bhabua)": "kaimur",
        "lahul and spiti": "lahaul and spiti"
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    text = re.sub(r"[^a-z0-9\s]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def fuzzy_match_keys(source_keys: pd.Series, target_keys: list, threshold: int = 82) -> pd.DataFrame:
    """Match normalized 'state_district' keys with confidence scores."""
    results = []
    for key in source_keys:
        if key in target_keys:
            results.append((key, 100.0))
        else:
            match = process.extractOne(key, target_keys, scorer=fuzz.WRatio)
            if match is not None:
                matched_str, score, _ = match
                if score >= threshold:
                    results.append((matched_str, score))
                else:
                    results.append((np.nan, score))
            else:
                results.append((np.nan, 0.0))
    return pd.DataFrame(results, columns=["matched_key", "match_score"], index=source_keys.index)

