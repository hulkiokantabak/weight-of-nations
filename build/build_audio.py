# -*- coding: utf-8 -*-
"""build_audio.py — the "audio edition": one clean, TTS-optimized PDF built from the
SAME content.py source as the visual editions.

Why it exists: when the visual PDF is fed to Speechify / Pitch / a screen reader, the
numbers never get spoken — they live inside charts and grids the voice skips, while the
prose stays qualitative. This edition fixes that. Every crucial figure and table is
rendered as a spoken-number NARRATION paragraph (no images, no grids — tables become
sentences). A `narration` field on a block overrides its visual text; otherwise the
number-rich caption is cleaned and spoken. Output: a listening PDF and matching
UTF-8 narration text.
"""
import os, re, html
from html.parser import HTMLParser
import data as D
import content
from build_pdf import FONT_FACES

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.environ.get("WON_OUTPUT_DIR", os.path.join(HERE, "..", "outputs"))
os.makedirs(OUTDIR, exist_ok=True)
OUT = os.path.join(OUTDIR, "the-shifting-weight-of-nations-audio.pdf")
TEXT_OUT = os.path.join(OUTDIR, "the-shifting-weight-of-nations-narration.txt")

# ----------------------------------------------------------------- TTS cleaner
def tts(s):
    """Clean a content string into speakable text: drop markup, expand units/symbols."""
    if s is None:
        return ""
    s = str(s)
    s = re.sub(r'<span class="sw"[^>]*></span>\s*', '', s)   # colour swatches -> nothing
    s = re.sub(r'<[^>]+>', '', s)                            # any other tags -> inner text
    s = html.unescape(s)                                     # &amp; &times; -> & ×
    # Spoken notation preserves values, scale, and measurement lane.
    # Bibliographic URLs stay in the visual edition, not in the listening text.
    s = re.sub(r"(?:https?://|www\.)[^\s<>]+|"
               r"(?<![\w@])(?:[A-Za-z0-9-]+\.)+(?:com|org|edu|gov|net|se|io|info)/[^\s<>)]+",
               "[link in the reading edition]", s, flags=re.I)
    s = re.sub(r"\bv(?=\d+\.\d+\b)", "version ", s, flags=re.I)
    s = re.sub(r"(?i)\b(int|us)\\?\$", lambda m: {"int": "international dollars", "us": "U.S. dollars"}[m[1].lower()], s)
    s = re.sub(r"\$(\d[\d,]*(?:\.\d+)?)(?:\s*([TtBbMm])\b|\s+(trillion|billion|million)\b)?",
               lambda m: " ".join(filter(None, (m[1], m[3] or {"t": "trillion", "b": "billion", "m": "million"}.get((m[2] or "").lower()), "dollars"))), s)
    s = re.sub(r"(\d)\s*(bn|mn)\b", lambda m: m[1] + {"bn": " billion", "mn": " million"}[m[2]], s)
    s = re.sub(r"[~≈]\s*(?=\d)", "about ", s)
    s = re.sub(r"(?<!\w)−(?=\d)", "minus ", s)
    s = re.sub(r"(?<![\w.])-(?=\d+\.\d|\d+\s*%)", "minus ", s)
    s = re.sub(r"(?<!\d)((?:1[5-9]|20)\d{2})[–-](\d{2})(?!\d)",
               lambda m: f"{m[1]} to {m[1][:2]}{m[2]}", s)
    s = re.sub(r"(\d)\s*–\s*(?=\d)", r"\1 to ", s)
    s = re.sub(r"×\s*(\d+(?:\.\d+)?)", r"\1 times", s)
    s = re.sub(r"\s*/\s*(?=\d+(?:\.\d+)? times)", ", versus ", s)
    s = re.sub(r"(?<=\d)\s*\+\s*(?=\d)", " plus ", s)
    for old, new in {"–": ", ", "—": ", ", "·": ", ", "×": " times ",
                     "→": " to ", "⅓": " one third ", "%": " percent",
                     "≥": " at least ", "≤": " at most "}.items():
        s = s.replace(old, new)
    # tidy
    s = re.sub(r'\s+', ' ', s)
    s = re.sub(r'\s+([.,;:])', r'\1', s)
    s = re.sub(r'(,\s*){2,}', ', ', s)
    s = re.sub(r'\s{2,}', ' ', s).strip()
    return s

