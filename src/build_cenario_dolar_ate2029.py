"""
Extension of the dollar SCENARIO to 2029 (2026-12-14).

Same method, same $/kW ranges and same removals as
build_cenario_dolar.py; only the projection horizon changes, from 3 to
5 years after the data year (2024): crossings from 2025 to 2029.
The outputs go to their own files, next to the 2025-2027 originals,
which are not touched.

Usage: python src/build_cenario_dolar_ate2029.py
"""

from pathlib import Path

import build_cenario_dolar as bcd

BASE = Path(__file__).resolve().parent.parent

bcd.HORIZON_YEARS = 5.0
bcd.OUT_CSV = BASE / "output" / "fase2" / "cenario-dolar-projecao-ate2029.csv"
bcd.OUT_JSON = BASE / "output" / "fase2" / "cenario-dolar-resumo-ate2029.json"

if __name__ == "__main__":
    bcd.main()
