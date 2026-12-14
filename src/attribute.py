"""
Enrichment 3 — manufacturer and model (tranches 1 and 2: top 30 plants;
tranche 3: plants entering the hot gas path tier >= 24,000 EOH).

Applies the attribution reference table (cited public sources, see
data/processed/plant_attribution.csv) over the enriched units and
computes the Siemens fleet vs competitor split in the decision zones
by hours. Only attribution with a source enters; a plant researched without a source
stays recorded as attempted and not attributed.

Mixed plants have a per-unit rule (Newman, Clark, Jackson, Oswald):
the split is checked against the capacity and year of the base's units.

Usage: python src/attribute.py
"""

from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
F2 = BASE / "output" / "fase2"

# plant_name -> (manufacturer, model, confidence, siemens_fleet, source, note)
ATTRIBUTIONS_T1 = {
    "Johnsonville": (
        "GE Vernova", "Frame legado, ciclo simples (classe MS7001B)", "media", False,
        "https://www.turbomachinerymag.com/view/tva-s-grid-transformation-pairs-solar-and-natural-gas-to-phase-out-coal",
        "Fonte descreve 20 turbinas GE de ciclo simples (1.269 MW) operando desde 1975; as 16 unidades em H2/H3 da base são todas de 1975, ~68 MW. Fabricante certo; modelo inferido de capacidade e época."),
    "Midland Cogeneration Venture": (
        "ABB (legado Alstom)", "GT11N / 11NM", "alta", False,
        "https://www.capitalpower.com/media/media_releases/capital-power-and-manulife-investment-management-announce-the-acquisition-of-the-midland-cogeneration-facility-in-the-united-states/",
        "12 turbinas ABB 11N (a nota da Capital Power diz 'GE Type 11 NMC', mas as fontes técnicas e o contrato de manutenção 'MCV 11NM' mostram máquina ABB com serviços historicamente prestados pela GE: caso clássico de serviço em frota de terceiro)."),
    "T H Wharton": (
        "GE Vernova", "MS7001B/E (Frame 7B/E)", "alta", False,
        "https://19january2021snapshot.epa.gov/sites/static/files/2015-05/documents/t.h._wharton.pdf",
        "Documento da EPA nomeia as oito unidades THW31-34/41-44 como GE Frame 7B/E em ciclo combinado."),
    "Beaver": (
        "GE Vernova", "MS7001B (Frame 7B)", "alta", False,
        "https://www.power-technology.com/?p=170993",
        "Seis turbinas GE MS7001B idênticas em arranjo 6x1 (Wikipedia/PGE e GlobalData convergem; apresentação da própria PGE lista '6 x GE 7B')."),
    "Odyssey Energy Altura Cogen, LLC": (
        "GE Vernova", "7E / 7E.03", "alta", False,
        "https://www.power-technology.com/data-insights/power-plant-profile-altura-cogeneration-plant-us/",
        "Cinco 7E de 1985 (84,9 MW) e uma 7E.03 de 1995 (89,9 MW); a soma bate exatamente os 514,4 MW das 6 unidades em H2/H3. CCJ confirma '7E-powered 6x1 cogeneration facility'."),
    "Clark (NVE)": (
        "Siemens Energy (Westinghouse)", "W501B6", "alta", True,
        "https://publicinput.com/Customer/File/Full/cf602b36-7cef-4e9f-ad42-81730f54759b",
        "Escopo: só GT5-GT8 (92,5 MW, 1979-82). A licença de ar do condado lista unidades 5-8 como Westinghouse 501B6; GlobalData registra Siemens W501B6. Westinghouse foi adquirida pela Siemens em 1998: frota própria Siemens. As FT8 (2008) e a GE de 1973 da planta ficam fora do escopo."),
    "Formosa Utility Venture Ltd": (
        "GE Vernova", "7EA (6 un.) e Frame 6 (1 un.)", "alta", False,
        "https://archive.epa.gov/region6/6pd/air/pd-r/ghg/web/pdf/formosa-gas-turbines-final-permit080114.pdf",
        "A licença PSD da EPA descreve as seis GE 7EA existentes; a auditoria NERC registra 6 Frame 7 e 1 Frame 6. As 7 unidades em H2/H3 somam 534,6 MW, compatível com 6x ~85 MW + 1x ~36 MW."),
    "Linden Cogen Plant": (
        "GE Vernova", "7EA (7E.03)", "alta", False,
        "https://www.power-technology.com/data-insights/power-plant-profile-linden-cogeneration-plant-us/",
        "Linden 1-5: cinco GE 7E.03 de 95,2 MW (1992) = 476 MW, exatamente as 5 unidades em H2/H3. A unidade 6 (7FA, 2002) fica fora do conjunto quente."),
    "Watson Cogeneration": (
        "GE Vernova", "7EA", "alta", False,
        "https://www.power-eng.com/gas/turbines/customized-gas-turbine-upgrade-program-boosts-cogen-power-output/",
        "Quatro GE 7EA de 83,5 MW (ISO); artigo da ASME sobre a planta e a Power Engineering convergem."),
    "Newman": (
        "MISTO (ver nota)", "W501 (2 un.) e 7E.03 (2 un.)", "alta", None,
        "https://www.power-technology.com/data-insights/power-plant-profile-newman-combined-cycle-power-plant-us/",
        "Planta mista, atribuição por unidade: CT1/CT2 (85 MW, 1975) são as W501 Westinghouse do bloco PACE (Siemens); 5CT1/5CT2 (86,5 MW, 2009) são GE 7E.03. Aplicado por generator_id no merge abaixo."),
}

