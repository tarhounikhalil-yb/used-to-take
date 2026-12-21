#!/usr/bin/env python3
"""used-to-take card generator.

Renders one shareable SVG card (1080 x 1350) for a logged deliverable.
Standard library only. Example:

  python3 card.py --log --deliverable "Landing page with signup form" \
      --category landing-page --tier standard --low 16 --high 40 --session-min 70

Give it the baseline range and the session time. It works out the review
allowance, the hours saved, the fun unit and the running total, appends one
line to the log, writes the card, and prints a short summary with the path.
"""
import argparse
import datetime
import json
import math
import os
import re
from xml.sax.saxutils import escape

PAPER, INK, PANEL, LAND = "#F3EEE3", "#13151A", "#13151A", "#2A303C"
LINE, ACCENT, MUTED, RULE, PALE = "#4A5262", "#FF5B24", "#8A8578", "#D9D2C3", "#E9E4D8"
SANS = "'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

# Simplified North Atlantic outline (Natural Earth 1:110m, public domain) and
# the Madrid - New York great-circle arc, pre-projected to a 920 x 520 panel.
MAP = {"land": "M305,520L305,520L307,518L307,515L311,514L312,514L312,520L312,520L310,520L305,520ZM279,460L277,462L272,462L268,463L267,459L268,458L274,458L278,459ZM199,463L197,464L193,463L189,460L190,459L193,458L194,458L199,459L203,461L204,463ZM229,448L236,449L236,448L242,448L246,450L248,450L249,452L253,452L253,455L256,455L260,458L257,461L254,459L250,459L248,459L247,460L244,461L243,459L241,460L238,465L236,464L236,462L231,461L228,461L223,460L220,462L216,460L217,457L223,458L229,459L231,457L228,454L228,451L224,450L225,448ZM179,426L182,429L189,428L191,430L197,435L202,438L204,438L208,439L208,442L213,442L218,445L217,447L213,448L208,448L203,447L193,448L198,444L195,442L190,442L188,439L186,435L182,435L175,433L173,432L164,431L162,429L164,427L157,427L152,431L149,431L148,433L145,433L142,433L145,430L147,428L150,426L154,424L159,424L161,423L167,423L173,424ZM194,418L193,419L191,414L188,412L190,407L192,407L194,414ZM192,396L185,398L184,395L187,394L192,394ZM198,396L197,402L196,401L196,397L193,394L193,393ZM920,327L918,328L918,326L909,325L911,321L911,321L915,324L920,323L920,327ZM853,298L850,305L851,308L850,313L845,309L841,309L831,304L832,299L840,300L848,299ZM808,271L812,278L811,290L808,289L805,292L803,290L802,279L801,273L805,274ZM811,262L808,269L805,267L804,261L805,258L810,254ZM293,219L298,220L304,220L301,224L298,224L289,220L287,217L290,214ZM306,192L302,192L293,188L286,183L289,182L298,185L305,190ZM346,174L341,184L346,180L351,183L348,186L354,189L358,187L365,190L362,198L367,196L368,202L370,208L368,217L364,218L360,216L361,207L359,206L351,215L347,215L352,210L345,207L337,208L324,208L323,204L327,201L324,198L330,191L337,174L342,167L348,164L351,164L350,167ZM695,156L682,163L672,161L678,149L675,137L684,128L689,122L695,121L703,129L699,137L700,146ZM833,116L829,126L821,119L820,114L831,110ZM722,77L714,91L721,89L729,89L727,100L721,111L728,112L735,128L740,130L744,144L746,149L755,151L754,158L751,162L753,167L747,173L738,173L725,176L722,174L717,179L711,178L706,182L702,180L713,168L719,166L708,164L706,159L713,156L709,150L711,142L721,143L722,136L717,128L709,126L707,123L710,117L707,114L704,120L703,108L700,101L702,88L708,77L713,78ZM182,26L179,34L176,33L174,28L175,27L177,23L180,23ZM163,18L155,26L150,26L149,22L154,14L164,15ZM175,0L176,2L170,7L159,3L157,0L175,0ZM151,0L148,4L138,12L135,3L126,5L129,0L151,0ZM622,0L617,2L611,5L602,3L590,0L622,0ZM641,520L640,519L639,516L638,514L636,513L632,510L629,510L628,507L628,506L626,505L625,503L624,498L625,495L622,489L618,486L621,485L625,480L627,476L626,472L628,468L629,461L628,454L627,450L628,446L626,443L622,440L623,436L623,433L626,431L628,427L628,424L630,419L634,414L636,413L638,408L638,404L641,399L646,396L650,388L654,385L660,384L666,378L669,376L675,369L674,359L676,352L677,348L682,342L689,338L694,335L699,326L701,320L706,320L711,324L717,323L725,325L728,325L735,321L742,319L747,316L753,313L765,311L777,311L781,312L787,308L795,308L798,310L803,310L810,306L815,307L815,312L821,309L822,310L818,315L818,319L820,321L820,328L815,333L816,337L820,337L822,342L824,343L833,346L836,345L842,346L851,350L854,358L861,359L871,363L878,367L882,365L885,361L883,354L886,350L891,346L896,345L905,347L908,351L910,351L912,352L919,353L920,354L920,520ZM920,274L919,273L911,276L916,281L912,283L908,283L905,278L903,280L905,285L908,290L906,292L910,296L913,299L913,304L907,301L909,306L904,307L907,315L902,315L896,311L894,304L893,298L890,294L886,288L886,286L884,285L884,283L880,280L880,276L880,269L881,266L880,265L879,264L877,261L874,259L867,255L863,252L856,249L850,242L852,241L849,237L849,233L844,232L842,236L840,233L840,229L840,229L842,228L836,227L830,230L831,235L830,238L832,243L839,248L842,256L850,264L856,264L858,266L856,268L862,271L867,274L873,279L874,281L873,284L869,280L862,278L859,284L865,288L864,292L861,293L857,301L854,301L854,299L856,294L857,292L854,286L852,282L849,281L847,277L843,275L840,271L834,271L829,266L822,260L817,255L815,245L812,244L806,241L803,242L799,246L796,247L789,253L775,250L765,253L764,259L765,265L758,271L749,273L748,276L744,281L741,289L744,294L740,298L738,304L733,305L728,312L719,312L712,312L708,315L705,319L702,318L699,315L697,310L690,309L687,311L684,310L680,311L681,304L681,298L677,297L676,294L676,288L679,285L680,281L681,275L681,271L679,268L679,265L679,258L677,254L687,247L695,248L705,248L712,250L718,250L730,250L733,244L735,224L727,213L722,208L711,204L711,196L720,194L732,197L729,184L736,189L753,180L755,171L761,169L767,167L770,164L776,147L786,142L792,142L793,139L799,139L801,141L805,136L804,131L803,124L801,117L800,104L802,101L804,97L810,96L812,92L818,89L818,95L816,100L816,103L820,105L819,110L816,109L811,118L813,124L813,129L821,131L820,136L828,133L832,130L840,135L843,139L848,135L859,130L868,125L875,128L875,131L882,131L884,125L894,121L892,111L892,101L896,93L902,88L908,98L914,98L915,88L916,80L913,82L909,77L908,69L917,65L920,65L920,274ZM920,55L916,57L905,60L901,52L894,47L896,33L892,19L895,10L902,0L902,0L920,0ZM886,0L883,3L869,17L864,38L869,49L876,56L870,72L862,75L859,98L855,110L847,109L843,119L835,119L832,107L827,93L821,74L816,65L802,81L793,84L783,77L781,62L778,29L785,19L804,6L809,0L886,0ZM104,0L101,3L101,14L92,16L84,28L76,45L73,56L73,72L83,75L87,87L90,97L100,95L113,100L120,105L125,111L134,115L141,120L153,121L161,122L160,132L162,144L167,158L178,168L183,165L187,153L183,134L178,128L189,122L197,113L201,104L201,96L196,84L187,74L196,60L193,47L190,24L195,20L207,24L215,26L221,22L227,27L236,36L238,41L251,42L250,54L253,72L259,74L264,82L275,75L281,59L286,53L292,65L301,83L309,99L306,107L315,114L322,121L333,124L337,128L340,138L346,140L348,145L349,158L344,162L339,166L327,170L318,179L306,181L291,179L281,179L273,179L267,187L258,192L248,206L240,216L246,214L257,200L272,191L283,190L289,195L282,203L285,214L287,222L296,227L308,225L315,214L315,221L320,225L311,232L295,238L288,242L281,249L275,248L275,240L287,231L276,232L268,233L269,236L262,241L254,244L247,247L243,254L242,255L242,260L244,265L247,266L246,262L249,264L248,267L243,269L240,268L235,270L231,270L227,271L221,274L232,272L234,274L224,276L220,276L220,275L218,278L220,278L218,285L213,292L212,290L211,289L209,287L210,292L212,293L212,297L210,300L206,308L205,307L207,301L204,298L203,290L201,294L203,300L198,298L203,301L203,310L205,310L206,313L207,322L203,329L195,331L191,336L187,337L184,340L183,343L175,348L171,352L167,357L166,363L168,369L170,376L173,381L173,385L177,394L176,399L176,402L174,407L172,408L169,407L168,404L165,402L161,395L158,389L157,386L158,381L156,376L151,369L148,368L141,372L140,371L136,368L132,366L124,367L117,366L112,366L109,367L110,370L110,373L112,375L110,376L108,375L105,376L100,376L95,372L88,373L83,371L79,371L73,373L67,379L59,383L56,386L54,390L54,396L54,399L56,402L56,402L56,402L53,409L52,414L51,425L50,429L52,433L54,436L55,442L60,448L62,452L64,456L72,458L75,461L81,459L86,458L92,457L96,456L101,453L102,448L103,442L104,440L109,438L116,436L123,436L127,435L129,437L128,441L125,445L123,450L124,451L123,454L121,460L120,458L118,458L118,459L120,460L119,462L118,465L119,466L118,469L119,469L118,473L116,475L115,475L114,478L116,479L117,478L119,479L119,479L121,478L123,478L124,478L125,478L128,479L131,479L134,478L134,477L137,477L138,478L140,478L142,477L145,478L146,478L148,479L150,481L153,482L155,484L154,485L154,487L154,489L153,492L152,495L152,498L152,500L152,503L151,504L151,507L151,509L150,511L150,513L151,514L153,518L155,520L142,520L142,520L142,520L142,520L136,520L136,520L136,520L136,517L137,515L135,514L137,513L134,510L131,507L129,505L126,503L123,499L123,498L125,499L125,499L124,497L122,496L121,498L117,498L114,497L111,496L107,495L105,493L102,492L97,492L94,491L90,488L82,480L79,477L73,475L69,476L63,479L60,479L55,478L49,476L43,473L38,472L30,468L24,465L22,463L18,462L11,460L8,457L0,452L0,452L0,0ZM208,520L209,516L213,513L217,513L218,511L224,512L229,508L232,506L235,503L238,503L240,505L238,508L238,509L234,510L236,514L236,517L234,520L208,520ZM239,520L238,519L238,514L247,511L246,507L248,505L251,510L256,510L260,514L260,517L267,517L274,516L278,519L284,520L288,518L288,516L297,515L305,515L299,517L301,520L239,520ZM283,0L285,7L283,18L274,14L256,1L266,15L274,24L275,29L256,23L240,14L232,7L234,2L231,0L283,0ZM453,0L452,6L440,18L443,30L440,42L436,56L426,57L416,45L402,45L395,37L390,23L378,3L377,0L453,0Z", "arc": "M717,278L706,273L695,269L683,264L672,259L660,255L648,251L636,247L624,244L612,240L599,237L586,234L574,231L561,229L548,227L535,225L522,224L509,223L495,222L482,221L469,221L455,221L442,221L429,222L416,223L403,224L389,226L376,228L364,230L351,233L338,235L325,238L313,242L301,245L289,249L277,253L265,257L253,261L242,266L230,271L219,276", "mad": [717, 278], "nyc": [219, 276], "mid": [469, 221]}

