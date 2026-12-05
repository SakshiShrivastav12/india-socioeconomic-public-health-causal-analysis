import re
from importlib import metadata
from packaging.version import Version

IMPORT_NAME_MAP = {
    "scikit-learn": "sklearn",
}

reqs = """
numpy>=2.0.0
pandas>=2.2.0
scipy>=1.13.0
scikit-learn>=1.5.0
statsmodels>=0.14.2
geopandas>=1.0.0
pyogrio>=0.9.0
shapely>=2.0.0
plotly>=5.22.0
matplotlib>=3.9.0
seaborn>=0.13.0
rapidfuzz>=3.9.0
ipykernel>=6.29.0
nbformat>=5.10.0
""".strip().splitlines()

for line in reqs:
    match = re.match(r"^([A-Za-z0-9_-]+)\s*(>=|==|~=|>)\s*(.+)$", line.strip())
    if not match:
        continue
    pkg, op, req_ver = match.groups()
    dist_name = IMPORT_NAME_MAP.get(pkg.lower(), pkg)
    try:
        installed_ver = metadata.version(dist_name)
        satisfied = Version(installed_ver) >= Version(req_ver)
        status = "OK" if satisfied else "OUTDATED"
        print(f"{pkg:<15} | installed: {installed_ver:<10} | req: {op}{req_ver:<8} | {status}")
    except metadata.PackageNotFoundError:
        print(f"{pkg:<15} | installed: {'MISSING':<10} | req: {op}{req_ver:<8} | MISSING")