NOT_ATTRIBUTED_T1 = {
    "Madison": "Duas buscas sem fonte que nomeie o fabricante (GEM.wiki traz unidades e capacidades, sem OEM).",
    "Permian Basin": "Busca retornou a planta Odessa (outra planta da Vistra); nada confiável sobre Permian Basin. Não confundir as duas.",
    "Sycamore Cogeneration": "Fontes confirmam 4 unidades de 75 MW de 1987, sem nomear fabricante.",
    "PPG Powerhouse C": "Busca retornou a RS Cogen (planta vizinha de 2002, Siemens-Westinghouse 501F), que NÃO é a Powerhouse C de 1977. Atribuir seria erro de planta.",
}

ATTRIBUTIONS_T2 = {
    "Tait Electric Generating Station": (
        "GE Vernova", "7EA (7E.03)", "alta", False,
        "https://www.power-technology.com/data-insights/power-plant-profile-frank-m-tait-gas-fired-power-plant-us/",
        "O conjunto quente (GT3 + GT4-GT7: 84,2 + 4x 94 = 460,2 MW) confere com as unidades da planta. GlobalData nomeia GE 7E.03; a NAES, que opera a planta, descreve as unidades como GE 7EA de 94 MW. Dono mudou após a base 2024: Rockland Capital vendeu a planta à Hull Street Energy (2026)."),
    "West Lorain": (
        "GE Vernova", "7EA", "alta", False,
        "https://dam.assets.ohio.gov/image/upload/epa.ohio.gov/Portals/35/permits/DraftPN/3IB00008.pdf",
        "A licença da Ohio EPA descreve a planta como 5 turbinas GE-7EA dual-fuel (as unidades de 2001 do conjunto quente) e 2 GE-7B a óleo de 1973, fora do recorte por queimarem óleo."),
    "Jackson Generating Station": (
        "GE Vernova", "LM6000 (6 un.) e 7EA (1 un.)", "alta", False,
        "https://www.deq.state.mi.us/aps/downloads/SRN/N6626/N6626_SAR_20210303.pdf",
        "Relatório de inspeção do EGLE de Michigan: seis GE LM6000 com injeção de vapor e uma GE 7EA com DLN, cada uma com HRSG. Divisão por unidade aplicada pela capacidade: a maior unidade quente é a 7EA."),
    "Oyster Creek Unit VIII": (
        "GE Vernova", "Frame 7EA", "alta", False,
        "https://www.renewableenergyworld.com/power-grid/emissions-system-in-oyster-creek-power-plant-achieves-5-ppm-nox/",
        "Release da PSM (2003): três GE Frame 7EA na planta de Oyster Creek da Dow. A Siemens 501F dos documentos TCEQ é da Freeport Energy Center, planta vizinha distinta no mesmo complexo."),
    "JM Shafer Generating Station": (
        "GE Vernova", "LM6000-PA", "alta", False,
        "https://www.controlglobal.com/home/article/11309601/power-energy-management-industry-forum-modernization-without-interruption",
        "Cinco GE LM6000-PA em arranjo 5x2 (artigo técnico do fórum da EthosEnergy e GlobalData convergem); as cinco unidades quentes de 58,5 MW são os geradores LMA-LME do EIA."),
    "Comanche (OK)": (
        "Siemens Energy (Westinghouse)", "W501B", "alta", True,
        "https://applications.deq.ok.gov/permitspublic/storedpermits/4223.pdf",
        "Memorando do DEQ de Oklahoma (Title V): duas Westinghouse W-501B de 1971 alimentando uma turbina a vapor, o arranjo PACE 260; Comanche foi a primeira planta PACE instalada (1973). Frota própria Siemens por herança Westinghouse."),
    "Harry L. Oswald": (
        "GE Vernova", "LM6000 (6 un.) e Frame 7EA (1 un.)", "alta", False,
        "https://19january2021snapshot.epa.gov/sites/static/files/2015-05/documents/harry_l._oswald_generating_station_0.pdf",
        "Carta da EPA sobre o PEMS e a licença da ADEQ: seis GE LM6000 (G1-G6) e uma GE Frame 7EA (G7). Divisão por unidade aplicada pela capacidade: a unidade de 84 MW é a 7EA, as de ~51 MW são LM6000."),
    "Midway Sunset Cogen": (
        "GE Vernova", "Frame 7E", "alta", False,
        "https://www.energy.ca.gov/powerplant/simple-cycle/midway-sunset-cogeneration-project",
        "California Energy Commission e resolução da CPUC: três GE Frame 7E de ~78 MW nominais, operando desde 1989 para EOR no campo Midway-Sunset. Donos: Aera Energy 50% (anfitrião de vapor) e NRG com 50% de interesse econômico (10-K)."),
    "Georgetown": (
        "GE Vernova", "7E.03", "alta", False,
        "https://www.power-technology.com/marketdata/power-plant-profile-georgetown-gas-turbine-power-plant-us/",
        "GlobalData: quatro GE 7E.03 de 85 MW, exatamente as 4 unidades quentes. A O&M é da AES Indiana (ver tabela de serviço)."),
    "Colorado Bend Energy Center": (
        "GE Vernova", "7E.03", "alta", False,
        "https://www.power-technology.com/data-insights/power-plant-profile-colorado-bend-energy-center-us/",
        "GlobalData: quatro GE 7E.03 de 90 MW nos blocos I e II, exatamente as 4 unidades quentes. O&M contratado à EthosEnergy e à NAES (ver tabela de serviço). A TotalEnergies comprou a planta da TexGen em 2023."),
    "Dean": (
        "GE Vernova", "7EA", "alta", False,
        "https://www.deq.state.mi.us/aps/downloads/SRN/B2796/B2796_SAR_20230725.pdf",
        "Relatórios do EGLE confirmam quatro CTGs de 82,4 MW ISO instalados em 2001/2002 na Dean Peakers; a lista de plantas de Michigan nomeia as quatro como GE 7EA de ciclo simples. Nomeplate de ~89,4 MW por unidade na base é consistente com o rating ISO."),
    "Whitehorn": (
        "GE Vernova", "Frame 7E (MS7001E)", "alta", False,
        "https://nwcleanairwa.gov/wp-content/uploads/2025/10/PSE-Whitehorn-AOP-012R4M2.pdf",
        "A licença de operação do ar da NWCAA descreve as unidades 2 e 3 como GE Frame 7, tipo 7101E, de ~1979-81: exatamente as 2 unidades quentes de 84,6 MW."),
    "Greenwood (MO)": (
        "GE Vernova", "MS7001B (modelo 7821B)", "alta", False,
        "https://dnr.mo.gov/sites/dnr/files/vfc/2023/06/main/utilicorp-greenwood-energy-center-095-0139-0001.pdf",
        "A licença do DNR de Missouri lista as quatro unidades da planta como GE modelo 7821B (MS7001B), de 1975-1979. O conjunto quente cobre duas delas; como as quatro são o mesmo modelo, a atribuição vale para qualquer subconjunto."),
}