# id: (hours, renderer, phrase, caption)
UNITS = {
    "sitcom": (0.37, "screen", "{n} sitcom episodes", "22 min each"),
    "football": (2, "pitch", "{n} football matches", "90 minutes + half-time"),
    "marathon": (4.5, "track", "{n} marathons", "42.195 km · 4.5 h at an average pace"),
    "workday": (8, "day", "{n} working days", "8 h each"),
    "sleep": (8, "night", "{n} full nights of sleep", "8 h each"),
    "madrid-new-york": (8.5, "flight", "Madrid → New York, {n} times", "5,770 km · 8.5 h each way"),
    "lotr": (11.4, "screen", "the extended Lord of the Rings trilogy, {n} times", "11 h 24 min each"),
    "workweek": (40, "week", "{n} working weeks", "40 h each"),
    "moon": (76, "moon", "{n} trips to the Moon", "384,400 km · 76 h, Apollo-style"),
    "workmonth": (168, "month", "{n} working months", "168 h each"),
}


def num(x):
    """One decimal at most, no trailing .0."""
    if x >= 10:
        return str(int(round(x)))
    s = f"{x:.1f}"
    return s[:-2] if s.endswith(".0") else s


def pick_unit(saved, recent=()):
    """Largest unit that gives a count between 1 and 20, skipping recently used ones."""
    by_size = sorted(UNITS, key=lambda u: UNITS[u][0], reverse=True)
    for lo in (1, 0.5):
        for skip in (recent, ()):
            for uid in by_size:
                if uid not in skip and lo <= saved / UNITS[uid][0] <= 20:
                    return uid
    return "workmonth" if saved > 168 else "sitcom"


