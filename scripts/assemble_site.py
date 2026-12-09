#!/usr/bin/env python3
"""Assemble public Pages files and frozen past editions. Never alter an output or archive."""
import argparse
import json
import re
import shutil
import subprocess
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_BASE = "https://hulkiokantabak.github.io/weight-of-nations/"
SLUG = "the-shifting-weight-of-nations"
OLD = {
    "edition.html": f"{SLUG}.html",
    "print.pdf": f"{SLUG}.pdf",
    "book.pdf": f"{SLUG}-with-cover.pdf",
    "narration.pdf": f"{SLUG}-audio.pdf",
}
EXTRA = {
    "narration.txt": f"{SLUG}-narration.txt",
    "voice.mp3": f"{SLUG}-voice.mp3",
    "voice.json": f"{SLUG}-voice.json",
}
ANALYTICS = ('<script data-goatcounter="https://hulkiokantabak.goatcounter.com/count" '
             'async src="https://gc.zgo.at/count.js"></script>')
NAV = ('<nav aria-label="Project pages" class="project-nav">'
       '<a href="./">Home</a> <a href="edition.html" aria-current="page">Read online</a> '
       '<a href="#chart-findings">Chart findings</a> '
       '<a href="changelog.html">Changelog</a> <a href="previous-editions.html">Previous editions</a></nav>')
HEAD = ('<link rel="stylesheet" href="assets/project-nav.css">'
        f'<link rel="canonical" href="{PUBLIC_BASE}edition.html">'
        '<meta name="description" content="Read the current edition of The Shifting Weight of Nations, a data essay on world GDP shares, purchasing power parity, population and productivity.">'
        '<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">'
        '<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">'
        '<meta name="theme-color" content="#F4EEE2">')
ARCHIVE_EXTENSIONS = {**OLD, **EXTRA}


def chart_findings():
    """Render a guide to the live charts from the same data as the dated edition."""
    sys.path.insert(0, str(ROOT / "build"))
    import data as figures

    year = int(figures.YEARS_BLOC[-1])
    start = int(figures.YEARS_BLOC[0])
    japan_nominal, japan_nominal_year = figures.JP_NOM_PEAK
    japan_ppp, japan_ppp_year = figures.JP_PPP_PEAK
    vintage = escape(figures.MODERN["wdi_vintage"])
    snapshot = escape(figures.MODERN["retrieved"], quote=True)
    source_root = "https://github.com/hulkiokantabak/weight-of-nations/blob/main/"
    return f"""
<section class="chart-findings" id="chart-findings" aria-labelledby="chart-findings-title">
  <h2 id="chart-findings-title" tabindex="-1">Three findings from the charts</h2>
  <p>These comparisons use the <time datetime="{vintage}">{vintage}</time> World Development
    Indicators (WDI) release and its official World denominator. The same country or bloc can
    account for different shares on the two measures. Price-adjusted comparisons carry
    structural uncertainty, so read the direction and scale first.</p>
  <ul>
    <li><strong>United States, {year}.</strong> The US accounted for
      {figures.share("nominal", "USA", year):.2f}% of world GDP in current US dollars and
      {figures.share(figures.PPP_LANE, "USA", year):.2f}% in constant 2021 international dollars
      (PPP). <a href="#fig_share24">Compare the {year} GDP shares</a>.</li>
    <li><strong>Japan, {start}–{year}.</strong> Japan’s share of world GDP in current US dollars
      peaked at {japan_nominal:.2f}% in {japan_nominal_year} and was
      {figures.share("nominal", "JPN", year):.2f}% in {year}. In constant 2021 international
      dollars (PPP), the peak in this period was {japan_ppp:.2f}% in {japan_ppp_year}.
      <a href="#fig_jp">Compare Japan on both measures</a>.</li>
    <li><strong>Two blocs, {start}–{year}.</strong> In constant 2021 international dollars (PPP),
      the share of world GDP attributed to China and India rose from
      {figures.share(figures.PPP_LANE, figures.CHINA_INDIA, start):.2f}% to
      {figures.share(figures.PPP_LANE, figures.CHINA_INDIA, year):.2f}%. The US, current EU-27,
      UK and Japan together went from {figures.share(figures.PPP_LANE, figures.WEST, start):.2f}%
      to {figures.share(figures.PPP_LANE, figures.WEST, year):.2f}% on the same measure.
      <a href="#fig_bloc">See both bloc series</a>.</li>
  </ul>
  <p><a href="{source_root}data/snapshots/{snapshot}/modern.json">Dated data snapshot</a> ·
    <a href="{source_root}docs/source-research.md">Method and source notes</a> ·
    WDI definitions for <a href="https://data.worldbank.org/indicator/NY.GDP.MKTP.CD">current US dollars</a>
    and <a href="https://data.worldbank.org/indicator/NY.GDP.MKTP.PP.KD">constant 2021 international dollars</a>.</p>
</section>
"""


