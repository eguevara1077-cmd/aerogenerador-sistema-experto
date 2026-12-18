# Scientific uncertainty and multi-station validation

Objective: quantify how wrong the engine's wind/energy estimates can be, validate them against
measured wind at several stations, and report energy as a range (P50/P90) instead of one number.
Branch: `feat/incertidumbre-validacion`. Delivery: work-unit commits, PR at the end (push/merge: user).
Test runner: `cd analisis && python -m unittest` (stdlib; network-free tests with stubs).

## Specs
- S1: Validation data: measured hourly wind from NOAA ISD-Lite (public, no key,
  `https://noaa-isd-pds.s3.amazonaws.com/isd-lite/data/<year>/<USAF>-<WBAN>-<year>.gz`) for the
  Ecuador stations that pass an objective coverage filter in 2022-2024: >= 50 % of hours each year
  and >= 20 distinct UTC hours (no diurnal bias). Result of the scan (2026-12-18): Quito-Tababela
  840725, Guayaquil 842030, Manta 841170, Latacunga 841230, Cuenca 842390.
- S2: Reanalysis bias: for each station compare the measured 10 m mean (2022-2024) with ERA5
  (same years, 10 m) and NASA POWER (10 m climatology); report the ratio measured/model per
  station and its spread. Replaces the single-point Miraval factor as the regional evidence.
- S3: Weibull shape: measured k per station, and the energy error of the "mean only" shortcut
  (Rayleigh k = 2 and thesis k = 0.94*sqrt(V)) against the hour-by-hour energy of the measured
  series with real power curves.
- S4: Interannual variability: standard deviation of the yearly mean wind (stations and ERA5).
- S5: Uncertainty model: combine independent components (wind resource, interannual, Weibull
  shape, power curve/density, losses) as sigma_total = sqrt(sum sigma_i^2) on energy, using the
  AEP sensitivity to wind speed; report P50, P75, P90 (normal approximation, P90 = P50 - 1.2816
  sigma). Each component and its source is visible in the output.
- S6: CLI: `python -m aerogenerador validar-estaciones` reproduces S2-S4 and writes the evidence
  table `datos/validacion_estaciones.csv`; uncertainty appears in the user-facing energy outputs.
- S7: Docs: method, components, validated numbers and limits (ANALISIS.md + READMEs).
- User request (L1): "analiza y continuamos con lo cientifico: incertidumbre y validación".

## Tasks
| ID | Specs | Route | Status | Commit |
|---|---|---|---|---|
| T1 | S1 | inline | done | (adapter commit) |
| T2 | S2-S4, S6 (validation) | inline | done | (validation commit) |
| T3 | S5 | inline | pending | |
| T4 | S5, S6 (user outputs) | inline | pending | |
| T5 | S7 | inline | pending | |

Route evidence: sequential units that depend on each other (T2 needs T1, T3 calibrates from T2),
so no parallel-writer reason; all inline.

## Log
- L1 (2026-12-18): "analiza y continuamos con lo cientifico: incertidumbre y validación"
- L2: Previous review of the project named uncertainty and validation as the main remaining gap
  (single station Miraval 1999; Rayleigh k=2 assumption; single-number energy).
- L3: NOAA ISD moved from ncei.noaa.gov/pub (301) to the public S3 bucket noaa-isd-pds.
  40 Ecuador stations active 2015-2024; only 5 pass S1 coverage (others are 3-hourly or
  daytime-only, which biases means).
- L4: Validation result (5 stations, 2022-2024), median [min, max]: measured/ERA5 1.59 [1.24, 1.95];
  measured/NASA POWER 0.81 [0.71, 1.65] (no consistent sign); measured k 1.61 [1.35, 2.31]
  (sierra 1.35-1.61, coast 2.19-2.31); ERA5 k 1.96 [1.46, 2.60]; interannual CV 5 % [1, 10];
  energy error of mean-only shortcuts: k=2 -21.5 % [-52, +15], thesis k -1.8 % [-22, +33],
  measured k -3.2 % [-8, +2], ERA5 k -16 % [-21, +17]. Evidence: datos/validacion_estaciones.csv.