def esc(s):
    return html.escape(s, quote=False)

def P(text, cls=None):
    text = tts(text)
    if not text:
        return ""
    c = f' class="{cls}"' if cls else ""
    return f"<p{c}>{esc(text)}</p>"

# ----------------------------------------------------------------- block -> spoken HTML
def render(b):
    k = b.get("k")

    if k == "masthead":
        dl = {lab: val for lab, val in b["dateline"]}
        out = [f'<h1>{esc(tts(b["h1"]))}</h1>']
        out.append(P(b["kicker"], "kick"))
        out.append(P(b["standfirst"], "stand"))
        out.append(P("Listening edition. Figures and tables are described in spoken form. For source links and full technical visuals, see the reading edition.", "aud"))
        if b.get("byline"):
            out.append(P(b["byline"], "by"))
        insp = dl.get("Inspired by")
        if insp:
            insp = re.split(r"\s+[—–]\s+(?:https?://|youtube\.com/)", insp, maxsplit=1)[0]
            out.append(P(f"Inspired by {insp}.", "by"))
        ed = dl.get("Edition")
        span = dl.get("Span")
        tail = []
        if span: tail.append(f"Spanning {span}")
        if ed: tail.append(ed.replace("·", ","))
        if tail:
            out.append(P(". ".join(tail) + ".", "by"))
        return "\n".join(x for x in out if x)

    if k == "argument":
        return "\n".join([
            P(f"Hypothesis. {b['hyp']}"),
            P(f"Approach. {b['approach']}"),
            P(f"In one line. {b['concl']}"),
        ])

    if k == "identity":
        return P("The spine of the essay is one identity. A country's share of world GDP "
                 "equals its share of world population, times the price level — the ruler you "
                 "measure with — times its productivity, meaning output per person relative to "
                 "the world. Population is why old Asia looked huge; the price level is the whole "
                 "nominal-versus-PPP gap; productivity is what the essay is about.")

    if k == "section":
        num = tts(b.get("num", ""))
        title = tts(b["title"])
        lead = f"{num}. " if num and num.casefold() not in {"totals", "reading"} else ""
        return f'<h2>{esc(lead + title)}</h2>'

    if k == "lede":
        return P(b.get("narration") or b["t"], "lede")
    if k == "p":
        return P(b.get("narration") or b["t"])
    if k == "h3":
        return f'<h3>{esc(tts(b["t"]))}</h3>'
    if k == "pull":
        return P(b.get("narration") or b["t"], "pull")

    if k == "callout":
        out = [f'<h3>{esc(tts(b["title"]))}</h3>']
        if b.get("intro"):
            out.append(P(b["intro"]))
        if "cols" in b:
            for h, p in b["cols"]:
                out.append(P(f"{h}. {p}"))
        elif b.get("body"):
            out.append(P(b["body"]))
        return "\n".join(out)

    if k == "fig":
        label = re.sub(r"\b0(\d)\b", r"\1", tts(b.get("num", "")).replace("Fig.", "Figure"))
        title = tts(b["title"])
        body = tts(b.get("narration") or b.get("caption") or "")
        qualification = tts(b.get("sub", ""))
        prose = " ".join((value.rstrip(".") + ".") for value in (title, qualification, body) if value)
        return f'<p class="fig"><span class="lbl">{esc(label)}.</span> {esc(prose)}</p>'

    if k == "scenarios":
        out = []
        for name, lab, body, watch in b["items"]:
            out.append(P(f"{name} — {lab}. {body} Watch: {watch}", "scn"))
        return "\n".join(out)

    if k == "country":
        out = []
        for name, stat, body in b["items"]:
            out.append(P(f"{name}, {stat}. {body}", "cty"))
        return "\n".join(out)

    if k == "conclusions":
        items = "".join(f"<li>{esc(tts(lead + ' ' + body))}</li>" for lead, body in b["items"])
        return f'<ol class="concl">{items}</ol>'

    if k == "table_marker":
        out = [P("The IMF World Economic Outlook projection, kept separate from the "
                 f"long-run series. World output at market rates is about {D.WORLD_NOMINAL_T} trillion dollars. "
                 "For each actor: its share of world output on the PPP ruler, its output in trillions of "
                 "dollars at market rates, and its share at market rates.", "tcap")]
        for ent, ppp, nomt, noms in D.MARKER:
            out.append(P(f"{ent}: {ppp} percent on the PPP ruler; "
                         f"{nomt} trillion dollars at market rates; "
                         f"{noms} percent of world output at market rates.", "trow"))
        return "\n".join(out)

    if k == "table_audit":
        out = [P("The audit. For each of Kotkin's claims: the claim, the ruler it leans on, "
                 "and the verdict against the data.", "tcap")]
        for claim, ruler, rcls, verdict in D.AUDIT:
            out.append(P(f"Claim: {claim}. Ruler: {ruler}. {verdict}", "trow"))
        return "\n".join(out)

    if k == "table":
        cap = b.get("caption", "")
        hdrs = [str(h).strip().lower() for h in b.get("headers", [])]
        # skip the pure-production metrics/colophon table (Appendix E "The Project
        # in Numbers") in the audio edition. parse_manuscript.py emits tables with
        # no caption, so key the skip on the table's own header signature.
        if hdrs == ["detail", "value"]:
            return ""
        # the heavy 2024 numeric table (the front "world this essay divides" table
        # and Appendix B1) carries the six-column entity/two-rulers/two-multipliers
        # signature. Detect it structurally rather than via a caption that the
        # parser never attaches.
        is_two_rulers = (
            len(hdrs) == 6
            and hdrs[0] == "entity"
            and "nominal" in hdrs[1] and "%" in hdrs[1]
            and "ppp" in hdrs[2] and "%" in hdrs[2]
            and "population" in hdrs[3]
        )
        out = []
        if cap:
            out.append(P(cap, "tcap"))
        # bespoke spoken form for the heavy 2024 numeric table
        if is_two_rulers:
            for r in b["rows"]:
                ent = tts(r[0])
                nom, ppp, pop = (tts(value).removesuffix(" percent") for value in r[1:4])
                nomx, pppx = (tts(value).removesuffix(" times") for value in r[4:6])
                out.append(P(f"{ent}: {nom} percent of world output at market rates, "
                             f"{ppp} percent on the PPP ruler, and {pop} percent of world "
                             f"population. Its output per person is {nomx} times the world average "
                             f"at market rates, and {pppx} times the world average on the PPP ruler.", "trow"))
        else:
            # qualitative tables: speak the subject, then the remaining cells as sentences
            for r in b["rows"]:
                cells = (tts(value).strip() for value in r)
                row = " ".join(cell if cell.endswith((".", "?", "!")) else cell + "."
                               for cell in cells if cell)
                out.append(P(row, "trow"))
        if b.get("foot"):
            out.append(P(b["foot"], "tfoot"))
        return "\n".join(out)

    if k == "sources":
        return P("Sources and method. The essay draws on the Maddison Project for the long run, "
                 "World Bank World Development Indicators for the modern shares, IMF World Economic "
                 "Outlook for the present-day marker, UN World Population Prospects 2024 for "
                 "population, and Bairoch for manufacturing. Throughout, read the direction and the "
                 "order of magnitude, not the decimals; purchasing-power-parity figures carry a "
                 "margin of roughly five to ten percent.", "src")

    if k == "colophon":
        return ""   # production colophon omitted from the spoken edition

    return ""

