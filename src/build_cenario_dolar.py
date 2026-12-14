"""
Dollar SCENARIO (2026-12-14) — value of the maintenance events that cross
the milestones of 24,000 EOH (hot gas path inspection) and 48,000 EOH (major
overhaul) in the 3 years following the data year (2025, 2026, 2027).

Method defined by Guilherme: event x crossing year x nameplate MW x
$/kW of the class, low/base/high ranges with a public source per $/kW, retirement
adjustments removed, peakers in a separate scenario with a starts
weight. This is a labelled SCENARIO, not measured data.

Outputs:
  output/fase2/cenario-dolar-projecao.csv  (one row per projected event)
  output/fase2/cenario-dolar-resumo.json   (aggregates for the document)
"""

import csv
import json
import math
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
ENR = BASE / "output" / "fase2" / "unidades-enriquecidas.csv"
ATR = BASE / "output" / "fase2" / "unidades-atribuidas.csv"
OUT_CSV = BASE / "output" / "fase2" / "cenario-dolar-projecao.csv"
OUT_JSON = BASE / "output" / "fase2" / "cenario-dolar-resumo.json"

HGPI_EOH = 24000.0
MAJOR_EOH = 48000.0
WINDOW_YEARS = (2025, 2026, 2027)  # 3 years following the data year (2024)
HORIZON_YEARS = 3.0  # default window; the extension to 2029 uses 5.0 (wrapper)

# ---------------------------------------------------------------------------
# Event costs, in US$/kW of nameplate, ranges (low, base, high).
# Derivation and sources documented in output/fase2/dollar-scenario-2026-12-14.md
#   frame_pesado  HGPI: EPRI 7EA US$750K-1M / 85 MW ref -> 9/10/13
#                 MAJOR: Oxmaint 7FA US$4-8M / 180 MW ref -> 22/33/44 (proxy F->E)
#   aeroderiv.    HGPI: Turbine Trader US$1-3M / 50 MW ref -> 20/40/60
#                 MAJOR: Turbine Trader US$3-8M / 50 MW ref -> 60/100/160
#   indust. leve  HGPI: Mechvox US$100-300K / 15 MW ref -> 7/13/20
#                 MAJOR: Mechvox US$500K-2M / 15 MW ref -> 33/65/130
# ---------------------------------------------------------------------------
COST = {
    "frame_pesado":    {"HGPI": (9, 10, 13),    "MAJOR": (22, 33, 44)},
    "aeroderivativa":  {"HGPI": (20, 40, 60),   "MAJOR": (60, 100, 160)},
    "industrial_leve": {"HGPI": (7, 13, 20),    "MAJOR": (33, 65, 130)},
}
# Size bands without model attribution use the indicated class as PROXY.
BAND_CLASS = {
    "banda_<25": "industrial_leve",
    "banda_25_50": "aeroderivativa",
    "banda_50_75": "aeroderivativa",
    "banda_>=75": "frame_pesado",
}

AERO_KEYS = ("LM", "FT8", "FT4", "RB211", "TRENT", "LMS")
LIGHT_KEYS = ("SGT-", "SGT ", "SOLAR", "CENTAUR", "TAURUS", "MARS", "TITAN")


def classify_model(model: str) -> str:
    m = (model or "").upper()
    if any(k in m for k in AERO_KEYS):
        return "aeroderivativa"
    if "SGT6" in m or "501" in m:
        return "frame_pesado"
    if any(k in m for k in LIGHT_KEYS):
        return "industrial_leve"
    return "frame_pesado"  # 7E/7EA/Frame/MS7001/MS6001/GT11 and other frames


def size_band(mw: float) -> str:
    if mw < 25:
        return "banda_<25"
    if mw < 50:
        return "banda_25_50"
    if mw < 75:
        return "banda_50_75"
    return "banda_>=75"


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def crossing_year(eoh: float, rate: float, milestone: float):
    """Year (2025-2027) in which the unit crosses the milestone, or None."""
    if eoh is None or not rate or rate <= 0 or eoh >= milestone:
        return None
    t = (milestone - eoh) / rate
    if t > HORIZON_YEARS:
        return None
    return 2024 + math.ceil(t - 1e-9)


