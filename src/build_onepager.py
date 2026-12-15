"""
Executive one-pager (PDF, Letter, 1 page) from the v2 reading.
Numbers from the governed base; age x hours crossing in the 24,000
EOH tier (569 stay, 784 leave, 221 enter, 790 in total), per the method
correction of 14 Dec 2026 in docs/service-window.md.
Usage: python src/build_onepager.py
"""

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "output" / "one-pager-executive.pdf"

INK = HexColor("#1b1734")
BLUE = HexColor("#009999")
ORANGE = HexColor("#500a78")
GRAY = HexColor("#7a7390")
LIGHT = HexColor("#f4f1fa")
RULE = HexColor("#e3dcf3")

W, H = LETTER
ML, MR = 15 * mm, 15 * mm
CW = W - ML - MR


def wrap(c, text, font, size, width):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if c.stringWidth(t, font, size) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def para(c, x, y, segments, width, size=8.8, leading=12.0):
    """segments: list of (text, font). Returns the y after the paragraph."""
    tokens = []
    for text, font in segments:
        for w_ in text.split():
            tokens.append((w_, font))
    lines, cur, curw = [], [], 0.0
    for w_, font in tokens:
        ww = c.stringWidth(w_ + " ", font, size)
        if cur and curw + ww > width:
            lines.append(cur)
            cur, curw = [], 0.0
        cur.append((w_, font))
        curw += ww
    if cur:
        lines.append(cur)
    for line in lines:
        cx = x
        for w_, font in line:
            c.setFont(font, size)
            c.drawString(cx, y, w_)
            cx += c.stringWidth(w_ + " ", font, size)
        y -= leading
    return y


def finding(c, x, y, num, title, body, width):
    c.setFillColor(BLUE)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(x, y, num)
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 9.6)
    c.drawString(x + 9 * mm, y + 0.4, title)
    y -= 4.6 * mm
    y = para(c, x + 9 * mm, y, [(body, "Helvetica")], width - 9 * mm,
             size=8.8, leading=11.6)
    return y - 2.2 * mm


