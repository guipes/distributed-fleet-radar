"""
Data pass — service holder per plant (top 30 of the ranking).

For each plant at the top, records who holds the service/O&M today when
a public source supports it: LTSA with an OEM, O&M by an independent, O&M by the
operator, or partial evidence (upgrade/overhaul contracts). Where the
directed search finds no source, the record is "nao localizado", which is
a valid result: a service contract is rarely public outside
SEC filings, ratings and the provider's own job postings.

Usage: python src/service_holders.py
"""

from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
RESEARCHED_ON = "2026-12-12"

# plant_name -> (holder, holder_type, scope, source, note)
FOUND = {
    "Midland Cogeneration Venture": (
        "GE Vernova (GE International)", "OEM — LTSA",
        "Manutenção maior e peças das 12 turbinas 11NM; operação é autoexecutada pela MCV",
        "https://www.sec.gov/Archives/edgar/data/869905/000095012403000874/k74365exv10w56.txt",
        "Maintenance Services and Parts Agreement com a GE International assinado em 31 dez 2002, registrado na SEC; a Fitch (2018) confirma cobertura de LTSA com a GE até o vencimento final da dívida. Caso central da base: máquina ABB/Alstom, serviço da GE."),
    "Linden Cogen Plant": (
        "NAES Corporation", "Independente — O&M",
        "Operação e manutenção da planta",
        "https://simplify.jobs/p/6f6355df-f98e-4027-9b52-027482898034/Plant-Engineer",
        "Vagas atuais da NAES na Linden Cogeneration Plant (Plant Engineer e Maintenance Manager, nov 2026) identificam a NAES como prestadora de O&M. Histórico: a GE International foi a operadora sob o acordo de O&M de 2000 (filing da SEC). Não confundir com a Linden Generating Station vizinha, da Alpha Generation com O&M da CAMS."),
    "Tait Electric Generating Station": (
        "NAES Corporation", "Independente — O&M",
        "O&M da estação e dos demais sites do Kimura Project",
        "https://recruiting2.ultipro.com/NAE1000NAES/JobBoard/f858dd65-f751-41a6-add7-7b877e9b6076/OpportunityDetail?opportunityId=66d61201-a5c4-4441-958a-c99beaa9a013",
        "Vaga de O&M Technician da NAES para a Tait Generation Station, com reporte ao Plant Manager e suporte aos seis sites do Kimura Project."),
    "West Lorain": (
        "IHI Power Services Corp", "Independente — O&M",
        "O&M da planta desde 2019",
        "https://www.power-technology.com/marketdata/power-plant-profile-west-lorain-gas-fired-power-plant-us/",
        "GlobalData registra a IHI Power Services como contratada de O&M do projeto a partir de 2019."),
    "Georgetown": (
        "AES Indiana", "Operador — O&M próprio",
        "Operação e manutenção da planta",
        "https://www.power-technology.com/marketdata/power-plant-profile-georgetown-gas-turbine-power-plant-us/",
        "GlobalData nomeia a AES Indiana como contratada de O&M; a IMPA (co-dona) declara que a Georgetown Plant é operada e mantida pela Indianapolis Power & Light, hoje AES Indiana."),
    "Colorado Bend Energy Center": (
        "EthosEnergy Group and NAES Corporation", "Independente — O&M",
        "Serviços de operação e manutenção",
        "https://www.power-technology.com/data-insights/power-plant-profile-colorado-bend-energy-center-us/",
        "GlobalData: 'EthosEnergy Group and NAES were contracted to render operations & maintenance services for the project.'"),
    "JM Shafer Generating Station": (
        "TransCanada Turbines; EthosEnergy (escopos parciais)", "Independente — contratos por escopo",
        "Overhaul de hot section (TransCanada Turbines) e upgrade de controles (EthosEnergy); sem LTSA plena localizada",
        "https://tristate.coop/sites/default/files/documents/governance/September%202022%20Minutes-SIGNED.pdf",
        "Ata do conselho da Tri-State aprova contrato de ~US$1,9 mi com a TransCanada Turbines para overhaul do módulo de hot section reserva; a EthosEnergy executou o upgrade dos controles das LM6000 (Woodward). Operação é da própria Tri-State."),
    "Midway Sunset Cogen": (
        "GE Vernova (contratos de upgrade)", "OEM — upgrades",
        "Evolution Compressor (primeira instalação, 2006) e upgrades de combustão DLN1+TE aprovados pela CEC (2021); sem LTSA localizada",
        "https://www.ge.com/news/press-releases/ge-energy-highlight-its-new-evolution-compressor-frame-be-gas-turbines-power-gen",
        "A GE assinou o contrato do primeiro Evolution Compressor para a MSCC e forneceu os sistemas DLN1+TE das três unidades: relação de serviço com o OEM documentada por contratos de upgrade, não por LTSA."),
}

# Partial evidence: there is a documented service contract or relationship, but
# not a current LTSA/O&M holder.
PARTIAL = {
    "Oyster Creek Unit VIII": (
        "PSM (Calpine) — histórico de componente", "Independente — componente",
        "Sistema de combustão de baixa emissão (LEC) instalado numa 7EA em 2003; detentor atual não localizado",
        "https://www.renewableenergyworld.com/power-grid/emissions-system-in-oyster-creek-power-plant-achieves-5-ppm-nox/",
        "A PSM, subsidiária da Calpine e fabricante independente de componentes, instalou seu sistema LEC numa das 7EA da planta. Evidência de mercado de terceiros na planta, sem contrato vigente localizado."),
    "Watson Cogeneration": (
        "Operação integrada ao dono (sem detentor externo localizado)", "Não localizado",
        "Sem LTSA pública localizada; GE executou upgrade de controles Mark IV para Mark VIe (2008)",
        "https://www.nsenergybusiness.com/news/newswatson_cogeneration_receives_controls_upgrade_from_ge_energy/",
        "Apresentação da BP: o pessoal da Watson é cedido pela refinaria de Carson e a operação é integrada ao programa de integridade da refinaria. O único contrato de serviço público localizado é o upgrade de controles com a GE."),
}


def main() -> None:
    top = pd.read_csv(BASE / "output" / "fase2" / "top-plantas-atribuicao.csv")
    rows = []
    for _, r in top.iterrows():
        name = r["plant_name"]
        if name in FOUND:
            holder, htype, scope, src, note = FOUND[name]
            status = "localizado"
        elif name in PARTIAL:
            holder, htype, scope, src, note = PARTIAL[name]
            status = "evidencia parcial"
        else:
            holder, htype, scope, src = None, "Não localizado", None, None
            note = ("Busca dirigida em 12 dez 2026 sem fonte pública que nomeie o "
                    "detentor do serviço desta planta.")
            status = "nao localizado"
        rows.append(dict(plant_id=r["plant_id"], plant_name=name,
                         operator_group=r["operator_group"], service_holder=holder,
                         holder_type=htype, scope=scope, source_url=src, note=note,
                         status=status, researched_on=RESEARCHED_ON))
    out = pd.DataFrame(rows)
    out.to_csv(BASE / "data" / "processed" / "service_holders.csv", index=False)
    found = out[out["status"] == "localizado"]
    partial = out[out["status"] == "evidencia parcial"]
    print(f"Plantas pesquisadas: {len(out)}")
    print(f"Detentor localizado: {len(found)}; evidencia parcial: {len(partial)}")
    for _, r in pd.concat([found, partial]).iterrows():
        print(f"  {r['plant_name']}: {r['service_holder']} ({r['holder_type']})")
    print("Registro: data/processed/service_holders.csv")


if __name__ == "__main__":
    main()
