"""Reproduce the comparison tables from locally saved official JSON responses.

Usage: python build_comparison.py RAW_JSON_DIR OUTPUT_DIR
See README.md for URLs, date windows, and data terms. Does not use the network
or modify the book. Run with a new output directory to verify a snapshot.
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

FILES = {
    "nominal": ("wdi_nom.json", "NY.GDP.MKTP.CD", 1960),
    "ppp_current": ("wdi_NY.GDP.MKTP.PP.CD.json", "NY.GDP.MKTP.PP.CD", 1990),
    "ppp_constant2021": ("wdi_NY.GDP.MKTP.PP.KD.json", "NY.GDP.MKTP.PP.KD", 1990),
    "population": ("wdi_SP.POP.TOTL.json", "SP.POP.TOTL", 1960),
}
WEO = {"NGDPD": "weo_nom.json", "PPPGDP": "weo_PPPGDP.json", "PPPSH": "weo_PPPSH.json"}
WDI_CODES = "USA CHN DEU FRA JPN GBR IND EUU RUS".split()
WEO_CODES = "WEOWORLD USA CHN DEU FRA JPN GBR IND EU RUS".split()


def generate(raw, out):
    hashes = {}

    def read(filename):
        payload = (raw / filename).read_bytes()
        hashes[filename] = hashlib.sha256(payload).hexdigest()
        return json.loads(payload)

    def write(filename, header, rows):
        with (out / filename).open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(rows)

    out.mkdir(parents=True, exist_ok=True)
    economies = sorted(row["id"] for row in read("wdi_countries.json")[1]
                       if row["region"]["value"] != "Aggregates" and row["region"]["id"] != "NA")
    assert len(economies) == len(set(economies)) == 217
    rows = []
    for measure, (filename, indicator, start) in FILES.items():
        meta, values = read(filename)
        assert meta["lastupdated"] == "2026-11-11" and int(meta["pages"]) == 1
        assert all(row["indicator"]["id"] == indicator for row in values)
        data = {(r["countryiso3code"], int(r["date"])): r["value"] for r in values
                if r["countryiso3code"]}
        for year in range(start, 2026):
            present = [data[code, year] for code in economies
                       if data.get((code, year)) is not None]
            rows.append([measure, year, data["WLD", year], len(present), sum(present),
                         *(data.get((code, year)) for code in WDI_CODES)])
    write("wdi-comparison.csv",
          ["measure", "year", "official_WLD", "reporting_economies", "available_case_sum", *WDI_CODES], rows)

    values = {indicator: read(filename)["values"][indicator] for indicator, filename in WEO.items()}
    assert values["NGDPD"]["WEOWORLD"]["2026"] == 128003.776
    assert values["PPPGDP"]["WEOWORLD"]["2026"] == 224261.881
    rows = ([year, code, *(values[indicator][code].get(str(year)) for indicator in WEO)]
            for year in range(1980, 2032) for code in WEO_CODES)
    write("weo-comparison.csv", ["year", "economy", "nominal_usd_billions",
                                 "ppp_current_intd_billions", "ppp_world_share_pct"], rows)
    (out / "source-sha256.json").write_text(json.dumps(hashes, indent=2, sort_keys=True) + "\n",
                                            encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    generate(*(Path(p) for p in sys.argv[1:]))
