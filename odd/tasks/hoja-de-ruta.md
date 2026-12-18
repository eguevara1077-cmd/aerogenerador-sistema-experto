# Roadmap: better station data (diurnal bias) and web tests in CI

Objective: carry out the README roadmap. (1) Station data: no new NOAA station qualifies, but two
current ones are biased by missing night hours -> fix the method. (3) Web interface tests in CI.
(2) Single engine (Pyodide) stays deferred (reasons in README).
Branch: `feat/hoja-de-ruta`. Test runner: `cd analisis && python -m unittest`; web: Node + Chrome.

## Specs
- S1: Coverage filter per station-YEAR: a year is usable only if EVERY hour of the day (UTC) has
  a reading on >= 15 % of its days, and >= 50 % of all hours. A station is kept with >= 1 usable
  year. (Replaces ">= 20 distinct UTC hours", which let Latacunga/Cuenca in with nights missing on
  66-80 % of days.)
- S2: Hour-balanced statistics over the usable years: mean = average of the 24 hourly means;
  Weibull k and hourly energy truth weight each reading by 1 / (readings at its hour), so every
  hour of the day weighs the same. Report the sampling bias (simple vs balanced mean).
- S3: ERA5 is compared over exactly the usable years of each station.
- S4: Recalibrate (evidence table, web data), re-run the leave-one-out check and report it
  honestly; update docs (ANALISIS table and numbers, README, CHANGELOG).
- S5: Web interface tests run in CI (headless Chrome), covering the offline features: design,
  energy range, park, HTML escaping, catalog, mobile layout, no JS exceptions.
- User request (L1): "continúa con la hoja de ruta".

## Tasks
| ID | Specs | Route | Status | Commit |
|---|---|---|---|---|
| T1 | S1-S3 | inline | done | (method commit) |
| T2 | S4 | inline | done | (recalibration commit) |
| T3 | S5 | inline | done | (web CI commit) |

Route evidence: T2 depends on T1; T3 independent but small; single writer, inline.

## Log
- L1 (2026-12-18): "continúa con la hoja de ruta"
- L2: Scan with an unbiased criterion (all 8 synoptic hours on >= 60 % of days): no new station.
  Per-hour coverage 2022-2024: Quito 91-96 %, Guayaquil 89-92 %, Manta 73-74 %, Latacunga
  10-27 %, Cuenca 92 % (2022) / 8 % / 1 %. Sampling bias of the simple mean: Latacunga +13.5 %,
  Cuenca +10.2 %, others < 1 % -> the sierra ERA5 factor (1.75) was inflated.
- L3: Recalibrated (hour-balanced): sierra factor 1.63, coast 1.37; k sierra 1.38, coast 2.24.
  LOO with pooled spread fell to 12/20 (coast ranges too narrow, coast heterogeneous); rule
  ">= 3 stations for own spread, else spread of all stations" -> 16/20 = nominal 80 % of [P90, P10];
  misses are all Manta (factor below every other station). Earlier 20/20 was partly the bias.
- L4: Web test in CI (headless Chrome, external requests blocked): 11/11 locally x3; detects a
  simulated XSS regression. Single engine (Pyodide) remains deferred.