# ----------------------------------------------------------------- CSS
CSS = """
:root{--paper:#FBF7EF;--ink:#221C17;--ink-soft:#52493F;--ink-faint:#857B6C;--rule:#D7CCB9;--accent:#993C1D;}
@page{ size:A4; margin:20mm 22mm 20mm 22mm; }
*{box-sizing:border-box}
body{ background:#fff; color:var(--ink); font-family:'Plex',sans-serif; font-size:12.2pt;
  line-height:1.72; max-width:none; }
h1{ font-family:'Fraunces',serif; font-weight:600; font-size:25pt; line-height:1.12;
  margin:0 0 4mm; color:var(--ink); }
h2{ font-family:'Fraunces',serif; font-weight:600; font-size:15.5pt; margin:9mm 0 2.5mm;
  padding-top:3mm; border-top:1px solid var(--rule); color:var(--ink); break-after:avoid; }
h3{ font-family:'Fraunces',serif; font-weight:600; font-size:12.5pt; margin:5mm 0 1.5mm; color:var(--ink); break-after:avoid; }
p{ margin:0 0 3.2mm; orphans:2; widows:2; }
p.kick{ font-family:'PlexMono',monospace; font-size:8.4pt; letter-spacing:.08em;
  color:var(--ink-faint); margin-bottom:2mm; }
p.stand{ font-size:13.5pt; color:var(--ink-soft); line-height:1.5; }
p.aud{ font-family:'PlexMono',monospace; font-size:8.6pt; letter-spacing:.05em;
  color:var(--accent); margin:1mm 0 3mm; }
p.by{ font-size:10.5pt; color:var(--ink-faint); margin-bottom:1mm; }
p.lede{ font-size:13pt; color:var(--ink-soft); }
p.pull{ font-family:'Fraunces',serif; font-style:italic; font-size:13.5pt; color:var(--accent);
  margin:4mm 0; padding-left:5mm; border-left:2px solid var(--rule); }
p.fig{ }
p.fig .lbl{ font-family:'PlexMono',monospace; font-size:10pt; letter-spacing:.04em;
  color:var(--accent); }
p.tcap{ font-weight:500; }
p.trow{ padding-left:5mm; margin-bottom:2mm; }
p.tfoot{ font-size:10.5pt; color:var(--ink-faint); }
p.scn, p.cty{ padding-left:0; }
p.src{ font-size:11pt; color:var(--ink-soft); }
ol.concl{ margin:0 0 3mm; padding-left:7mm; }
ol.concl li{ margin-bottom:2.5mm; }
"""