def release(folder, files):
    folder.mkdir(parents=True)
    for name, content in files.items():
        if not content:
            raise ValueError(f"Empty release file: {folder.name}/{name}")
        (folder / name).write_bytes(content)


def replace_once(text, old, new, *, last=False):
    if text.count(old) != 1 and not (last and old in text):
        raise ValueError(f"Missing or ambiguous assembly marker: {old}")
    if last:
        head, tail = text.rsplit(old, 1)
        return head + new + tail
    return text.replace(old, new, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", type=Path, required=True, help="Fresh, nonexistent destination")
    parser.add_argument("--history-repo", type=Path, default=ROOT)
    parser.add_argument("--outputs", type=Path, default=ROOT / "outputs")
    args = parser.parse_args()
    dest = args.dest.resolve()
    if dest.exists() or dest == ROOT or dest in ROOT.parents:
        raise ValueError("Use a fresh output path, not the repository or an existing folder")
    registry = json.loads((ROOT / "website-releases.json").read_text(encoding="utf-8"))
    current = registry["current"]
    ids = [current, *(r["id"] for r in registry["archives"])]
    if not all(re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", i) for i in ids) or len(set(ids)) != len(ids):
        raise ValueError("Invalid or duplicate edition identifiers")

    # Refuse to assemble if the new edition lacks any of its promised artifacts.
    current_files = {name: (args.outputs / src).read_bytes() for name, src in ARCHIVE_EXTENSIONS.items()}
    old_editions = {}
    for entry in registry["archives"]:
        source = entry["source_commit"]
        if not re.fullmatch(r"[0-9a-f]{40}", source):
            raise ValueError("Archives must use pinned commits, not mutable branch names")
        formats = set(entry["formats"])
        if not set(OLD) <= formats <= ARCHIVE_EXTENSIONS.keys():
            raise ValueError("Archive must name the four original formats and only known optional formats")
        files = {}
        for name in sorted(formats):
            src = ARCHIVE_EXTENSIONS[name]
            data = subprocess.check_output(
                ["git", "-C", str(args.history_repo), "show", f"{source}:outputs/{src}"],
            )
            files[name] = data
        old_editions[entry["id"]] = files

    shutil.copytree(ROOT / "website", dest)
    if (dest / "releases").exists():
        raise ValueError("Do not mix manually copied releases with registered editions")
    for n, files in old_editions.items():
        release(dest / "releases" / n, files)
    release(dest / "releases" / current, current_files)

    # The dated, citable HTML copies stay untouched. Only the live reading surface gets navigation.
    live = current_files["edition.html"].decode("utf-8")
    live = replace_once(live, "</head>", HEAD + "</head>")
    live = replace_once(live, '<div class="wrap">', '<div class="wrap">' + NAV)
    live = replace_once(live, '<div class="figure" id="fig_share24">',
                        chart_findings() + '<div class="figure" id="fig_share24">')
    if "goatcounter" not in live.lower():
        live = replace_once(live, "</body>", ANALYTICS + "</body>", last=True)
    (dest / "edition.html").write_bytes(live.encode("utf-8"))
    assert (dest / "changelog.html").is_file() and (dest / "previous-editions.html").is_file()
    assert (dest / "assets/project-nav.css").is_file()
    print(f"Assembled edition {current} and {len(old_editions)} archived editions from their original Git source.")


if __name__ == "__main__":
    main()
