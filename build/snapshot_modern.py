"""Build a compact, attributed edition snapshot from official JSON responses.

Run offline: python build/snapshot_modern.py RAW_DIRECTORY OUTPUT_JSON
Endpoint URLs and raw filenames are recorded in docs/source-research.md.
This script never fetches or commits full upstream datasets.
"""
import hashlib
import json
import sys
from pathlib import Path

WDI_FILES = {
    "nominal": ("wdi_nom.json", "NY.GDP.MKTP.CD", 1960),
    "ppp_current": ("wdi_NY.GDP.MKTP.PP.CD.json", "NY.GDP.MKTP.PP.CD", 1990),
    "ppp_constant2021": ("wdi_NY.GDP.MKTP.PP.KD.json", "NY.GDP.MKTP.PP.KD", 1990),
    "population": ("wdi_SP.POP.TOTL.json", "SP.POP.TOTL", 1960),
}
WEO_FILES = {"NGDPD": "weo_nom.json", "PPPGDP": "weo_PPPGDP.json", "PPPSH": "weo_PPPSH.json"}
WDI_CODES = "WLD EUU USA CHN IND JPN GBR RUS".split()
WEO_CODES = "WEOWORLD EU USA CHN IND JPN GBR RUS".split()


def cutoff(values, eligible, year):
    return sorted(((c, row[year]) for c, row in values.items()
                   if c in eligible and row.get(year) is not None),
                  key=lambda item: (-item[1], item[0]))


def rank_extract(ranked):
    position = next(i for i, (code, _) in enumerate(ranked, 1) if code == "IND")
    return {"rank": position, "reporters": len(ranked), "top": ranked[:max(6, position)]}


def make_snapshot(source):
    hashes = {}

    def read(name):
        raw = (source / name).read_bytes()
        hashes[name] = hashlib.sha256(raw).hexdigest()
        return json.loads(raw)

    wb_countries = {r["id"] for r in read("wdi_countries.json")[1] if r["region"]["id"] != "NA"}
    imf_countries = set(read("weo_countries.json")["countries"])
    assert len(wb_countries) == 217
    snapshot = {"wdi_vintage": "2026-11-11", "weo_vintage": "October 2026",
                "retrieved": "2026-11-29", "wdi": {}, "weo": {}, "india_rank": {},
                "raw_sha256": hashes}
    for key, (name, indicator, start) in WDI_FILES.items():
        metadata, records = read(name)
        assert metadata["lastupdated"] == snapshot["wdi_vintage"] and metadata["pages"] == 1
        table = {}
        for row in records:
            assert row["indicator"]["id"] == indicator
            table.setdefault(row["countryiso3code"], {})[row["date"]] = row["value"]
        snapshot["wdi"][key] = {"start": start,
            "series": {c: [table[c].get(str(y)) for y in range(start, 2026)] for c in WDI_CODES},
            "coverage": {str(y): sum(table.get(c, {}).get(str(y)) is not None for c in wb_countries)
                         for y in (2024, 2025)}}
        if key == "nominal":
            snapshot["india_rank"]["WDI_2025"] = rank_extract(cutoff(table, wb_countries, "2025"))
    for indicator, name in WEO_FILES.items():
        values = read(name)["values"][indicator]
        expected = {"NGDPD": 128003.776, "PPPGDP": 224261.881, "PPPSH": 100}
        assert values["WEOWORLD"]["2026"] == expected[indicator]
        snapshot["weo"][indicator] = {c: values[c]["2026"] for c in WEO_CODES}
        if indicator == "NGDPD":
            for year in ("2025", "2026", "2027"):
                snapshot["india_rank"]["WEO_" + year] = rank_extract(cutoff(values, imf_countries, year))
    return snapshot


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    source, destination = map(Path, sys.argv[1:])
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(make_snapshot(source), indent=2, sort_keys=True) + "\n", encoding="utf-8")