NOT_ATTRIBUTED_T2 = {
    "ExxonMobil Baytown Refinery": "Busca dirigida sem fonte por unidade. Pista registrada, não evidência: pessoal da ExxonMobil Baytown aparece nos comitês de usuários Frame 5 (refinaria) e Frame 6B (olefins) do LTUG/CCJ, o que não atribui modelo às unidades do conjunto quente.",
    "Freeport Energy": "Nenhuma fonte nomeia o fabricante dos CTs do bloco 4x2 da Olin. A Siemens 501F dos documentos TCEQ pertence à Freeport Energy Center (Dow/Calpine), planta vizinha distinta: a mesma armadilha do complexo de Freeport, registrada pela terceira vez.",
    "ExxonMobil Baytown Turbine": "Busca dirigida sem fonte por unidade. O comitê do Frame 6 Users Group teve co-chair da planta química de Baytown (CCJ), pista que não atribui modelo às unidades desta planta.",
}


ATTRIBUTIONS_T3 = {
    "Yucca": (
        "GE Vernova", "LM6000PC SPRINT", "media", False,
        "https://www.industrialinfo.com/news/article/arizona-public-service-company-completes-construction-of-50-million-expansion-in-yuma--135409",
        "Expansao de 2008 em Yucca descrita como duas GE LM6000PC SPRINT de 48 MW (96 MW); corresponde as GT5/GT6 de 60,5 MW de placa (44-45 MW liquidos de verao), 2008."),
    "Gordon Evans Energy Center": (
        "GE Vernova", "7E.03", "alta", False,
        "https://www.power-technology.com/marketdata/power-plant-profile-gordon-evans-gas-turbine-power-plant-us/",
        "Perfil GlobalData nomeia Unit I e Unit II como GE 7E.03 de 98,3 MW de placa: exatamente GT1/GT2. A terceira unidade da planta (MS7001FA, 178,5 MW) esta fora do escopo."),
    "Paddys Run": (
        "Siemens Energy (Westinghouse)", "W-301G", "alta", True,
        "https://psc.ky.gov/pscecf/2022-00402/rick.lovekamp@lge-ku.com/06092023012829/05-SC_DR3_LGE_KU_Attach_to_Q05_-_Att_2.pdf",
        "A licenca Title V lista a GT12 como Westinghouse W-301G de 29.000 kW instalada em 1968 a gas natural: a unidade 12 da base (32,6 MW de placa, 1968). Frota Siemens por heranca Westinghouse. A GT13 do mesmo documento (V84.3A2) nao foi usada."),
    "Hawthorn": (
        "GE Vernova", "MS7001EA (PG7121)", "alta", False,
        "https://www.efis.psc.mo.gov/Document/Display/308035",
        "Testemunho no Missouri PSC descreve Hawthorn 7 e 8 como duas GE MS7001EA modelo PG7121, ciclo simples a gas, instaladas em 2000, nominais 72 MW: as unidades 7/8 da base (82,2 MW de placa, 2000)."),
    "James River Power Station": (
        "GE Vernova", "PG7111EA", "media", False,
        "https://publicbidsearch.com/bids/jrps-gas-turbine-contract-springfield-mo-1ace5c",
        "O contrato de manutencao da City Utilities cobre duas GE PG7111EA na James River (Unit 1 e Unit 2, com seriais); a Unit 1 corresponde a GT1 em escopo (96,0 MW, 1989)."),
    "Tracy": (
        "GE Vernova", "7EA", "alta", False,
        "https://www.nvenergy.com/about-nvenergy/our-company/power-supply",
        "A NV Energy descreve as duas Clark Mountain Peaking Units, parte do complexo Frank A. Tracy, como GE 7EA de 66 MW bicombustivel; artigo tecnico da CCJ confirma Peaker Units 3 e 4 como GE 7EA instaladas em 1994: as GT3/GT4 da base (85,0 MW de placa, 1994). Os blocos combined-cycle do perfil power-technology (6F.03/7F.04) sao outras unidades e nao foram usados."),
    "Leon Creek": (
        "GE Vernova", "LM6000 SPRINT", "media", False,
        "https://www.industrialinfo.com/news/article.jsp?newsitemID=45482",
        "Projeto peaking de Leon Creek concluido em abril/maio de 2004 descrito como quatro GE LM6000 SPRINT de 45 MW: as CGT1-CGT4 da base (57,4 MW de placa, 46 MW liquidos, 2004)."),
    "Woodsdale": (
        "ABB (legado Alstom)", "GT11N", "media", False,
        "http://askthegrid.com/assets/facilities/woodsdale",
        "Pagina da planta (571,8 MW, 6 unidades de 95,3 MW, EIA 7158) registra, a partir de relatorio da Duke Energy de 2017, a conversao das seis turbinas GT11N de Woodsdale para oleo n. 2 como combustivel secundario. O escopo GT2-GT6 esta contido nessas seis unidades identicas; GT11N e o modelo ABB de legado Alstom."),
    "Redding Power": (
        "Siemens Energy", "SGT-800", "alta", True,
        "https://records.ci.redding.ca.us/Public/DocView.aspx?dbid=0&id=258397&repo=General",
        "Documento oficial da City of Redding ao Conselho: a planta tem duas Siemens SGT-800 (Units 5 e 6), com contrato de servicos Siemens desde 2011; a unidade em escopo e a 6 (42,5 MW, em operacao desde agosto de 2011). Frota propria Siemens."),
    "Almond Power Plant": (
        "GE Vernova", "LM6000PC SPRINT", "media", False,
        "https://www.ccj-online.com/wp-content/uploads/2021/12/25WTUI-March-2015-.pdf",
        "Revista tecnica do setor (WTUI/CCJ) afirma que a Almond da TID tem quatro LM6000 e que a mais antiga e uma LM6000PC Sprint convertida de LM5000 STIG em 2003: a unit 1 em escopo (49,5 MW, 1996). As LM6000PG de 58 MW citadas pela CEC sao da expansao Almond 2 (2012) e nao foram confundidas."),
    "Glenwood Landing": (
        "GE Vernova", "LM6000", "alta", False,
        "https://documents.dps.ny.gov/public/Common/ViewDoc.aspx?DocRefId={D39C476B-9AD0-44CE-8027-0866DC1FCF13}",
        "Peticao ao NY DPS de 2001 para a Glenwood Landing Energy Center preve duas GE LM6000 de ciclo simples operacionais em junho de 2002, e a licenca Title V de NY confirma duas LM6000 identicas: as GT4/GT5 da base (53,0 MW, 2002). A planta vizinha Glenwood (EIA 2514) e outra instalacao e nao foi usada."),
    "Joseph J Seymour Power Project": (
        "GE Vernova", "LM6000", "alta", False,
        "https://extapps.dec.ny.gov/data/dar/afs/permits/261020048200006_r2.pdf",
        "Permit Title V do NYSDEC descreve a instalacao como duas turbinas de ciclo simples GE LM6000: as 2 unidades da base (47,0 MW, 2001)."),
    "Hell Gate": (
        "GE Vernova", "LM6000", "alta", False,
        "https://19january2021snapshot.epa.gov/sites/static/files/2015-06/documents/new_york_power_authority.pdf",
        "Carta da EPA cita Hell Gate (ORISPL 7913) unidades 1 e 2 entre as 11 turbinas identicas GE LM6000 da NYPA, cada uma com gerador de 47 MW e operacao comercial em 2001: as HG01/HG02 da base."),
    "Harlem River Yard": (
        "GE Vernova", "LM6000", "alta", False,
        "https://extapps.dec.ny.gov/data/dar/afs/permits/260070072600003_r3.pdf",
        "Permit do NYSDEC descreve a planta como duas turbinas de ciclo simples GE LM6000: as HR01/HR02 da base (47,0 MW, 2001); a mesma carta da EPA usada para Hell Gate cobre Harlem River Yard (ORISPL 7914)."),
    "Lordsburg Generating": (
        "GE Vernova", "LM6000 Sprint", "alta", False,
        "https://www.env.nm.gov/opf/wp-content/uploads/sites/2/2021/04/AQBP-A-P214-LGS-TVRenewalApplication.pdf",
        "Aplicacao de renovacao Title V do Novo Mexico lista duas GE LM6000 Sprint instaladas em 1/7/2002, nominais 41,1 MW em condicoes medias e ate 44,5 MW: as GT1/GT2 da base (44,0 MW, 2002)."),
    "Power Island": (
        "GE Vernova", "LM6000", "alta", False,
        "https://www.tceq.texas.gov/assets/public/permitting/air/publicnotice/35383sob.pdf",
        "Statement of Basis da TCEQ para a Chocolate Bayou Steam Generating Station descreve duas GE LM6000 identicas de aproximadamente 50 MW cada (total ~100 MW): compativel apenas com GEN2/GEN3 da base (50,0 MW, 2020); a GEN1, de 1985, esta fora do escopo."),
    "Castleton Energy Center": (
        "GE Vernova", "Frame 6B (PG6541B)", "alta", False,
        "https://extapps.dec.ny.gov/data/dar/afs/permits/prr_438440000800006_r3.pdf",
        "Permit Review Report do NYSDEC descreve uma unica turbina GE Frame 6B (modelo PG6541B, ~44,8 MW) com HRSG: a GEN1 da base (47,0 MW, 1992). Materia da Power Engineering que fala em 'seis turbinas' foi descartada como erro."),
    "Kern River Cogeneration": (
        "GE Vernova", "Frame 7EA", "alta", False,
        "https://www.energy.ca.gov/powerplant/simple-cycle/kern-river-cogeneration-facility",
        "Pagina da California Energy Commission descreve a planta de 300 MW como quatro GE Frame 7EA de 75 MW cada: exatamente GTAG/GTBG/GTCG/GTDG da base (75,0 MW, 1985)."),
    "Algonquin Windsor Locks": (
        "Solar Turbines", "Titan 130", "alta", False,
        "https://mc2-dbc4731b-1026-468f-872c-39f0-cd.mcsitecore-deploy.com/-/media/deep/air/permits/titlev/algonquin_windsor_locks/p213-0069tv.pdf?rev=145a7fefa0cc40578471a71654324606&",
        "Title V de Connecticut separa as unidades: a unidade em escopo e a EU-7, uma Solar Titan 130 de 15 MW com construcao em 16/04/2012: a GTG2 da base (15,0 MW, 2012). A GE MS6001(B) citada no mesmo permit e outra unidade mais antiga da planta, fora do escopo."),
    "Eagle Point Power Generation": (
        "GE Vernova", "Frame 7EA", "alta", False,
        "https://www.powermag.com/experience-shows-wet-compression-is-safe-to-use-on-gas-turbines/",
        "Artigo da POWER Magazine descreve a Eagle Point de Westville, NJ, como ciclo combinado de 225 MW com dois geradores a turbina GE Frame 7EA, HRSGs e turbina a vapor de ~50 MW, em operacao desde 1991: as GTG1/GTG2 da base (90,0 MW, 1990)."),
    "Dartmouth Power Associates LP": (
        "GE Vernova", "Frame 6", "media", False,
        "https://documents.dps.ny.gov/public/Common/ViewDoc.aspx?DocRefId=%7B4814F26D-5D9D-499A-9640-8673018E5C8D%7D",
        "Documento regulatorio (curriculo do engenheiro do projeto) descreve Dartmouth Power I como cogeracao de ciclo combinado baseada em uma GE Frame 6 acionando turbina a vapor de ~31 MW: compativel com GEN1 (41,9 MW) e GEN2 a vapor (32,2 MW), ambos de 1992. A GE LM2500 citada em outra fonte e a expansao de 2009 (GEN3), nao a GEN1 em escopo."),
    "MMSD Jones Island Wastewater": (
        "Solar Turbines", "modelo nao nomeado pela fonte", "media", False,
        "https://www.mmsd.com/application/files/3215/6942/8202/Final_Energy_Plan_M03072P01__2015RED.pdf",
        "O Energy Plan oficial do MMSD afirma que em 2013 foram instaladas tres turbinas Solar de 4,6 MW cada em Jones Island: o conjunto SOL1-SOL3 da base (SOL1 em escopo: 4,6 MW, 2013). A fonte nomeia o fabricante, mas nao o modelo, que nao foi inferido."),
    "Vermillion Energy Facility": (
        "GE Vernova", "7E.03", "alta", False,
        "https://www.power-technology.com/marketdata/power-plant-profile-vermillion-gas-fired-power-plant-us/",
        "Perfil GlobalData/power-technology: a GE Power forneceu 8 unidades 7E.03 de 86,5 MW de placa cada: exatamente CT1-CT8 da base (86,5 MW, 2000)."),
    "Worthington Generation LLC": (
        "GE Vernova", "LM6000", "alta", False,
        "http://www.in.gov/iurc/files/42079_081602.html",
        "Release da IURC (regulador de Indiana) descreve a Worthington Generation Station como quatro turbinas GE LM6000 em ciclo simples, em operacao desde ~2000: as 4 unidades da base (60,5 MW de placa). O mesmo release cita uma planta vizinha distinta, em Lawrence County, com GE 7EA, que nao e Worthington."),
    "Darby Power, LLC": (
        "GE Vernova", "7E.03", "alta", False,
        "https://www.power-technology.com/marketdata/power-plant-profile-darby-electric-generating-station-us/",
        "Perfil GlobalData/power-technology da Darby Electric Generating Station indica GE Power como fornecedora, com 6 unidades 7E.03 de 94 MW de placa; GT1-GT4 da base (94 MW, 2001) sao subconjunto dessas 6 unidades."),
    "Ceredo Generating Station": (
        "GE Vernova", "7EA (MS7001EA)", "alta", False,
        "https://www.ogj.com/general-interest/companies/article/17261993/electric-power-news-briefs-june-15",
        "A Oil & Gas Journal registra a entrada em operacao comercial da planta de ~500 MW com seis turbinas GE modelo 7EA em ciclo simples: as unidades 01-06 da base (86,5 MW, 2001)."),
    "Exelon LaPorte Generating Station": (
        "GE Vernova", "PG6581B (Frame 6B)", "alta", False,
        "https://www.renewableenergyworld.com/power-grid/transmission/exelon-generation-brings-plant-on-line-in-la-porte-texas/",
        "Materia de 2001 sobre a planta ExTex/LaPorte da Exelon afirma que as quatro turbinas sao GE PG6581B, com as duas primeiras girando em julho: as GT1-GT4 da base (59 MW de placa, 2001)."),
    "Klamath Expansion Project": (
        "Pratt & Whitney", "FT8 TwinPac", "alta", False,
        "https://www.ccj-online.com/4q-2014/best-practices-klamath/",
        "A CCJ descreve a Klamath Generation Peakers (nome alternativo do Expansion Project) como planta de pico de 100 MW com quatro turbinas, formada por dois Pratt & Whitney FT-8 TwinPacs, distinta da vizinha Klamath Cogeneration de 500 MW no mesmo sitio: compativel com GT1-GT4 da base (29,4 MW de placa, 2002)."),
    "Millcreek Power Generation": (
        "GE Vernova", "LM6000", "alta", False,
        "https://lf-public.deq.utah.gov/WebLink/DocView.aspx?id=547719&dbid=0&repo=Public",
        "Documento da Utah Division of Air Quality (2025) afirma que a Millcreek Generating Station tem duas turbinas GE LM6000 a gas natural, MC-1 e MC-2; a MC2 da base (40 MW, 2010) e exatamente a unidade em escopo."),
    "Hardin County Peaking Facility": (
        "GE Vernova", "Frame 7EA", "media", False,
        "https://blog.gdsassociates.com/employee-spotlight-august-2016",
        "A GDS Associates relata que a ETEC comprou e transferiu quatro GE Frame 7EA de Vicksburg para dois sitios no leste do Texas, Hardin County e San Jacinto County, instalando-as nas duas plantas de 2 unidades: explica HC1-HC2 da base (86,5 MW, vintage original 2001, realocadas ~2010); corroborado pela planta irma San Jacinto, descrita como 2 x GE 7EA com o mesmo equipamento."),
    "Petra Nova Carbon Capture Cogen": (
        "GE Vernova", "7EA", "alta", False,
        "https://www.osti.gov/servlets/purl/1608572",
        "O relatorio final do DOE/OSTI do projeto Petra Nova (W.A. Parish) afirma que a cogen standalone usa um GE 7EA CTG com HRSG, instalado em exercicio separado em 2013: compativel com GT2 da base (82,2 MW, 2013)."),
    "Shell Chemical Appalachia LLC": (
        "GE Vernova", "Frame 6B", "media", False,
        "https://crawler.dep.state.pa.us/RegionalResources/SWRO/SWROPortalFiles/Shell/2-13-26/PA-04-00740D_SPM_Review_Memo.pdf",
        "Memorando da Pennsylvania DEP lista as fontes 101-103 do Shell Polymers Monaca como tres turbinas GE Frame 6B a gas natural, coincidindo em planta e contagem com GTG1-GTG3 da base (2021); a fonte classifica 41,5 MWe por unidade, enquanto o EIA registra 48,4 MW de placa, diferenca de criterio de rating que reduz a confianca para media."),
    "NCSU CCUP Cogeneration Plant": (
        "Solar Turbines", "Taurus 60", "alta", False,
        "https://chptap.ornl.gov/profile/168/NCSU_CHP-Project_Profile.pdf",
        "O perfil do DOE/ORNL da NC State distingue as plantas: a Centennial Campus Utility Plant (CCUP), que entrou com nova CHP em janeiro de 2019, tem uma turbina Solar Taurus 60 de 5,5 MW: a CTG1 da base (5,6 MW, 2019). As Taurus 60 da planta mais antiga de Cates nao foram usadas como evidencia."),
    "Tinker": (
        "Pratt & Whitney", "FT4A-9DE", "alta", False,
        "https://applications.deq.ok.gov/permitspublic/storedpermits/8582.pdf",
        "Memorando de licenca da Oklahoma DEQ afirma que as Tinker Turbines consistem em duas turbinas Pratt & Whitney FT4A-9DE de ciclo simples, Unidades 5A e 5B: exatamente as unidades em escopo (41 MW de placa, 1971, originalmente da planta Mustang). As GE LM6000 citadas no mesmo documento sao as unidades novas substitutas (1A/2A), fora do escopo."),
}