def text(x, y, s, size, fill=INK, font=SANS, weight="400", anchor="start", spacing=0):
    sp = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{sp}>{escape(s)}</text>')


# ---------- illustrations, each drawn in a 920 x 520 panel ----------

def art_flight(count):
    mx, my = MAP["mad"]
    nx, ny = MAP["nyc"]
    px, py = MAP["mid"]
    out = [f'<path d="{MAP["land"]}" fill="{LAND}"/>']
    out.append(f'<path d="{MAP["arc"]}" fill="none" stroke="{ACCENT}" stroke-width="4" '
               f'stroke-linecap="round" stroke-dasharray="1 11"/>')
    for (x, y, label, anchor, dx) in ((mx, my, "MAD", "start", 18), (nx, ny, "NYC", "end", -18)):
        out.append(f'<circle cx="{x}" cy="{y}" r="9" fill="{PANEL}" stroke="{ACCENT}" stroke-width="4"/>')
        out.append(text(x + dx, y + 36, label, 24, PAPER, MONO, "700", anchor, 2))
    out.append(f'<g transform="translate({px},{py}) rotate(-90)">'
               f'<path d="M0,-20 L5,-6 L22,4 L22,9 L5,4 L4,15 L9,19 L9,22 L0,20 L-9,22 L-9,19 '
               f'L-4,15 L-5,4 L-22,9 L-22,4 L-5,-6 Z" fill="{PAPER}"/></g>')
    return "".join(out)