# ----------------------------------------------------------------- build
class ListeningText(HTMLParser):
    """Extract sequential text from the same semantic blocks used by the PDF."""
    breaks = {"h1", "h2", "h3", "p", "li"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lines = []
        self.active = None
        self.current = []

    def handle_starttag(self, tag, attrs):
        if tag in self.breaks:
            self.active = tag
            self.current = []

    def handle_data(self, data):
        if self.active:
            self.current.append(data)

    def handle_endtag(self, tag):
        if tag == self.active:
            line = "".join(self.current).strip()
            if line:
                self.lines.append((tag, line))
            self.active = None


def listening_editions():
    body = "\n".join(filter(None, (render(b) for b in content.SECTIONS)))
    reader = ListeningText()
    reader.feed(body)
    return body, reader.lines


def build():
    body, lines = listening_editions()
    doc = (f"<!doctype html><html lang='en'><head><meta charset='utf-8'>"
           f"<title>The Shifting Weight of Nations: Listening Edition</title>"
           f"<style>{FONT_FACES}{CSS}</style></head><body>{body}</body></html>")
    from weasyprint import HTML
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    HTML(string=doc, base_url=HERE).write_pdf(OUT)
    with open(TEXT_OUT, "w", encoding="utf-8", newline="\n") as stream:
        stream.write("\n\n".join(text for _, text in lines) + "\n")
    return OUT, os.path.getsize(OUT)


if __name__ == "__main__":
    path, size = build()
    print("listening PDF:", path, f"{size/1024:.0f} KB")
    print("listening text:", TEXT_OUT, f"{os.path.getsize(TEXT_OUT)/1024:.0f} KB")