NOT_ATTRIBUTED_T3 = {
    "Sarpy County": "Perfil GlobalData confirma 2 turbinas de 55,4 MW desde 1972, sem nomear fabricante nem modelo na parte publica. Fontes da OPPD atribuem Siemens apenas a Unit 3 (fora do escopo); contrato GE Vernova refere-se so a reforma dos geradores das units 1 e 2, sem modelo de turbina: insuficiente pelo padrao.",
    "Bountiful City": "Fontes encontradas apenas confirmam a unidade 1A (5,2 MW, julho de 2001, turbina a gas) a partir de dados EIA, sem nomear fabricante ou modelo em nenhuma fonte publica localizada.",
    "McCartney": "Nenhuma fonte localizada nomeia o fabricante/modelo das unidades originais de 2002 (MGS1/MSG2, 58,9 MW). Todas as fontes com OEM (GE LM6000VELOX/LM6000 PC SPRINT) referem-se as tres unidades novas CT3-CT5, de 2027, fora do escopo: armadilha registrada.",
    "Brush Generation Facility": "A GT3 (37,0 MW, 1994) e do bloco Brush II, de 70 MW, em operacao desde 1994 e da Alliance Energy, mas nenhuma fonte lida nomeia seu fabricante/modelo. Os testemunhos da Xcel que citam turbinas Siemens-Westinghouse 251AA cobrem apenas Brush 1, 3 e 4, plantas vizinhas no mesmo complexo, nao o bloco Brush II.",
    "Chester Operations": "O PA Bulletin confirma o sistema de cogeracao com duas turbinas a gas de 185 MMBtu/hr cada, compativel com as unidades 6 e 7 (17,3 MW, 2020), mas nao nomeia fabricante nem modelo. A unica mencao a Siemens (Industrial Info) diz apenas que o projeto 'considerava' uma turbina Siemens antes da construcao, o que nao e evidencia do equipamento instalado.",
    "Berry Placerita Cogen": "Resolucao da CPUC confirma a planta Berry de Newhall com duas turbinas de 21,7 MW (Newhall I e II, contratos desde 1990), compativel com GEN1/GEN2 (21,4 MW, 1990), mas nenhuma fonte lida nomeia fabricante ou modelo. Armadilhas registradas: a vizinha AES Placerita (110 MW) e outra planta, a GE Frame 6 da Berry e do campo Midway Sunset, e o artigo SPE de 1983 trata de unidades pequenas Onan/Dresser-Clark de outro projeto e epoca.",
}