def art_track(count):
    out = []
    cx, cy, w, h = 460, 245, 660, 300
    for i in range(5):
        inset = i * 24
        rw, rh = w - 2 * inset, h - 2 * inset
        out.append(f'<rect x="{cx - rw / 2}" y="{cy - rh / 2}" width="{rw}" height="{rh}" rx="{rh / 2}" '
                   f'fill="{"#1B1F28" if i == 0 else "none"}" stroke="{LINE}" stroke-width="2"/>')
    inset = 36
    rw, rh = w - 2 * inset, h - 2 * inset
    per = 2 * (rw - rh) + math.pi * rh
    out.append(f'<rect x="{cx - rw / 2}" y="{cy - rh / 2}" width="{rw}" height="{rh}" rx="{rh / 2}" fill="none" '
               f'stroke="{ACCENT}" stroke-width="7" stroke-linecap="round" '
               f'stroke-dasharray="{per * 0.72:.0f} {per:.0f}"/>')
    inner = h - 8 * 24
    out.append(f'<rect x="{cx - (w - 192) / 2}" y="{cy - inner / 2}" width="{w - 192}" height="{inner}" '
               f'rx="{inner / 2}" fill="{LAND}"/>')
    out.append(f'<line x1="{cx}" y1="{cy + inner / 2}" x2="{cx}" y2="{cy + h / 2}" stroke="{PAPER}" stroke-width="4"/>')
    out.append(text(cx, cy + 9, "42.195 KM", 26, PAPER, MONO, "700", "middle", 3))
    return "".join(out)


