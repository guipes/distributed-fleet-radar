"""
Streamlit panel of the Distributed Fleet Radar (updated after the enrichments).

Reads the governed base (fleet.duckdb), the enriched units (EIA-923,
retirements, owners), the manufacturer attribution (tranche 1) and the
forward signals record, and shows:

- KPIs of the fleet and of the decision zone by hours (EOH, ESTIMATE)
- Map of the plants
- Age vs hours: how the decision zone changes when use enters the account
- Decision zone by state and group ranking by priority (hours)
- Manufacturer: Siemens fleet vs competitor in the attributed units
- Forward signals by plant, group and sector
- Announced retirements (EIA-860)
- Explorers by group and by plant

Usage: .venv/bin/streamlit run src/panel.py
"""

from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st

BASE = Path(__file__).resolve().parent.parent
F2 = BASE / "output" / "fase2"
PROC = BASE / "data" / "processed"

H_WEIGHT = {"H0": 0, "H1": 1, "H2": 2, "H3": 3}
HOT = ["H2", "H3"]


@st.cache_data
def load_units() -> pd.DataFrame:
    con = duckdb.connect(str(PROC / "fleet.duckdb"), read_only=True)
    coords = con.execute(
        "SELECT plant_id, generator_id, latitude, longitude FROM unit"
    ).fetchdf()
    con.close()
    coords["generator_id"] = coords["generator_id"].astype(str)

    u = pd.read_csv(F2 / "unidades-enriquecidas.csv", dtype={"generator_id": str})
    u = u.merge(coords, on=["plant_id", "generator_id"], how="left")

    att = pd.read_csv(F2 / "unidades-atribuidas.csv", dtype={"generator_id": str})
    att = att[["plant_id", "generator_id", "manufacturer", "model",
               "confidence", "siemens_fleet"]]
    u = u.merge(att, on=["plant_id", "generator_id"], how="left")

    u["priority_h"] = u["eoh_zone"].map(H_WEIGHT).fillna(0) * u["nameplate_mw"]
    u["in_hot"] = u["eoh_zone"].isin(HOT)
    u["in_age_decision"] = u["age_zone"].isin(["Z2", "Z3"])
    return u


@st.cache_data
def load_signals() -> pd.DataFrame:
    return pd.read_csv(PROC / "forward_signals.csv")


@st.cache_data
def load_attribution_ref() -> pd.DataFrame:
    return pd.read_csv(PROC / "plant_attribution.csv")


@st.cache_data
def load_service() -> pd.DataFrame:
    return pd.read_csv(PROC / "service_holders.csv")


units = load_units()
signals = load_signals()
att_ref = load_attribution_ref()
service = load_service()
service_by_plant = {r["plant_name"]: r for _, r in service.iterrows()}
hot = units[units["in_hot"]]
plant_signal = dict(zip(signals.loc[signals["scope"] == "planta", "plant"],
                        signals.loc[signals["scope"] == "planta", "signal_type"]))

st.set_page_config(page_title="Distributed Fleet Radar", layout="wide")
st.title("Distributed Fleet Radar — América do Norte")
st.caption("Fontes: EIA-860 2024 e EIA-923 2024 (geração), atribuição de fabricante "
           "por fontes públicas citadas e registro de sinais futuros. Zonas por horas "
           "são ESTIMATIVA (docs/service-window.md), não previsão por unidade.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Unidades", f"{len(units):,}")
c2.metric("Plantas", f"{units['plant_id'].nunique():,}")
c3.metric("Capacidade", f"{units['nameplate_mw'].sum() / 1000:.1f} GW")
c4.metric("Zona de decisão por horas (H2/H3)",
          f"{len(hot):,} un · {hot['nameplate_mw'].sum() / 1000:.1f} GW")

ret = units.dropna(subset=["planned_retirement_year"])
attributed = hot.dropna(subset=["manufacturer"])
siemens_mw = attributed.loc[attributed["siemens_fleet"] == True, "nameplate_mw"].sum()  # noqa: E712
under_signal = hot[hot["plant_name"].isin(plant_signal)]
d1, d2, d3, d4 = st.columns(4)
d1.metric("Aposentadorias anunciadas", f"{len(ret)} un · {ret['nameplate_mw'].sum():,.0f} MW")
d2.metric("MW quentes com fabricante atribuído",
          f"{attributed['nameplate_mw'].sum():,.0f} MW "
          f"({attributed['nameplate_mw'].sum() / hot['nameplate_mw'].sum():.0%})")
d3.metric("Frota Siemens identificada (quente)", f"{siemens_mw:,.0f} MW")
d4.metric("Unidades quentes sob sinal de planta", f"{len(under_signal)}")

st.subheader("Onde a frota está")
plants = (units.dropna(subset=["latitude", "longitude"])
          .groupby("plant_id")
          .agg(lat=("latitude", "mean"), lon=("longitude", "mean"),
               nameplate_mw=("nameplate_mw", "sum"))
          .reset_index())
st.map(plants, size="nameplate_mw")

st.subheader("Idade vs horas — a zona de decisão muda quando o uso entra na conta")
left, right = st.columns(2)
with left:
    st.markdown("**Por idade (proxy original)**")
    z = (units.groupby("age_zone")
         .agg(unidades=("generator_id", "count"), mw=("nameplate_mw", "sum"))
         .round(0).reset_index())
    st.dataframe(z, width="stretch", hide_index=True)