def main() -> None:
    c = canvas.Canvas(str(OUT), pagesize=LETTER)
    y = H - 13 * mm

    # Brand bar (dark purple, vivid purple, lilac, green)
    _bar = [(0.55, "#500a78"), (0.20, "#8c41de"), (0.15, "#c8a5ff"), (0.10, "#1db44c")]
    _bx = ML
    for _frac, _hex in _bar:
        c.setFillColor(HexColor(_hex))
        c.rect(_bx, H - 8 * mm, CW * _frac, 1.7 * mm, stroke=0, fill=1)
        _bx += CW * _frac

    # Header
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 20)
    c.drawString(ML, y, "Distributed Fleet Radar")
    c.setFillColor(GRAY)
    c.setFont("Helvetica", 8.2)
    c.drawRightString(W - MR, y + 1.5, "INDEPENDENT PROJECT · DECEMBER 2026")
    y -= 6.2 * mm
    c.setFillColor(HexColor("#3e3a52"))
    c.setFont("Helvetica-Oblique", 9.8)
    c.drawString(ML, y, "The U.S. distributed gas turbine fleet, mapped whole, "
                        "and what it says about the service market")
    y -= 3.4 * mm
    c.setStrokeColor(BLUE)
    c.setLineWidth(1.4)
    c.line(ML, y, W - MR, y)
    y -= 8.5 * mm

    # KPI band
    kpis = [("1,912", "units in operation"), ("775", "plants"), ("97.0 GW", "nameplate capacity"),
            ("512", "operator groups"), ("790 / 533", "units ≥24k / ≥48k est. hours")]
    colw = CW / len(kpis)
    c.setFillColor(LIGHT)
    c.roundRect(ML, y - 9.5 * mm, CW, 13 * mm, 2 * mm, stroke=0, fill=1)
    for i, (v, lab) in enumerate(kpis):
        x = ML + i * colw + 3.5 * mm
        c.setFillColor(INK)
        vs = 11.5
        while c.stringWidth(v, "Helvetica-Bold", vs) > colw - 6 * mm and vs > 8:
            vs -= 0.5
        c.setFont("Helvetica-Bold", vs)
        if i == len(kpis) - 1:
            c.drawRightString(W - MR - 3.5 * mm, y, v)
        else:
            c.drawString(x, y, v)
        c.setFillColor(GRAY)
        c.setFont("Helvetica", 7.2)
        if i == len(kpis) - 1:
            c.drawRightString(W - MR - 3.5 * mm, y - 4.6 * mm, lab.upper())
        else:
            c.drawString(x, y - 4.6 * mm, lab.upper())
    y -= 17 * mm

    # Findings
    y = finding(c, ML, y, "1", "Age lies; hours count",
                "By age alone, 1,353 units (71% of the fleet) would sit in the service decision zone. "
                "Crossed with actual 2024 generation (EIA-923), the hours ruler draws two zones, each "
                "tied to a real maintenance milestone: 790 units (38.1 GW) at or past 24,000 estimated "
                "equivalent hours, the hot-gas-path mark, and 533 (23.6 GW) at or past 48,000, the "
                "major-overhaul mark. Against the first mark, 784 old units leave (median run: 175 hours "
                "a year) and 221 heavy-use young units enter. The age ruler overstates the opportunity "
                "by about 1.7×, and points at the wrong machines.", CW)
    y = finding(c, ML, y, "2", "The opportunity has names and addresses",
                "Weighted by capacity, Midland Cogeneration Venture leads the ranking of the "
                "researched high-hours set (12 units, 1,045 MW, all past the major-overhaul mark), "
                "followed by Duke Energy (18 units, 1,256 MW) and TVA (16 units, 1,088 MW, average "
                "age 49). NRG runs the oldest hot fleet among the large groups, at 47 years. And in "
                "247 units the majority owner is not the operator: the commercial target of a service "
                "decision may be the owner.", CW)
    y = finding(c, ML, y, "3", "The high-hours fleet is mostly competitor fleet",
                "At the top 30 plants, researched one by one with cited sources, 80% of the researched "
                "MW has an attributed manufacturer: 126 units, 9,663 MW of 12,011 MW researched. "
                "Fleetwide the coverage is thinner: 40.0% of the MW at or past the 24,000-hour mark "
                "(211 units, 15,259 MW) and 32.7% past the 48,000-hour mark. Siemens is the minority: 8 units, "
                "710 MW, all inherited Westinghouse W501s (Clark, Newman, Comanche, the first PACE "
                "plant, 1973). The rest is GE Vernova (106 units, 7,908 MW) and ABB, Alstom legacy "
                "(12 units, 1,045 MW). Capturing service on third-party fleet is not a niche in this "
                "market; it is the market.", CW)
    y = finding(c, ML, y, "4", "The contest for service is already on",
                "The current service holder is public at only 8 of the top 30 plants (partial evidence "
                "at 2; not public at 20, recorded as such, never hidden). Where it is public, "
                "independents run third-party plants at scale: NAES at Linden and Tait, IHI at West "
                "Lorain, EthosEnergy and NAES at Colorado Bend. And Midland pairs an ABB machine with "
                "a GE LTSA in place since 2002, confirmed by a rating agency.", CW)
    y = finding(c, ML, y, "5", "Part of the future is already signed",
                "Twelve forward signals are recorded with sources; six are plant-level, covering 42 "
                "units past the 24,000-hour mark (2,978 MW). Johnsonville, #1 under the simple "
                "ranking, was only half retired: TVA retired 6 of its 16 legacy units in 2025 and "
                "decided in November 2025 to keep the other 10 in operation, so the plant is "
                "partially open again. Open windows remain: JM Shafer (replacement proposed in an "
                "open regulatory plan), Clark (retirement in testimony for 2033/34) and Permian Basin "
                "(expansion approved, old units not retired). Another 77 units (3,729 MW) carry a "
                "declared retirement year. The fleet past the first mark concentrates in Texas "
                "(7.7 GW), California (3.6 GW) and Michigan (2.6 GW), which is also the map of where "
                "service capacity needs to be.", CW)

    # What it becomes inside
    c.setStrokeColor(RULE)
    c.setLineWidth(0.7)
    c.line(ML, y + 1.5 * mm, W - MR, y + 1.5 * mm)
    y -= 3.2 * mm
    c.setFillColor(BLUE)
    c.setFont("Helvetica-Bold", 9.6)
    c.drawString(ML, y, "WHAT THIS BECOMES INSIDE THE COMPANY")
    c.setFillColor(INK)
    y -= 4.8 * mm
    y = para(c, ML, y, [
        ("The prototype above was built entirely from public data, as a governed dataset: every field "
         "carries its source, every estimate is labeled, and 13 documented quality controls run over "
         "the base. On top of it sit a signal layer, one-page opportunity briefs per plant and group, "
         "and a question-answering agent that shows its SQL and checks every number in its answers "
         "against the query result. ", "Helvetica"),
        ("Inside, the same pattern runs over the internal installed base (contracts, service history "
         "and fleet configuration) and becomes the master-data and analytics foundation that service "
         "strategy, capture planning and digital transformation all draw from.", "Helvetica-Bold"),
    ], CW, size=8.8, leading=11.6)
    y -= 2.6 * mm

    # Limits
    c.setFillColor(LIGHT)
    c.roundRect(ML, y - 13.5 * mm, CW, 15.5 * mm, 2 * mm, stroke=0, fill=1)
    c.setFillColor(HexColor("#3e3a52"))
    y2 = para(c, ML + 3.5 * mm, y, [
        ("Declared limits. ", "Helvetica-Bold"),
        ("Equivalent hours are an estimate: the 2024 capacity factor projected over each unit's life, "
         "conservative for older units; hours prioritize, they do not promise intervention windows. "
         "They count no starts (no public source publishes them), so peaker wear is understated; and "
         "at 42 units in the zones the capacity factor hit its 100% ceiling, where the hours shown "
         "are an upper bound. 70% of high-hours MW at the top plants remain unattributed, recorded "
         "as “not attributed”, never estimated. Service contracts are rarely public; the dataset "
         "records the absence with the same rigor as the finding.", "Helvetica"),
    ], CW - 7 * mm, size=7.6, leading=10.2)

    # Footer
    c.setFillColor(GRAY)
    c.setFont("Helvetica", 7.8)
    c.drawString(ML, 14 * mm, "Guilherme Maranhão Lopes · Raleigh, NC · "
                              "linkedin.com/in/guilhermemaranhao")
    c.setFont("Helvetica", 7.2)
    c.drawString(ML, 9.8 * mm, "Sources: EIA-860 and EIA-923, year 2024; own enrichment with cited sources")
    c.showPage()
    c.save()
    print("PDF:", OUT)


if __name__ == "__main__":
    main()