def art_pitch(count):
    x, y, w, h = 130, 60, 660, 370
    s = f'fill="none" stroke="{LINE}" stroke-width="3"'
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#1B1F28" stroke="{LINE}" stroke-width="3"/>']
    out.append(f'<line x1="{x + w / 2}" y1="{y}" x2="{x + w / 2}" y2="{y + h}" stroke="{LINE}" stroke-width="3"/>')
    out.append(f'<circle cx="{x + w / 2}" cy="{y + h / 2}" r="58" {s}/>')
    for side in (0, 1):
        bx = x if side == 0 else x + w - 104
        sx = x if side == 0 else x + w - 38
        out.append(f'<rect x="{bx}" y="{y + h / 2 - 105}" width="104" height="210" {s}/>')
        out.append(f'<rect x="{sx}" y="{y + h / 2 - 48}" width="38" height="96" {s}/>')
    out.append(f'<circle cx="{x + w / 2}" cy="{y + h / 2}" r="11" fill="{ACCENT}"/>')
    return "".join(out)


def art_moon(count):
    out = []
    for (sx, sy, r) in ((90, 70, 2), (250, 130, 1.5), (380, 50, 2), (520, 210, 1.5), (640, 60, 2),
                        (860, 300, 2), (700, 380, 1.5), (330, 300, 1.5), (560, 400, 2), (460, 150, 1.5)):
        out.append(f'<circle cx="{sx}" cy="{sy}" r="{r}" fill="{LINE}"/>')
    out.append(f'<path d="M190,330 Q430,40 742,150" fill="none" stroke="{ACCENT}" stroke-width="4" '
               f'stroke-linecap="round" stroke-dasharray="1 11"/>')
    out.append(f'<circle cx="140" cy="360" r="78" fill="{LAND}" stroke="{LINE}" stroke-width="3"/>')
    out.append(f'<path d="M92,330 q30,-26 58,-6 q14,22 -8,38 q-30,10 -50,-32 Z M150,392 q26,-12 44,6 q-8,24 -34,22 Z" fill="{LINE}"/>')
    out.append(f'<circle cx="780" cy="150" r="38" fill="{PALE}"/>')
    out.append(f'<circle cx="768" cy="140" r="8" fill="{RULE}"/><circle cx="792" cy="162" r="6" fill="{RULE}"/>'
               f'<circle cx="796" cy="134" r="4" fill="{RULE}"/>')
    return "".join(out)


