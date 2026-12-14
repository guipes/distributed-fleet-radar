"""
Enrichment 4 — forward signals (IRPs, regulatory decisions, FIDs, LTSAs).

Record of public signals linked to the plants and groups at the top of the
ranking, each with source and horizon. A signal can RECLASSIFY a
unit: priority by hours says "old and well-run"; the signal can say
"decision already taken" (retirement, contracted replacement), and it is the
signal that rules the commercial reading.

Usage: python src/signals.py
"""

from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
F2 = BASE / "output" / "fase2"

SIGNALS = [
    dict(scope="planta", group="Tennessee Valley Authority", plant="Johnsonville",
         signal_type="aposentadoria parcialmente revertida: 6 aposentadas, 10 mantidas em operacao",
         description="O CT Modernization Study da TVA (2019) recomendou aposentar e substituir as unidades 1-16 de Johnsonville (e 1-20 de Allen). Seis das 16 unidades legadas de 1975 foram aposentadas em 2025 e a substituicao parcial foi instalada no site: 10 pacotes LM6000VELOX da GE Vernova (~500 MW). REVERSAO: em 7 de novembro de 2025 a TVA publicou a Avaliacao Ambiental final e o FONSI decidindo MANTER em operacao as unidades 1-10, antes marcadas para aposentadoria, em resposta ao crescimento de carga na area de servico; as 10 unidades preservam ~650 MW despachaveis e seguem operando como peakers, sem prazo definido (\"until further notice\"). As outras seis unidades seguem em descomissionamento como planejado.",
         horizon="decisao de 7 nov 2025; operacao continuada sem prazo definido",
         source="https://www.tva.com/environment/environmental-stewardship/environmental-reviews/nepa-detail/continued-operation-of-johnsonville-combustion-turbine-units-1-through-10",
         implication="A leitura anterior (\"decisao fechada, sem oportunidade\") NAO vale mais para as 10 unidades mantidas: elas voltam a ser candidatas a servico e extensao de vida, agora com decisao publica de operacao continuada. Fechadas ficam apenas as 6 aposentadas em 2025. A planta se reclassifica de \"decidida\" para \"parcialmente aberta\": 10 unidades legadas em operacao continuada + frota aeroderivativa nova da GE no mesmo site."),
    dict(scope="planta", group="El Paso Electric Co", plant="Newman",
         signal_type="substituicao contratada",
         description="A El Paso Electric selecionou uma Mitsubishi M501GAC de 228 MW (Newman Unit 6) explicitamente para substituir unidades mais antigas e menos eficientes da estacao.",
         horizon="anunciado em 2021, em execucao",
         source="https://www.businesswire.com/news/home/20210119005634/en/El-Paso-Electric-Mitsubishi-Power-Americas-Work-to-Help-Decarbonize-Region-with-New-Gas-Turbine",
         implication="O bloco PACE de 1975 (as duas W501 Siemens) e o alvo natural da substituicao: janela de servico residual curta e definida pelo cronograma da unidade nova."),
    dict(scope="planta", group="NRG Energy", plant="T H Wharton",
         signal_type="nova construcao no mesmo site (proposta)",
         description="A NRG propos construir duas turbinas Siemens SGT6-5000F (455 MW) no complexo T.H. Wharton, no pedido de limitacao fiscal ao distrito escolar; em paralelo, a NRG vendeu 4,9 GW de geracao a gas para a LS Power e compra ativos modernos e flexiveis, reciclando o portfolio para maquinas novas.",
         horizon="proposta ativa; reciclagem de portfolio 2025-2027",
         source="https://assets.comptroller.texas.gov/open-data/jeti/J0007/J0007-nrg-cypress-app.pdf",
         implication="As GE 7B/E dos anos 1970 estao numa trajetoria de substituicao, e o fornecedor da maquina nova no site e a Siemens Energy: a disputa pelo site ja tem um vencedor no new build."),
    dict(scope="planta", group="Berkshire Hathaway Energy", plant="Clark (NVE)",
         signal_type="horizonte de aposentadoria em registro regulatorio",
         description="Testemunho no processo do IRP 2021 da NV Energy (docket 21-06001) lista o bloco de ciclo combinado da Clark (430 MW, 1979-1994) com aposentadoria em 2033/2034, a CT de 1973 em 2030 e as FT8 de 2008 em 2038. Nenhuma data consta no EIA-860.",
         horizon="2033/2034 para o bloco W501B6",
         source="https://www.synapse-energy.com/sites/default/files/21-06001%20and%2021-06002%20-%20Phase%20III%20Direct%20Testimony%20of%20Devi%20Glick_10_6_2021%2021-061.pdf",
         implication="As quatro W501B6 Siemens tem uma pista de ~8 anos: e dentro dela que se decide extensao de vida, modernizacao ou run-to-retire. E a janela comercial real da planta."),
    dict(scope="planta", group="Vistra", plant="Permian Basin",
         signal_type="expansao decidida no site (FID)",
         description="A Vistra tomou a decisao final de investimento (29 set 2025) para construir duas unidades avancadas a gas de 860 MW no site de Permian Basin, triplicando a capacidade do site (325 para 1.185 MW), conclusao ate 2028; soma-se um programa de uprates de 400-500 MW na frota a gas do Texas.",
         horizon="conclusao ate 2028",
         source="https://hub.vistracorp.com/vistra-announces-plans-to-build-new-dispatchable-generation-in-texas/",
         implication="Sem aposentadoria anunciada para as cinco CTs de 1988-90: o site cresce em volta delas. O sinal e de permanencia com investimento, nao de saida."),
    dict(scope="planta", group="Tri-State G & T Assn, Inc", plant="JM Shafer Generating Station",
         signal_type="substituicao das turbinas proposta no plano de recursos",
         description="No seu plano de recursos (ERP) em disputa na PUC do Colorado, a Tri-State propoe substituir as cinco turbinas da JM Shafer, elevando a capacidade da planta de 272 para 281 MW, como parte da saida do carvao e da nova capacidade despachavel do grupo.",
         horizon="plano em avaliacao regulatoria (2025)",
         source="https://pagosadailypost.com/2025/07/02/big-pivots-tri-state-getting-out-of-the-coal-business-part-two/",
         implication="As cinco LM6000-PA de 1994 estao nomeadas num plano publico de substituicao: a decisao sobre a planta esta em curso no regulador, nao e inferencia da base."),
    dict(scope="grupo", group="Berkshire Hathaway Energy", plant="",
         signal_type="aposentadorias de gas programadas (PacifiCorp)",
         description="O IRP da PacifiCorp programa 1.554 MW de aposentadorias de gas ate 2040 (Naughton 3 fim de 2029, Gadsby fim de 2032, Hermiston fim de 2036, Jim Bridger 1-2 fim de 2037) e o grupo Berkshire Hathaway Energy declara aposentar todas as unidades a gas ate 2050.",
         horizon="2029-2050",
         source="https://www.pacificpower.net/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2021_IRP_Update.pdf",
         implication="As unidades PacifiCorp da base tem datas de saida publicas por planta; a leitura de servico precisa descontar o tempo restante de cada uma."),
    dict(scope="grupo", group="Southern Company", plant="",
         signal_type="programa de upgrades em frota existente",
         description="A Southern Power anunciou adicionar ~400 MW por upgrades de turbinas a gas em instalacoes existentes no Alabama e na Georgia, com operacao comercial entre 2029 e 2031.",
         horizon="2029-2031",
         source="https://backpack.exchange/stocks/SO/earnings/transcripts/fy2026-q1",
         implication="Sinal de modernizacao ativa no grupo: parte da frota em zona de decisao tende a ser resolvida por upgrade, nao por aposentadoria."),
    dict(scope="grupo", group="Duke Energy", plant="",
         signal_type="alinhamento de frota com OEM (GE Vernova)",
         description="Duke Energy e GE Vernova anunciaram em 24 abr 2025 um arranjo significativo para turbinas a gas e equipamentos associados, mirando crescimento de carga (data centers, manufatura). Nenhum sinal especifico foi encontrado para a estacao Madison.",
         horizon="2025 em diante",
         source="https://www.gevernova.com/news/media-hub?title=Gas%20Power&page=6",
         implication="Para as plantas Duke da base, o canal de equipamento novo esta alinhado com a GE; qualquer tese de servico precisa nascer desse fato."),
    dict(scope="grupo", group="Evergy", plant="",
         signal_type="programa de nova capacidade despachavel",
         description="Os planos preferidos do IRP da Evergy combinam aposentadorias de carvao com nova capacidade a gas (415 MW CT em 2032, ciclos combinados 2036-2041) e um novo projeto SCGT de 440 MW (Mullin Creek #2). Nenhuma data de aposentadoria foi encontrada para as CTs a gas existentes do recorte.",
         horizon="2030-2041",
         source="https://efis.psc.mo.gov/Document/Display/784951",
         implication="Grupo em modo de expansao despachavel; as CTs existentes nao tem saida programada nas fontes lidas."),
    dict(scope="grupo", group="Arizona Public Service", plant="",
         signal_type="expansao da frota a gas",
         description="A APS contratou sua maior expansao de suprimento: Sundance ganha duas unidades (90 MW), Redhawk ~400 MW adicionais (oito CTs, 2028) e ate 2.000 MW de geracao flexivel a gas estao planejados; a saida anunciada e so de carvao.",
         horizon="2026-2030s",
         source="https://newsroom.aps.com/aps-secures-its-largest-ever-energy-supply-to-reliably-serve-customers/",
         implication="As CTs antigas da APS (anos 1970) seguem sem data de saida: frota retida num grupo em expansao."),
    dict(scope="setor", group="", plant="",
         signal_type="mercado de servico de terceiros ativo",
         description="A EthosEnergy, maior provedor independente, lista especializacao em GE frames 7E/EA e turbinas Westinghouse maduras, e em jul 2025 assumiu a O&M do Rhode Island State Energy Center, planta com duas SGT6-5000F da Siemens. A Siemens Energy fechou o ano fiscal 2024 com pedidos de Gas Services de 16,4 bilhoes de euros (+28%).",
         horizon="2024-2025",
         source="https://www.turbomachinerymag.com/view/ethosenergy-obtains-contract-extension-to-support-gas-compression-packages",
         implication="A disputa pelo servico da frota em zona de decisao nao e so entre OEMs: independentes ja operam inclusive plantas Siemens. Quem detem o servico de cada planta e um campo que a base ainda nao tem."),
]


def main() -> None:
    sig = pd.DataFrame(SIGNALS)
    sig.to_csv(BASE / "data" / "processed" / "forward_signals.csv", index=False)

    units = pd.read_csv(F2 / "unidades-atribuidas.csv")
    hot = units[units["eoh_zone"].isin(["H2", "H3"])]
    plant_signals = sig[sig["scope"] == "planta"]["plant"].tolist()
    covered = hot[hot["plant_name"].isin(plant_signals)]
    print(f"Sinais registrados: {len(sig)} "
          f"({(sig['scope'] == 'planta').sum()} de planta, "
          f"{(sig['scope'] == 'grupo').sum()} de grupo, "
          f"{(sig['scope'] == 'setor').sum()} de setor)")
    print(f"Unidades em H2/H3 sob sinal de planta: {len(covered)} "
          f"({covered['nameplate_mw'].sum():,.0f} MW de {hot['nameplate_mw'].sum():,.0f} MW)")
    print(f"Registro: data/processed/forward_signals.csv")


if __name__ == "__main__":
    main()
