# Numerical source audit · November 29, 2026

The project snapshot is in [data/snapshots/2026-11-29/modern.json](../data/snapshots/2026-11-29/modern.json). It keeps only the plotted entities, published aggregates, coverage counts, and a short ranking extract, not full provider workbooks. Upstream responses are mutable; the snapshot records their SHA‑256 hashes. The earlier source-vintage record remains in Git history.

## Measurement choices

- **Modern WDI series:** use release metadata **2026-11-11**, the provider's official World aggregate (`WLD`) as each measure's denominator and published EU-27 aggregate (`EUU`) as a numerator. Same indicator, year, and release for each ratio; never a sum over the changing set of published countries. World Bank aggregate coverage and estimation rules still apply; these are not a balanced-country panel. For constructing the West bloc, add US + current EU‑27 + UK + Japan; for the other bloc, add China + India. Do not treat EU‑27 as an individual economy in rankings.
- **Two PPP units in WDI:** analytical PPP shares and multiplier use constant 2021 international dollars (`NY.GDP.MKTP.PP.KD`); Fig. 16 takes current international dollars (`NY.GDP.MKTP.PP.CD`). Do not splice or compare these totals as a growth series. Share/population ratios are computed before presentation rounding.
- **2024 historical endpoint, 2025 current WDI comparison:** November WDI lists 200 nominal economy observations in 2024 versus 186 in 2025; each PPP series has 195 versus 185. The official WLD estimates are separate quantities from available country-row totals. The separate 2025 milestone is not appended as a new endpoint, and lower reporting coverage is not read as falling output.
- **Historical evidence:** Figs. 1, 2 and 8 end at the historical 2000 benchmark; previous 2024 bridges are not Maddison observations and geography differs (notably Western Europe is not EU‑27 and Russia/USSR is not today's Russia). Keep Bairoch manufacturing estimates, pre-1960 US benchmark estimates, and Maddison-style historical reconstructions clearly separate.
- **Scenario coda:** original illustrative starting points and scenario parameters remain fixed; the November WDI series does not rebase the scenario exercise. UN WPP 2024 medium projection is a separate population lane from the WDI table; the historical and projection lanes are not a single-source series.

## Release inputs and direction-sensitive claims

| Level | WDI 2024 | WDI 2025 (separate) |
|---|---:|---:|
| World GDP, current US$ trillion | 111.67 | 118.35 |
| World GDP, current international-dollar trillion | 199.81 | 211.17 |
| World GDP, constant-2021 international-dollar trillion | 174.16 | 180.03 |
| World population, billions | 8.14 | 8.22 |

- **US nominal share:** 25.94% to 26.24% across 1990–2024, **+0.30 percentage points**, not the former −1.1pp. Constant-2021 PPP share fell 18.54% to 14.78%, **−3.77pp** calculated before rounding. The nominal trough in this window was 20.97% in 2011. The earlier 1945 peak is an illustration, not WDI.
- **Japan:** 18.19% national GDP share on market rates in 1994. Full annual 1990–2024 WDI sweep gives a constant-2021 PPP peak of **7.66% (1991)**, versus **8.60% (1991)** on the distinct current-PPP series. The chart shows the constant-2021 series untrimmed; these are not upper bounds on every period and every method.
- **Blocs, 1990 to 2024:** West nominal 73.15% to 50.76%, PPP 52.75% to 34.33%; China + India nominal 2.97% to 20.14%, PPP 6.26% to 27.13%. Russia's nominal share fell 0.29pp using the provider's Russia series (not the USSR); these time-bound endpoints should not be extrapolated.
- **India nominal rank:** the November WDI 2025 column has India **sixth of 186 reporting economies**, GDP US$3.956T; the October WEO 2025 column has it **sixth of 195**, US$3.909T. The WEO projects sixth of 191 for its 2026 column and fourth of 189 for 2027, not observed rank. The top five for both 2025 tables are US, China, Germany, Japan and UK. The IMF's [October report, Table 1 footnote 4](https://www.imf.org/-/media/files/publications/weo/2026/october/english/text.pdf) identifies India's 2025 as fiscal 2025/26, beginning in April 2025. Ranking compares provider-labeled annual values; it is not a synchronized-calendar-quarter ranking. WDI's methodology and reporting year labels are not assumed identical to WEO's.
- **October WEO marker:** 2026 world projected GDP US$128.0T nominal and 224.3T current international dollars at PPP; official IMF aggregates (raw in US$/international $ billion: 128003.776 and 224261.881). Nominal shares divide by the IMF world nominal aggregate, PPP shares use WEO PPPSH; EU + UK is an explicit sum and not an IMF aggregate. 2026 is projected, not a finished annual result. Marker country values in Appendix B2 are presentation-rounded from the snapshot.

## Reproduction

On a local machine save the source files at the named paths, then run:

```sh
python build/snapshot_modern.py RAW_DIRECTORY /tmp/modern.json
cmp /tmp/modern.json data/snapshots/2026-11-29/modern.json
cd build && python check_consistency.py
```

| Raw filename | Official source |
|---|---|
| `wdi_nom.json` | [WDI current US$](https://api.worldbank.org/v2/country/all/indicator/NY.GDP.MKTP.CD?date=1960:2025&format=json&per_page=20000) |
| `wdi_NY.GDP.MKTP.PP.CD.json` | [WDI current PPP](https://api.worldbank.org/v2/country/all/indicator/NY.GDP.MKTP.PP.CD?date=1990:2025&format=json&per_page=12000) |
| `wdi_NY.GDP.MKTP.PP.KD.json` | [WDI constant-2021 PPP](https://api.worldbank.org/v2/country/all/indicator/NY.GDP.MKTP.PP.KD?date=1990:2025&format=json&per_page=12000) |
| `wdi_SP.POP.TOTL.json` | [WDI population](https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL?date=1960:2025&format=json&per_page=20000) |
| `wdi_countries.json` | [World Bank economy roster](https://api.worldbank.org/v2/country?format=json&per_page=400) |
| `weo_nom.json` | [IMF NGDPD](https://www.imf.org/external/datamapper/api/v1/NGDPD) |
| `weo_PPPGDP.json` | [IMF PPPGDP](https://www.imf.org/external/datamapper/api/v1/PPPGDP) |
| `weo_PPPSH.json` | [IMF PPPSH](https://www.imf.org/external/datamapper/api/v1/PPPSH) |
| `weo_countries.json` | [IMF DataMapper country roster](https://www.imf.org/external/datamapper/api/v1/countries) |

WDI data attribution and use: [World Bank data terms](https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets). WEO: [IMF October 2026 database](https://data.imf.org/Datasets/WEO) and [IMF copyright and terms](https://www.imf.org/en/about/copyright-and-terms); the project's license does not relicense provider data. US/West corrections supersede earlier numbers in prior reviews; no change to original author scenario assumptions or source historiography.