def icon(kind, x, y, s, fill):
    """One grid cell icon inside the square (x, y, s)."""
    if kind == "night":
        r = s * 0.42
        cx, cy = x + s / 2, y + s / 2
        return (f'<path d="M{cx:.1f},{cy - r:.1f} A{r:.1f},{r:.1f} 0 1 0 {cx:.1f},{cy + r:.1f} '
                f'A{r * 0.62:.1f},{r:.1f} 0 1 1 {cx:.1f},{cy - r:.1f} Z" fill="{fill}" '
                f'transform="rotate(-25 {cx:.1f} {cy:.1f})"/>')
    if kind == "screen":
        h = s * 0.62
        return f'<rect x="{x:.1f}" y="{y + (s - h) / 2:.1f}" width="{s:.1f}" height="{h:.1f}" rx="{s * 0.08:.1f}" fill="{fill}"/>'
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}" rx="{s * 0.12:.1f}" fill="{fill}"/>'


def overlay(kind, x, y, s):
    """Details drawn over a cell in the panel colour."""
    o = []
    if kind == "week":
        for i in range(1, 5):
            o.append(f'<line x1="{x + s * i / 5:.1f}" y1="{y:.1f}" x2="{x + s * i / 5:.1f}" y2="{y + s:.1f}" stroke="{PANEL}" stroke-width="4"/>')
    elif kind == "month":
        for i in range(1, 5):
            o.append(f'<line x1="{x + s * i / 5:.1f}" y1="{y:.1f}" x2="{x + s * i / 5:.1f}" y2="{y + s:.1f}" stroke="{PANEL}" stroke-width="3"/>')
        for i in range(1, 4):
            o.append(f'<line x1="{x:.1f}" y1="{y + s * i / 4:.1f}" x2="{x + s:.1f}" y2="{y + s * i / 4:.1f}" stroke="{PANEL}" stroke-width="3"/>')
    elif kind == "screen":
        cx, cy, t = x + s / 2, y + s / 2, s * 0.13
        o.append(f'<path d="M{cx - t * 0.8:.1f},{cy - t:.1f} L{cx + t:.1f},{cy:.1f} L{cx - t * 0.8:.1f},{cy + t:.1f} Z" fill="{PANEL}"/>')
    return "".join(o)


