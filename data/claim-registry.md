# Claim registry

*A ruler-labeled, source-aware registry of public macro-historical claims about national
economic weight — and this project's verdict on each. The essay began as a response to claims
from a Stephen Kotkin / Hoover* Uncommon Knowledge *conversation; this registry generalises that
into a standing "public correction engine": any claim of the form "country X is Y% of world
GDP" can be entered, labeled by ruler, and adjudicated against a dated source.*

*This file is the human-readable registry; the same rows live as structured data in `data.py`'s
`AUDIT` field and can be exported to `claims.csv` for machine use. Seeded 2026-06-01 from the
eighth-edition audit table.*

## Schema

Each claim carries: `claim_id` · `claim_text` · `source` · `date` · `entity` · `period` ·
**`ruler_required`** (nominal / PPP / population / multiplier / bloc) · `dataset` ·
`latest_value` · **`verdict`** · `notes` · `last_checked`.

The non-negotiable field is **`ruler_required`**: no claim is adjudicated without naming the
ruler it implicitly uses. A claim true on one ruler is routinely false on another — that is the
whole point of the project.

---

## Maintained entries (seeded by the eighth-edition audit)

### KOTKIN-US-25 · "The US is ~25% of world GDP since ~1880"
- **ruler:** nominal current-US-dollar · **dataset:** historical reconstructions; WDI 11 November 2026, official world aggregate · **last_checked:** 2026-11-29
- **verdict — Holds as an order of magnitude.** The matched WDI endpoints are 25.94% (1990) and 26.24% (2024), up 0.30 percentage points. The earlier edition showed a small decrease on a different source and denominator; both descriptions are near a quarter. In 2024 the constant-2021 PPP share was 14.78%.

### POSTWAR-PEAK-50 · "The postwar peak of ~50% was the anomaly"
- **ruler:** both (nominal vs PPP) · **dataset:** Maddison / WDI · **last_checked:** 2026-06
- **verdict — Holds, and is more ruler-dependent than it sounds.** ~50% nominal in 1945 (a
  rubble artifact), ~40% nominal by 1960, but only ~27% on PPP around 1950. The "anomaly"
  framing is exactly right.

### JAPAN-18-4 · "Japan went from ~18% to ~4% of world GDP"
- **ruler:** nominal current-US-dollar and separately constant-2021 PPP · **dataset:** WDI 11 November 2026, official world aggregate · **last_checked:** 2026-11-29
- **verdict — Holds for market weight, not a measure of real-output collapse.** Nominal share peaked at 18.19% in 1994 and reached 3.75% in 2024. On constant-2021 PPP the share peaks at 7.66% in 1991 and reaches 3.38% in 2024. Current-PPP gives a separate 1991 peak of 8.60%; it is not the series plotted.

### EUROPE-30-17 · "Europe (incl. UK) went from ~30% (1992) to ~17%"
- **ruler:** mixed · **dataset:** WDI 11 November 2026, official world aggregate and fixed EU-27 plus UK · **last_checked:** 2026-11-29
- **verdict — Roughly holds, but blended.** The earlier “~30%” is nominal. In 2024 EU-27 plus UK accounted for 20.77% nominal and 16.17% on constant-2021 PPP. The fixed bloc is not all of Europe or the historical Western Europe grouping.

### CHINA-40-PRE1800 · "China was ~40% of world output before the 1800s"
- **ruler:** PPP · **dataset:** Maddison / Bairoch · **last_checked:** 2026-06
- **verdict — High-end estimate.** Maddison's GDP peak for China is closer to a third (~33% in
  1820). The bigger "~⅓–40%" figure is often the *manufacturing* share (Fig 03), not GDP.
  Contested on level and timing.

### US-5POP-25GDP · "The US is 5% of population but 25% of GDP"
- **ruler:** nominal and PPP multipliers · **dataset:** WDI 11 November 2026, official world aggregates · **last_checked:** 2026-11-29
- **verdict — Holds as a rough shorthand.** In 2024 the US was 4.18% of WDI world population, with multiples of 6.28 nominal and 3.54 constant-2021 PPP.

### INDIA-OMITTED · "India is left out of the story"
- **ruler:** nominal rank, constant-2021 PPP and multiplier · **dataset:** Maddison-style estimate; November 2026 WDI; October 2026 IMF WEO · **last_checked:** 2026-11-29
- **verdict — The omission.** India was ~24% of estimated world GDP in 1700. In 2024, WDI shows 3.37% nominal, 7.84% constant-2021 PPP, and a 0.44 PPP multiplier. The old “fourth-largest in 2025” statement does not hold in the refreshed data: India was sixth among reporting individual economies in both WDI (186 economies) and the WEO 2025 column (195, with India's entry on a fiscal-year basis). The October WEO projects fourth in 2027; that is not an observed rank.

---

## How to add a claim (for future sessions / contributors)

1. Assign a `claim_id` (`SOURCE-ENTITY-SHORT`). Quote the `claim_text` verbatim.
2. **Name the `ruler_required`** — the single most important field. If the claim is ambiguous
   between rulers, say so and adjudicate each.
3. Cite the `dataset` and a dated `latest_value` from `docs/source-research.md` (never from
   memory).
4. Write a `verdict` that leads with Holds / Misleading / False / Contested, then the ruler
   reason.
5. Update `data.py`'s `AUDIT` field so the registry and the rendered audit table stay in sync;
   re-run the consistency suite; rebuild.
6. Set `last_checked` and commit.

*A claim's verdict can change as data is revised — that is expected. Update the `latest_value`
and `last_checked`, keep the history.*