def main() -> None:
    units = pd.read_csv(F2 / "unidades-enriquecidas.csv")
    hot = units[units["eoh_zone"].isin(["H2", "H3"])].copy()
    top = pd.read_csv(F2 / "top-plantas-atribuicao.csv")
    name_by_id = dict(zip(top["plant_id"], top["plant_name"]))

    rows = []
    for tranche, atts, nots in ((1, ATTRIBUTIONS_T1, NOT_ATTRIBUTED_T1),
                                (2, ATTRIBUTIONS_T2, NOT_ATTRIBUTED_T2)):
        for pid, pname in name_by_id.items():
            if pname in atts:
                man, model, conf, siemens, src, note = atts[pname]
                rows.append(dict(plant_id=pid, plant_name=pname, manufacturer=man,
                                 model=model, confidence=conf, siemens_fleet=siemens,
                                 source_url=src, note=note, status="atribuida",
                                 tranche=tranche))
            elif pname in nots:
                rows.append(dict(plant_id=pid, plant_name=pname, manufacturer=None,
                                 model=None, confidence=None, siemens_fleet=None,
                                 source_url=None, note=nots[pname],
                                 status="pesquisada, nao atribuida", tranche=tranche))
    # Tranche 3 (14 Dec 2026): plants entering the hot gas path tier
    # (>= 24,000 EOH) without being in the hot set H2/H3. plant_id comes from the
    # enriched base, not from the top-30.
    id_by_name = (units.drop_duplicates("plant_name")
                  .set_index("plant_name")["plant_id"].to_dict())
    for pname, (man, model, conf, siemens, src, note) in ATTRIBUTIONS_T3.items():
        rows.append(dict(plant_id=id_by_name[pname], plant_name=pname,
                         manufacturer=man, model=model, confidence=conf,
                         siemens_fleet=siemens, source_url=src, note=note,
                         status="atribuida", tranche=3))
    for pname, note in NOT_ATTRIBUTED_T3.items():
        rows.append(dict(plant_id=id_by_name[pname], plant_name=pname,
                         manufacturer=None, model=None, confidence=None,
                         siemens_fleet=None, source_url=None, note=note,
                         status="pesquisada, nao atribuida", tranche=3))

    ref = pd.DataFrame(rows)
    ref.to_csv(BASE / "data" / "processed" / "plant_attribution.csv", index=False)

    hot = hot.merge(ref[["plant_id", "manufacturer", "model", "confidence",
                         "siemens_fleet", "status"]], on="plant_id", how="left")

    # Newman: split per unit (PACE Siemens vs GE)
    newman_ge = hot["plant_name"].eq("Newman") & hot["generator_id"].isin(["5CT1", "5CT2"])
    hot.loc[newman_ge, ["manufacturer", "model", "siemens_fleet"]] = [
        "GE Vernova", "7E.03", False]
    newman_sie = hot["plant_name"].eq("Newman") & hot["generator_id"].isin(["CT1", "CT2"])
    hot.loc[newman_sie, ["manufacturer", "model", "siemens_fleet"]] = [
        "Siemens Energy (Westinghouse)", "W501", True]
    # Clark: scope restricted to GT5-GT8
    clark_out = hot["plant_name"].eq("Clark (NVE)") & ~hot["generator_id"].isin(
        ["GT5", "GT6", "GT7", "GT8"])
    hot.loc[clark_out, ["manufacturer", "model", "confidence", "siemens_fleet"]] = [
        None, None, None, None]
    # Jackson and Oswald: the largest hot unit is the 7EA; the others, LM6000
    for plant in ("Jackson Generating Station", "Harry L. Oswald"):
        idx = hot.index[hot["plant_name"] == plant]
        if len(idx):
            biggest = hot.loc[idx, "nameplate_mw"].idxmax()
            hot.loc[idx, "model"] = "LM6000"
            hot.loc[biggest, "model"] = "7EA" if plant.startswith("Jackson") else "Frame 7EA"

    # Tranche 3: scope restricted to the researched units. The tranche 3
    # attribution was made over the units of the 24-32k band; it does NOT
    # extend to the hot units of the same plant (e.g. Yucca GT1-GT3, from
    # 1971-73, are not the 2008 LM6000PC SPRINTs; Power Island's GEN1,
    # from 1985, was explicitly excluded by the source). The only admitted
    # extension: Millcreek MC1, named GE LM6000 by the same Utah DAQ
    # document that attributes MC2, with identical capacity (40 MW).
    t3_plants = set(ATTRIBUTIONS_T3) | set(NOT_ATTRIBUTED_T3)
    keep_t3 = {("Millcreek Power Generation", "MC1")}
    t3_overreach = (hot["plant_name"].isin(t3_plants)
                    & ~hot.apply(lambda r: (r["plant_name"], r["generator_id"]) in keep_t3, axis=1)
                    & hot["status"].notna())
    hot.loc[t3_overreach, ["manufacturer", "model", "confidence",
                           "siemens_fleet", "status"]] = [None, None, None, None, None]

    hot.to_csv(F2 / "unidades-atribuidas.csv", index=False)

    # 24-32k EOH band (tranche 3): units of the hot gas path tier
    # outside the hot set, with the attribution of the reference table
    # applied (includes Greenwood units 3-4, already attributed in tranche 2 with
    # a note that the model holds for the plant's four units).
    band = units[(units["est_eoh"] >= 24000) & (units["est_eoh"] < 32000)].copy()
    band = band.merge(ref[["plant_id", "manufacturer", "model", "confidence",
                           "siemens_fleet", "status"]], on="plant_id", how="left")
    band.to_csv(F2 / "unidades-banda-24k.csv", index=False)
    batt = band[band["status"] == "atribuida"]
    print(f"\nBanda 24-32k: {len(band)} unidades, {band['nameplate_mw'].sum():,.0f} MW; "
          f"atribuidas {len(batt)} unidades, {batt['nameplate_mw'].sum():,.0f} MW")

    def tier_summary(df, label):
        tot_mw = df["nameplate_mw"].sum()
        a = df[df["status"] == "atribuida"]
        print(f"\n== {label}: {len(df)} unidades, {tot_mw:,.0f} MW (placa)")
        print(f"   Cobertura atribuida: {len(a)} unidades, "
              f"{a['nameplate_mw'].sum():,.0f} MW ({a['nameplate_mw'].sum() / tot_mw:.1%})")
        g = a.groupby("manufacturer").agg(units=("generator_id", "count"),
              mw=("nameplate_mw", "sum")).sort_values("mw", ascending=False)
        for man, r in g.iterrows():
            print(f"   {man}: {int(r['units'])} un, {r['mw']:,.0f} MW "
                  f"({r['mw'] / tot_mw:.1%} da faixa)")
        na = df[df["status"] != "atribuida"]
        print(f"   Nao atribuido: {len(na)} un, {na['nameplate_mw'].sum():,.0f} MW "
              f"({na['nameplate_mw'].sum() / tot_mw:.1%} da faixa)")

    tier_summary(hot[hot["est_eoh"] >= 48000], "Faixa overhaul maior (>= 48.000 EOH)")
    tier_summary(pd.concat([hot, band], ignore_index=True),
                 "Faixa secao quente (>= 24.000 EOH)")

    att = hot[hot["status"] == "atribuida"]
    sie = att[att["siemens_fleet"] == True]  # noqa: E712
    comp = att[att["siemens_fleet"] == False]  # noqa: E712
    print(f"Unidades em H2/H3: {len(hot)} ({hot['nameplate_mw'].sum():,.0f} MW)")
    print(f"Atribuidas: {len(att)} unidades, {att['nameplate_mw'].sum():,.0f} MW "
          f"({att['nameplate_mw'].sum() / hot['nameplate_mw'].sum():.0%} dos MW quentes)")
    print(f"  Frota Siemens: {len(sie)} unidades, {sie['nameplate_mw'].sum():,.0f} MW")
    print(f"  Concorrente:   {len(comp)} unidades, {comp['nameplate_mw'].sum():,.0f} MW")
    print("\nPor fabricante:")
    print(att.groupby("manufacturer").agg(units=("generator_id", "count"),
          mw=("nameplate_mw", "sum")).round(0).to_string())
    print("\nTabela de referencia: data/processed/plant_attribution.csv")
    print(f"Unidades atribuidas:  {F2 / 'unidades-atribuidas.csv'}")


if __name__ == "__main__":
    main()