def art_grid(kind):
    def draw(count):
        shown = min(count, 20)
        n = max(1, math.ceil(shown - 1e-9))
        cols = n if n <= 5 else (5 if n <= 10 else 7)
        rows = math.ceil(n / cols)
        pitch = min(760 / cols, 350 / rows, 190)
        s = pitch * 0.8
        x0 = 460 - (cols * pitch - (pitch - s)) / 2
        y0 = 235 - (rows * pitch - (pitch - s)) / 2
        defs, out = [], []
        for i in range(n):
            x, y = x0 + (i % cols) * pitch, y0 + (i // cols) * pitch
            frac = min(1.0, shown - i)
            out.append(icon(kind, x, y, s, LAND))
            if frac >= 0.999:
                out.append(icon(kind, x, y, s, ACCENT))
            else:
                bx, bw = (x + s * 0.1, s * 0.5) if kind == "night" else (x, s)
                defs.append(f'<clipPath id="part{i}"><rect x="{bx:.1f}" y="{y:.1f}" width="{bw * frac:.1f}" height="{s:.1f}"/></clipPath>')
                out.append(f'<g clip-path="url(#part{i})">{icon(kind, x, y, s, ACCENT)}</g>')
            out.append(overlay(kind, x, y, s))
        return f'<defs>{"".join(defs)}</defs>' + "".join(out)
    return draw


ART = {"flight": art_flight, "track": art_track, "pitch": art_pitch, "moon": art_moon}
for _k in ("day", "week", "month", "night", "screen"):
    ART[_k] = art_grid(_k)


def hm(minutes):
    h, m = divmod(int(round(minutes)), 60)
    if h and m:
        return f"{h} h {m} m"
    return f"{h} h" if h else f"{m} m"


def build(a):
    unit = a.unit or pick_unit(a.saved, getattr(a, "recent", ()))
    hours, renderer, phrase, caption = UNITS[unit]
    count = a.count if a.count is not None else a.saved / hours
    n = num(count)
    phrase = phrase.format(n=n)
    if n == "1":
        phrase = (phrase.replace("1 times", "once").replace("episodes", "episode").replace("matches", "match")
                  .replace("marathons", "marathon").replace("days", "day").replace("nights", "night")
                  .replace("weeks", "week").replace("trips", "trip").replace("months", "month"))
    phrase = phrase[0].upper() + phrase[1:]
    date = a.date or datetime.date.today().isoformat()
    word = "bonus" if a.kind == "bonus" else "saved"

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1350" width="1080" height="1350">',
         f'<rect width="1080" height="1350" fill="{PAPER}"/>']
    # header
    o.append(f'<circle cx="96" cy="84" r="15" fill="none" stroke="{ACCENT}" stroke-width="4"/>'
             f'<path d="M96,75 V84 L103,89" fill="none" stroke="{ACCENT}" stroke-width="4" stroke-linecap="round"/>')
    o.append(text(128, 93, "USED TO TAKE", 24, INK, MONO, "700", "start", 4))
    o.append(text(1000, 93, date, 22, MUTED, MONO, "400", "end", 1))
    # headline
    o.append(f'<text x="76" y="252" font-family="{SANS}" font-weight="800" font-size="150" fill="{INK}" '
             f'letter-spacing="-4">{escape(num(a.saved))} h <tspan fill="{ACCENT}">{word}</tspan></text>')
    # panel
    o.append(f'<g transform="translate(80,310)"><clipPath id="panel"><rect width="920" height="520" rx="28"/></clipPath>'
             f'<rect width="920" height="520" rx="28" fill="{PANEL}"/><g clip-path="url(#panel)">{ART[renderer](count)}</g>')
    o.append(f'<rect x="0" y="456" width="920" height="64" fill="{PANEL}" opacity="0.82" clip-path="url(#panel)"/>')
    o.append(text(36, 497, caption, 21, MUTED, MONO, "400", "start", 1))
    o.append(text(884, 497, f"× {n}", 30, ACCENT, MONO, "700", "end", 1))
    o.append('</g>')
    # phrase
    o.append(text(80, 915, phrase, 46 if len(phrase) <= 34 else 34, INK, SANS, "700"))
    o.append(f'<line x1="80" y1="965" x2="1000" y2="965" stroke="{RULE}" stroke-width="3" stroke-dasharray="3 9"/>')
    # facts
    cols = []
    if a.low is not None and a.high is not None:
        cols.append(("USED TO TAKE", f"{num(a.low)}–{num(a.high)} h"))
    if a.session_min is not None:
        today = hm(a.session_min)
        if a.review_h:
            today += f" + {num(a.review_h)} h review"
        cols.append(("TODAY", today))
    if a.total_saved is not None:
        cols.append(("TOTAL SO FAR", f"{num(a.total_saved)} h"))
    xs = {1: [80], 2: [80, 540], 3: [80, 370, 790]}.get(len(cols), [])
    for x, (label, value) in zip(xs, cols):
        o.append(text(x, 1025, label, 19, MUTED, MONO, "400", "start", 3))
        o.append(text(x, 1072, value, 32, INK, SANS, "700"))
    if a.deliverable:
        d = a.deliverable if len(a.deliverable) <= 54 else a.deliverable[:53].rstrip() + "…"
        label = " · ".join(x.upper() for x in ("for", a.category, a.tier) if x)
        o.append(text(80, 1150, label, 19, MUTED, MONO, "400", "start", 3))
        o.append(text(80, 1196, d, 32, INK, SANS, "500"))
    # footer
    o.append(f'<line x1="80" y1="1250" x2="1000" y2="1250" stroke="{RULE}" stroke-width="2"/>')
    o.append(text(80, 1292, "used-to-take", 20, MUTED, MONO, "400", "start", 1))
    o.append(text(1000, 1292, "approximate by design", 20, MUTED, MONO, "400", "end", 1))
    o.append('</svg>')
    return unit, date, "".join(o)


