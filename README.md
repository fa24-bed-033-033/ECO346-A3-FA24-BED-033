# ECO346 Assignment 3 — Solar power across the world

**Registration:** FA24-BED-033 · **Language:** Python (geopandas, matplotlib)
**Focus country:** N = 33, k = ((33 − 1) mod 217) + 1 = **33** → row 33 of `countries.csv` = **Canada (CAN)**

All files are read directly from `https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/`.
Run from the repository root: `python code/a3_solar.py` (needs `geopandas`, `matplotlib`, `pandas`, `numpy`).
The script prints every number below and saves them in `code/results.txt`; maps are saved as SVG in `figures/`.

---

## Question 1 — Joining data to a world map

**1.1** After keeping 2023, dropping missing `solar_share_elec`, and removing rows whose `iso_code` is empty or starts with `OWID_`: **210 countries** remain.

**1.2** Map units (out of 177) that receive a value:

| Key | Units with a value |
|---|---|
| ISO_A3 | 167 |
| ISO_A3_EH | **169** (best) |
| ADM0_A3 | 167 |

**1.3** Anti-joins on `ISO_A3_EH`:

*Map units with no value (excluding Antarctica): 7* — French Southern and Antarctic Lands, Kosovo, Lesotho, Northern Cyprus, Somaliland, Ukraine, Western Sahara.

*Data rows with no map unit: 41* — American Samoa, Antigua and Barbuda, Aruba, Bahrain, Barbados, Bermuda, British Virgin Islands, Cape Verde, Cayman Islands, Comoros, Cook Islands, Dominica, Faroe Islands, French Guiana, French Polynesia, Gibraltar, Grenada, Guadeloupe, Guam, Hong Kong, Kiribati, Macao, Maldives, Malta, Martinique, Mauritius, Montserrat, Nauru, Reunion, Saint Helena, Saint Kitts and Nevis, Saint Lucia, Saint Pierre and Miquelon, Saint Vincent and the Grenadines, Samoa, Sao Tome and Principe, Seychelles, Singapore, Tonga, Turks and Caicos Islands, United States Virgin Islands.

*Explanation (77 words):* In Natural Earth, France and Norway carry the placeholder `-99` in ISO_A3, because their polygons also include overseas or Arctic territories that do not fit one clean country code. Their real codes (FRA, NOR) are kept in ISO_A3_EH, which is why that key matches two more units. Most unmatched data rows are islands and microstates, because a 1:110m map is too coarse to draw them, so no polygon exists to receive their values.

**1.4** Canada's 2023 solar share is **1.31%**. Canada **has a map unit** after the join (ISO_A3_EH = CAN), so it is coloured on the map.

**1.5** Map: [`figures/q1_solar_share_2023_equal_earth.svg`](figures/q1_solar_share_2023_equal_earth.svg) — Equal Earth (EPSG:8857), Antarctica omitted, sequential YlOrRd palette, no-data units in gray.

![Q1](figures/q1_solar_share_2023_equal_earth.svg)

---

## Question 2 — Projections change what a map says

**2.1** Share of total land area by continent (all units except Antarctica), %:

| Continent | Web Mercator (EPSG:3857) | Equal Earth (EPSG:8857) |
|---|---|---|
| Asia | 14.4 | 23.1 |
| Africa | 10.2 | 22.2 |
| North America | 34.6 | 18.1 |
| Europe | 31.1 | 17.1 |
| South America | 6.4 | 13.2 |
| Oceania | 3.3 | 6.3 |
| Seven seas (open ocean) | 0.0 | 0.0 |

**2.2** Side-by-side maps: [`figures/q2_mercator_vs_equal_earth.svg`](figures/q2_mercator_vs_equal_earth.svg)

![Q2](figures/q2_mercator_vs_equal_earth.svg)

**2.3** *(82 words)* A choropleth should use an equal-area projection such as Equal Earth. Readers judge a choropleth by how much of the page each colour covers, so area must be honest. Web Mercator stretches land towards the poles: Europe takes 31.1% of the drawn area there but only 17.1% under Equal Earth, while Africa shrinks to 10.2% instead of 22.2%. On a Mercator map Europe's high solar shares look far more widespread than Africa's, purely because of the projection, not the data.

---

## Question 3 — Mapping change

**3.1** Change in solar share, 2023 minus 2013 (percentage points):

- Countries with a value in both years: 210; **on the map with a change: 169**
- **Falls: 1** (Slovakia, −0.004 pp: 2.070% → 2.066%). 20 countries show exactly 0 change; 148 rose.
- **Largest increase on the map: Palestine, +40.00 pp** (0.00% → 40.00%). *(Among all data rows the largest is Cook Islands, +50.00 pp, but it has no map unit.)*
- **Canada: +1.08 pp** (0.23% → 1.31%).

**3.2** I chose a **sequential** palette (Oranges, classed). Map: [`figures/q3_change_2013_2023_sequential.svg`](figures/q3_change_2013_2023_sequential.svg)

![Q3](figures/q3_change_2013_2023_sequential.svg)

**3.3** *(75 words)* Change has a natural midpoint at zero, but these data sit almost entirely on one side of it: 148 of 169 countries rose, 20 did not move, and only Slovakia fell, by a trivial 0.004 points. A sequential palette spends all its shades on telling small rises from large ones. A diverging palette would reserve half its colours for falls that do not exist, leaving one blue country and washing most rises out near white.

---

## Bonus — Dorling cartogram

Map: [`figures/bonus_dorling_cartogram_2023.svg`](figures/bonus_dorling_cartogram_2023.svg) (one circle per country, area ∝ 2023 population from `wdi_multi.csv`, coloured by 2023 solar share; Dorling layout computed in the script).

![Bonus](figures/bonus_dorling_cartogram_2023.svg)

*(69 words)* The area map is dominated by large, thinly populated countries such as Russia, Canada and Australia, so the bright colours of Australia, Chile and Namibia stand out. The cartogram instead shows where people live: India, China and Pakistan, each around 6–7% solar, fill most of the picture, while populous Indonesia and Nigeria sit below 0.3%. The population-weighted average (4.98%) is close to the simple country average (4.80%).

---

*AI assistance: drafted with Claude; all code, numbers and text reviewed by the student.*