with right:
    st.markdown("**Por horas estimadas, EOH (EIA-923)**")
    h = (units.groupby("eoh_zone")
         .agg(unidades=("generator_id", "count"), mw=("nameplate_mw", "sum"))
         .round(0).reset_index())
    st.dataframe(h, width="stretch", hide_index=True)
leave = units[units["in_age_decision"] & ~units["in_hot"]]
enter = units[~units["in_age_decision"] & units["in_hot"]]
st.caption(f"{len(leave)} unidades são velhas no papel mas leves em horas (peakers) e saem da "
           f"zona; {len(enter)} são novas no papel mas pesadas em horas (cogeração e regime "
           f"intermediário) e entram. A leitura por idade superestimava a frota em decisão.")

st.subheader("Zona de decisão por horas — estados e grupos")
left, right = st.columns(2)
with left:
    st.markdown("**Por estado (top 15)**")
    by_state = (hot.groupby("state")
                .agg(unidades=("generator_id", "count"), mw=("nameplate_mw", "sum"))
                .sort_values("mw", ascending=False).head(15).round(0).reset_index())
    st.dataframe(by_state, width="stretch", hide_index=True)
with right:
    st.markdown("**Grupos por prioridade (peso da zona × MW)**")
    by_group = (hot.groupby("operator_group")
                .agg(unidades=("generator_id", "count"), mw=("nameplate_mw", "sum"),
                     idade_media=("age_years", "mean"), score=("priority_h", "sum"))
                .sort_values("score", ascending=False).head(20).round(1).reset_index())
    st.dataframe(by_group, width="stretch", hide_index=True)

st.subheader("Fabricante — tranches 1 e 2 (top 30 plantas do ranking)")
man = (attributed.groupby("manufacturer")
       .agg(unidades=("generator_id", "count"), mw=("nameplate_mw", "sum"))
       .sort_values("mw", ascending=False).round(0).reset_index())
st.dataframe(man, width="stretch", hide_index=True)
st.caption("Atribuição só com fonte pública citada (data/processed/plant_attribution.csv). "
           "Cobertura parcial é deliberada: planta pesquisada sem fonte fica não atribuída.")
not_att = att_ref[att_ref["status"] == "pesquisada, nao atribuida"]
if len(not_att):
    with st.expander(f"Pesquisadas e não atribuídas ({len(not_att)}) — motivos"):
        for _, r in not_att.iterrows():
            st.markdown(f"**{r['plant_name']}** — {r['note']}")

st.subheader("Sinais futuros — a camada que reclassifica")
st.dataframe(signals[["scope", "group", "plant", "signal_type", "horizon"]],
             width="stretch", hide_index=True)
labels = [f"{r['scope']} · {r['plant'] or r['group']} · {r['signal_type']}"
          for _, r in signals.iterrows()]
choice = st.selectbox("Ler um sinal", labels)
row = signals.iloc[labels.index(choice)]
st.markdown(f"**O que é:** {row['description']}")
st.markdown(f"**Implicação:** {row['implication']}")
st.markdown(f"Fonte: {row['source']}")

st.subheader("Aposentadorias anunciadas no EIA-860")
by_year = (ret.groupby("planned_retirement_year")
           .agg(unidades=("generator_id", "count"), mw=("nameplate_mw", "sum"))
           .round(0).reset_index())
st.dataframe(by_year, width="stretch", hide_index=True)

st.subheader("Explorar por grupo")
group = st.selectbox("Grupo", sorted(units["operator_group"].unique()))
sub = units[units["operator_group"] == group].sort_values("priority_h", ascending=False)
st.dataframe(
    sub[["plant_name", "state", "generator_id", "nameplate_mw", "operating_year",
         "age_years", "capacity_factor_2024", "est_eoh", "eoh_zone", "age_zone",
         "majority_owner", "manufacturer", "planned_retirement_year"]],
    width="stretch", hide_index=True)

st.subheader("Explorar por planta")
plant_order = (hot.groupby("plant_name")["priority_h"].sum()
               .sort_values(ascending=False).index.tolist())
all_plants = sorted(units["plant_name"].unique())
plant = st.selectbox("Planta", plant_order + [p for p in all_plants if p not in plant_order])
psub = units[units["plant_name"] == plant].sort_values("priority_h", ascending=False)
ref = att_ref[att_ref["plant_name"] == plant]
if len(ref):
    r = ref.iloc[0]
    if r["status"] == "atribuida":
        st.markdown(f"**Fabricante:** {r['manufacturer']} — {r['model']} "
                    f"(confiança {r['confidence']}). {r['note']}")
    else:
        st.markdown(f"**Fabricante:** pesquisada, não atribuída. {r['note']}")
if plant in plant_signal:
    srow = signals[(signals["scope"] == "planta") & (signals["plant"] == plant)].iloc[0]
    st.markdown(f"**Sinal:** {srow['signal_type']} — {srow['implication']}")
if plant in service_by_plant:
    s = service_by_plant[plant]
    if s["status"] in ("localizado", "evidencia parcial"):
        st.markdown(f"**Serviço hoje:** {s['service_holder']} ({s['holder_type']}). {s['note']}")
    else:
        st.markdown("**Serviço hoje:** detentor não localizado em fonte pública.")
st.dataframe(
    psub[["generator_id", "operator_group", "nameplate_mw", "operating_year",
          "age_years", "capacity_factor_2024", "est_eoh", "eoh_zone",
          "majority_owner", "manufacturer", "model", "planned_retirement_year"]],
    width="stretch", hide_index=True)