def load_log(folder):
    path = os.path.join(folder, "log.jsonl")
    entries = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    entries.append(json.loads(line))
                except ValueError:
                    pass
    return path, entries


def main():
    p = argparse.ArgumentParser(description="Work out time saved, log it, and render a used-to-take card as SVG.")
    p.add_argument("--deliverable")
    p.add_argument("--category", help="deliverable id from baselines.md")
    p.add_argument("--tier", choices=["light", "standard", "heavy"])
    p.add_argument("--signals", help="comma-separated signals that decided the tier")
    p.add_argument("--low", type=float, help="baseline low, hours")
    p.add_argument("--high", type=float, help="baseline high, hours")
    p.add_argument("--session-min", type=float, dest="session_min")
    p.add_argument("--review-h", type=float, dest="review_h", help="defaults to 15%% of the baseline midpoint")
    p.add_argument("--saved", type=float, help="hours saved; worked out from the baseline if omitted")
    p.add_argument("--kind", choices=["saved", "bonus"], default="saved")
    p.add_argument("--unit", choices=sorted(UNITS), help="fun unit id; picked automatically if omitted")
    p.add_argument("--count", type=float, help="override the unit count")
    p.add_argument("--total-saved", type=float, dest="total_saved")
    p.add_argument("--log", action="store_true", help="append this deliverable to the log and show the running total")
    p.add_argument("--dir", default="~/.claude/used-to-take", help="where the log and cards live")
    p.add_argument("--date")
    p.add_argument("--out", help="output file; defaults to <dir>/cards/")
    a = p.parse_args()

    if a.saved is None:
        if a.low is None or a.high is None or a.session_min is None:
            p.error("give --saved, or --low, --high and --session-min")
        mid = (a.low + a.high) / 2
        if a.review_h is None:
            a.review_h = round(0.15 * mid, 1)
        a.saved = round(mid - a.session_min / 60 - a.review_h, 1)

    folder = os.path.expanduser(a.dir)
    log_path, entries = load_log(folder)
    a.recent = [e.get("unit") for e in entries[-3:]]
    saved_total = sum(e.get("saved_h", 0) for e in entries if e.get("kind") != "bonus")
    bonus_total = sum(e.get("saved_h", 0) for e in entries if e.get("kind") == "bonus")

    if a.saved < 0.5:
        print("About even this time: under 30 minutes saved, so nothing was logged and no card was made.")
        return

    if a.log:
        if a.kind == "bonus":
            bonus_total += a.saved
        else:
            saved_total += a.saved
        if a.total_saved is None:
            a.total_saved = saved_total

    unit, date, svg = build(a)
    out = a.out
    if not out:
        slug = re.sub(r"[^a-z0-9]+", "-", (a.deliverable or unit).lower()).strip("-")[:40] or unit
        out = os.path.join(folder, "cards", f"{date}-{slug}.svg")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)

    if a.log:
        entry = {"date": date, "deliverable": a.deliverable, "category": a.category, "tier": a.tier,
                 "signals": [x.strip() for x in (a.signals or "").split(",") if x.strip()],
                 "baseline_low_h": a.low, "baseline_high_h": a.high, "session_min": a.session_min,
                 "review_h": a.review_h, "saved_h": a.saved, "kind": a.kind, "unit": unit,
                 "card": os.path.basename(out)}
        os.makedirs(folder, exist_ok=True)
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    hours, _r, phrase, _c = UNITS[unit]
    n = num(a.count if a.count is not None else a.saved / hours)
    word = "Bonus" if a.kind == "bonus" else "Saved"
    line = f"{word}: ~{num(a.saved)} h = " + phrase.format(n=n)
    if a.log:
        line += f" | Total: {num(saved_total)} h saved, {num(bonus_total)} h bonus"
    print(line)
    print(out)


if __name__ == "__main__":
    main()
