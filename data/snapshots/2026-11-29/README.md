# November 2026 refresh: source audit for review, not a new edition

Baseline: `f2bf2bbd9a1b8d481df25ed570513233293f3f5c`, confirmed against the [live landing page](https://hulkiokantabak.github.io/weight-of-nations/). The site and book still use the April 2026 IMF marker and the 2024 WDI/QoG book snapshot. No charts, prose, published artifacts, scenario assumptions, data inputs, or release tag changed in this review branch.

## Candidate IMF marker: October 2026 WEO

The new **2026 projections** are **US$128.0 trillion nominal** and **224.3 trillion current international dollars at PPP** (previously 126.3 and 222.8). The unrounded gap is 96.258105 trillion; the existing “roughly 96 trillion” characterization remains valid. Both totals are official IMF world aggregates, cross-checked against the IMF's World profile, not inferred from the U.S. share. The topline ordering of China vs the U.S. on the two rulers is unchanged.

| Economy | PPP share (%) | Nominal GDP (US$ tn) | Nominal share (%) |
| --- | ---: | ---: | ---: |
| United States | 14.56 | 32.64 | 25.50 |
| China | 19.87 | 21.55 | 16.83 |
| India | 8.56 | 4.06 | 3.17 |
| European Union | 13.79 | 22.81 | 17.82 |
| EU + UK | 15.92 | 27.07 | 21.15 |
| United Kingdom | 2.13 | 4.27 | 3.33 |
| Japan | 3.27 | 4.34 | 3.39 |
| Russia | 3.36 | 2.86 | 2.24 |

Source: International Monetary Fund, [October 2026 World Economic Outlook database](https://data.imf.org/Datasets/WEO), via [DataMapper](https://www.imf.org/external/datamapper/datasets/WEO). Nominal shares divide nominal GDP by official world nominal GDP before rounding; PPP shares use the IMF's published PPPSH, and EU + UK is a constructed sum. The figures are projections, not final 2026 outturns.

## What needs a decision before release

1. **India's nominal ranking.** The claim registry and numeric source say India was fourth in 2025. In the October 2026 WEO and in the November WDI data it is sixth among reporting individual economies in 2025, after the U.S., China, Germany, Japan and the UK. WEO puts India at US$3.91T, below the UK's US$4.01T and Japan's US$4.45T; WDI has the same order. The new WEO only *projects* India to reach fourth in 2027. Correct the dated rank without silently turning that later projection into an observation. The live manuscript's claim table does not repeat the rank; do not introduce it there by default.
2. **The U.S. bar lies on the other side of zero under two checks.** The book's 1990–2024 nominal series shows −1.1 percentage points. November WDI gives **+0.30 pp** with the official aggregate (25.94% → 26.24%), and **+0.29 pp** with the available-case country sum (26.20% → 26.49%). Both still support the broader “roughly a quarter” reading. The alternative sums are not a reproduction of the old QoG membership or vintage. Recover and document the original roster, coverage and treatment of missing values before replacing the bars or related narrative.
3. **The bloc trend holds, but the size of the change differs.** The book reports approximately 59% to 35% on PPP for the US + current EU-27 + UK + Japan bloc. With November WDI constant-2021 PPP and its official world denominator, the comparison is 52.75% to 34.33%; the available-case diagnostic gives 53.52% to 34.90%. The latter uses the published EUU numerator and an independently summed world denominator, so check country membership and shared coverage before making it an edition input.
4. **Japan's “about 8%” upper bound needs a named PPP ruler.** Using the official WDI aggregate, Japan's 1990–2025 peak is 8.60% in 1991 on current PPP and 7.66% in 1991 on constant-2021 PPP. The large nominal mountain remains a distinct result. The code currently describes trimming the line to fit the prose and asserts that cap. For a reviewed update, derive the curve from the chosen named series, then test the chart against that source rather than the prose against an imposed ceiling.
5. **Do not substitute a new 2025 endpoint for the historical lane.** November WDI's official 2025 totals are US$118.350T nominal, 211.167T current PPP international dollars, and 180.029T constant-2021 PPP international dollars. The underlying nominal reporting count is 186 vs 200 in 2024; the two PPP counts are 185 vs 195. Blanks remain missing in the snapshots. Either keep the declared 2024 endpoint and revise the entire matched series, or explicitly approve a 2025 extension with coverage rules and independently decide whether to rebase the illustrative coda. Do not infer that a change in coverage is a change in output. UN WPP 2024 remains the current published UN revision; the Maddison Project's 2023 release ends in 2022. The book's newer bridge points are not direct Maddison observations.

## Reproduction and next release

These are **comparison inputs**, not a claim that the original book's data were reproduced. The two CSVs cover every year in each stated window for selected entities. World Bank available-case sums exclude regional/income aggregates, sum the available values among the 217 individual economies listed in the country endpoint, and omit null observations independently by ruler and year. The official `WLD` and `EUU` aggregates are the World Bank's published figures. Neither is a balanced-panel series. All four WDI responses reported metadata date November 11, 2026. IMF values remain in provider units; the marker table uses trillions and records the transformation. No provider's series is spliced into another's.

Source URLs retrieved November 29, 2026 (responses can change; `source-sha256.json` records the exact inputs for the comparison export):

| Raw filename expected by the script | Official endpoint |
| --- | --- |
| wdi_nom.json | [WDI nominal, 1960–2025](https://api.worldbank.org/v2/country/all/indicator/NY.GDP.MKTP.CD?date=1960:2025&format=json&per_page=20000) |
| wdi_NY.GDP.MKTP.PP.CD.json | [WDI current PPP, 1990–2025](https://api.worldbank.org/v2/country/all/indicator/NY.GDP.MKTP.PP.CD?date=1990:2025&format=json&per_page=12000) |
| wdi_NY.GDP.MKTP.PP.KD.json | [WDI constant PPP, 1990–2025](https://api.worldbank.org/v2/country/all/indicator/NY.GDP.MKTP.PP.KD?date=1990:2025&format=json&per_page=12000) |
| wdi_SP.POP.TOTL.json | [WDI population, 1960–2025](https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL?date=1960:2025&format=json&per_page=20000) |
| wdi_countries.json | [World Bank economy and aggregate classifications](https://api.worldbank.org/v2/country?format=json&per_page=400) |
| weo_nom.json | [IMF NGDPD](https://www.imf.org/external/datamapper/api/v1/NGDPD) |
| weo_PPPGDP.json | [IMF PPPGDP](https://www.imf.org/external/datamapper/api/v1/PPPGDP) |
| weo_PPPSH.json | [IMF PPPSH](https://www.imf.org/external/datamapper/api/v1/PPPSH) |

Run `python build_comparison.py RAW_JSON_DIR NEW_OUTPUT_DIR` and compare the generated files and hashes. The comparison export reproduced byte-for-byte in two local runs; the existing book baseline independently passed 55 checks. WDI data are attributed to the World Bank under its [data terms](https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets). IMF figures retain the IMF's [data terms](https://www.imf.org/en/about/copyright-and-terms); this limited noncommercial comparison extract does not relicense them.

Recommended review decision: approve the denominator/coverage definition, correct affected claims in the registry and manuscript as applicable, then regenerate the book in one coherent branch. If making a marker-only release instead, leave the 2024 and historical figures labeled with their old vintages, update both live mastheads, the front matter, the present-day marker table, and all four generated editions together. Distinguish the prior April correction in the colophon from the new October marker. Neither approach requires changing the scenario coda by default. The author reviews the direction-sensitive changes before a canonical merge, edition tag, or deployment.