def main():
    units = list(csv.DictReader(open(ENR, encoding="utf-8")))
    atrib = {}
    for r in csv.DictReader(open(ATR, encoding="utf-8")):
        if r.get("model"):
            atrib[(r["plant_id"], r["generator_id"])] = r["model"]

    # Classification of each unit
    for u in units:
        key = (u["plant_id"], u["generator_id"])
        mw = fnum(u["nameplate_mw"]) or 0.0
        if key in atrib:
            u["_classe"] = classify_model(atrib[key])
            u["_rota"] = "modelo"
            u["_modelo"] = atrib[key]
            u["_custo_classe"] = u["_classe"]
        else:
            band = size_band(mw)
            u["_classe"] = band
            u["_rota"] = "porte"
            u["_modelo"] = ""
            u["_custo_classe"] = BAND_CLASS[band]

    # Units flagged for removal by signal (beyond the EIA year rule)
    def is_johnsonville_retired(u):
        return u["plant_name"] == "Johnsonville" and fnum(u["planned_retirement_year"]) == 2025.0

    def is_newman_pace(u):
        return u["plant_name"] == "Newman" and u["generator_id"] in ("CT1", "CT2")

    rows_out = []
    summary = {
        "base": defaultdict(lambda: {"units": 0, "mw": 0.0, "lo": 0.0, "mid": 0.0, "hi": 0.0}),
        "base_by_class": defaultdict(lambda: {"units": 0, "mw": 0.0, "lo": 0.0, "mid": 0.0, "hi": 0.0}),
        "removals_ret_rule": {"events": 0, "units": set(), "mw": 0.0, "mid": 0.0},
        "unprojectable": {"units": 0, "mw": 0.0, "missing_hours": 0, "zero_hours": 0},
        "past_major": {"units": 0, "mw": 0.0},
        "signal_units": {
            "johnsonville_retired": {"units": 0, "mw": 0.0, "events_in_window": 0},
            "johnsonville_kept": {"units": 0, "mw": 0.0, "events_in_window": 0},
            "newman_pace": {"units": 0, "mw": 0.0, "events_in_window": 0},
        },
        "peaker": {},
        "classification_coverage": defaultdict(int),
        "crossing_units_base": set(),
    }

    def emit(u, cenario, evento, ano, rate_label=""):
        mw = fnum(u["nameplate_mw"]) or 0.0
        lo_c, mid_c, hi_c = COST[u["_custo_classe"]][evento]
        lo, mid, hi = (mw * 1000 * c for c in (lo_c, mid_c, hi_c))
        ret = fnum(u["planned_retirement_year"])
        included, reason = True, ""
        if cenario == "base":
            if is_johnsonville_retired(u):
                included, reason = False, "sinal: Johnsonville, aposentada em 2025 (TVA)"
            elif ret is not None and ret < ano:
                included, reason = False, f"aposentadoria planejada EIA {int(ret)} anterior ao cruzamento"
        rows_out.append({
            "cenario": cenario, "plant_id": u["plant_id"], "generator_id": u["generator_id"],
            "plant_name": u["plant_name"], "state": u["state"], "operator_group": u["operator_group"],
            "classe": u["_classe"], "rota_classificacao": u["_rota"], "modelo": u["_modelo"],
            "evento": evento, "ano_cruzamento": ano, "mw_placa": mw,
            "usd_baixo": round(lo), "usd_base": round(mid), "usd_alto": round(hi),
            "incluido": "sim" if included else "nao", "motivo_exclusao": reason,
        })
        return included, (lo, mid, hi)

    # ---------------- base case (hours only) ----------------
    for u in units:
        hrs = fnum(u["est_hours_per_year"])
        eoh = fnum(u["est_eoh"])
        mw = fnum(u["nameplate_mw"]) or 0.0
        summary["classification_coverage"][u["_rota"]] += 1
        if eoh is not None and eoh >= MAJOR_EOH:
            summary["past_major"]["units"] += 1
            summary["past_major"]["mw"] += mw
        if not hrs:
            summary["unprojectable"]["units"] += 1
            summary["unprojectable"]["mw"] += mw
            if u["est_hours_per_year"] == "":
                summary["unprojectable"]["missing_hours"] += 1
            else:
                summary["unprojectable"]["zero_hours"] += 1
            continue
        for evento, ms in (("HGPI", HGPI_EOH), ("MAJOR", MAJOR_EOH)):
            ano = crossing_year(eoh, hrs, ms)
            if ano is None:
                continue
            inc, (lo, mid, hi) = emit(u, "base", evento, ano)
            # record of the signals (events that would exist in the window)
            if u["plant_name"] == "Johnsonville":
                if is_johnsonville_retired(u):
                    summary["signal_units"]["johnsonville_retired"]["events_in_window"] += 1
                else:
                    summary["signal_units"]["johnsonville_kept"]["events_in_window"] += 1
            if is_newman_pace(u):
                summary["signal_units"]["newman_pace"]["events_in_window"] += 1
            if inc:
                s = summary["base"][(evento, ano)]
                s["units"] += 1; s["mw"] += mw; s["lo"] += lo; s["mid"] += mid; s["hi"] += hi
                sc = summary["base_by_class"][(u["_classe"], evento)]
                sc["units"] += 1; sc["mw"] += mw; sc["lo"] += lo; sc["mid"] += mid; sc["hi"] += hi
                summary["crossing_units_base"].add((u["plant_id"], u["generator_id"]))
            else:
                r = summary["removals_ret_rule"]
                r["events"] += 1; r["units"].add((u["plant_id"], u["generator_id"]))
                r["mw"] += mw; r["mid"] += mid

    # Universe of the signals (units/MW, independent of an event in the window)
    for u in units:
        mw = fnum(u["nameplate_mw"]) or 0.0
        if u["plant_name"] == "Johnsonville":
            k = "johnsonville_retired" if is_johnsonville_retired(u) else (
                "johnsonville_kept" if fnum(u["operating_year"]) == 1975.0 else None)
            if k:
                summary["signal_units"][k]["units"] += 1
                summary["signal_units"][k]["mw"] += mw
        if is_newman_pace(u):
            summary["signal_units"]["newman_pace"]["units"] += 1
            summary["signal_units"]["newman_pace"]["mw"] += mw

    # ---------------- peaker scenario (starts weight) ----------------
    # Coherent sets: (starts/year, EOH per start)
    #   low: 75 x 10 = +750 EOH/year | base: 150 x 20 = +3,000 | high: 300 x 40 = +12,000
    START_SETS = {"peaker_baixo": (75, 10), "peaker_base": (150, 20), "peaker_alto": (300, 40)}
    peakers = [u for u in units if u["peaker_flag"] == "True"]
    summary["peaker_population"] = {
        "units": len(peakers),
        "mw": sum(fnum(u["nameplate_mw"]) or 0.0 for u in peakers),
        "hours_only_events": 0,
    }
    for u in peakers:
        hrs = fnum(u["est_hours_per_year"]); eoh = fnum(u["est_eoh"])
        if not hrs or eoh is None:
            continue
        for ms in (HGPI_EOH, MAJOR_EOH):
            if crossing_year(eoh, hrs, ms):
                summary["peaker_population"]["hours_only_events"] += 1
    for label, (starts, eoh_per_start) in START_SETS.items():
        agg = defaultdict(lambda: {"units": 0, "mw": 0.0, "lo": 0.0, "mid": 0.0, "hi": 0.0})
        removed = {"events": 0, "mid": 0.0}
        for u in peakers:
            hrs = fnum(u["est_hours_per_year"]); eoh = fnum(u["est_eoh"])
            if not hrs or eoh is None:
                continue
            rate = hrs + starts * eoh_per_start
            mw = fnum(u["nameplate_mw"]) or 0.0
            ret = fnum(u["planned_retirement_year"])
            for evento, ms in (("HGPI", HGPI_EOH), ("MAJOR", MAJOR_EOH)):
                ano = crossing_year(eoh, rate, ms)
                if ano is None:
                    continue
                # same removals as the base case
                if ret is not None and ret < ano:
                    lo_c, mid_c, hi_c = COST[u["_custo_classe"]][evento]
                    removed["events"] += 1; removed["mid"] += mw * 1000 * mid_c
                    rows_out.append({
                        "cenario": label, "plant_id": u["plant_id"], "generator_id": u["generator_id"],
                        "plant_name": u["plant_name"], "state": u["state"], "operator_group": u["operator_group"],
                        "classe": u["_classe"], "rota_classificacao": u["_rota"], "modelo": u["_modelo"],
                        "evento": evento, "ano_cruzamento": ano, "mw_placa": mw,
                        "usd_baixo": round(mw * 1000 * lo_c), "usd_base": round(mw * 1000 * mid_c),
                        "usd_alto": round(mw * 1000 * hi_c), "incluido": "nao",
                        "motivo_exclusao": f"aposentadoria planejada EIA {int(ret)} anterior ao cruzamento",
                    })
                    continue
                inc, (lo, mid, hi) = emit(u, label, evento, ano)
                s = agg[(evento, ano)]
                s["units"] += 1; s["mw"] += mw; s["lo"] += lo; s["mid"] += mid; s["hi"] += hi
        summary["peaker"][label] = {
            "starts_per_year": starts, "eoh_per_start": eoh_per_start,
            "by_event_year": {f"{k[0]}|{k[1]}": {kk: (round(vv) if kk != "units" else vv) for kk, vv in v.items()} for k, v in agg.items()},
            "removed_events": removed["events"], "removed_mid": round(removed["mid"]),
        }

    with open(OUT_CSV, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows_out[0].keys()))
        w.writeheader(); w.writerows(rows_out)

    def conv(d):
        out = {}
        for k, v in d.items():
            key = f"{k[0]}|{k[1]}" if isinstance(k, tuple) else k
            out[key] = {kk: (round(vv) if isinstance(vv, float) else vv) for kk, vv in v.items()}
        return out

    summary["base"] = conv(summary["base"])
    summary["base_by_class"] = conv(summary["base_by_class"])
    summary["classification_coverage"] = dict(summary["classification_coverage"])
    summary["removals_ret_rule"]["units"] = len(summary["removals_ret_rule"]["units"])
    summary["removals_ret_rule"]["mw"] = round(summary["removals_ret_rule"]["mw"])
    summary["removals_ret_rule"]["mid"] = round(summary["removals_ret_rule"]["mid"])
    summary["crossing_units_base"] = len(summary["crossing_units_base"])
    summary["past_major"]["mw"] = round(summary["past_major"]["mw"])
    summary["unprojectable"]["mw"] = round(summary["unprojectable"]["mw"])
    summary["peaker_population"]["mw"] = round(summary["peaker_population"]["mw"])
    for k in summary["signal_units"]:
        summary["signal_units"][k]["mw"] = round(summary["signal_units"][k]["mw"])

    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
