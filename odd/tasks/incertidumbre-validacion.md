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
- S5: Uncertainty model (decision L5: correct the central value AND give a range; method per L6):
  - Calibration is read from `datos/evidencia_validacion.csv` (single source; re-running
    `validar-estaciones` recalibrates, and only rewrites it when every station succeeded).
  - ERA5 wind factor by REGION (sierra: altitude >= 1500 m; costa: below) = geometric mean of the
    region's measured/ERA5; Weibull k by region = median measured k.
  - Wind uncertainty in log space: pooled within-region sd of ln(factor) x sqrt(1 + 1/n) (new
    site), one-sided Student-t quantile (few stations). Energy evaluated at the wind quantiles
    (asymmetric); Weibull shape (k +/- sigma_k, pooled) and power curve/density (5 %) added in
    quadrature on ln E.
  - Report P90 / P50 / P10 and each component.
- S6: CLI `validar-estaciones` writes the evidence table (done). `clima`: wind = ERA5 x factor
  (raw ERA5 and NASA POWER still shown), regional k, and energy P50/P75/P90 of the recommended
  turbine. Web: "Resolver por coordenadas" uses the corrected ERA5 wind; site energy by power
  curve uses Weibull with the regional k instead of Rayleigh k = 2 when there is no hourly data,
  and shows P50/P90; same numbers as Python (parity tests).
- S7: Docs: method, components, validated numbers and limits (ANALISIS.md + READMEs).
- User request (L1): "analiza y continuamos con lo cientifico: incertidumbre y validación".

## Tasks
| ID | Specs | Route | Status | Commit |
|---|---|---|---|---|
| T1 | S1 | inline | done | (adapter commit) |
| T2 | S2-S4, S6 (validation) | inline | done | (validation commit) |
| T3 | S5 (domain model + calibration) | inline | done | (model commit) |
| T4 | S6 CLI clima | inline | done | (clima commit) |
| T4b | S6 web + parity | inline | done | (web commit) |
| T5 | S7 | inline | done | (docs commit) |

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
  measured k -3.2 % [-8, +2], ERA5 k -16 % [-21, +17]. Evidence: datos/evidencia_validacion.csv.
- L5 (2026-12-18, user decision): "Corregir y dar rango (Recomendado)": central value corrected
  (ERA5 x factor, k by region), raw values still shown, P50/P90 range from the measured spread;
  documented as based on 5 stations.
- L6: First (linear-normal, global factor) model failed leave-one-out: measured energy inside
  [P90, P10] in only 12/20 station-turbine cases. Variants: global factor + log-t 16/20 (P50 -27 %);
  REGIONAL factor (sierra 1.75 / costa 1.38, geometric means) + pooled log spread x sqrt(1+1/n) +
  Student t + energy at wind quantiles: 20/20, P50 median error +2 % [-55 %, +103 %]. Adopted;
  S5 amended accordingly (P90/P50/P10 instead of P75; regional factor instead of single median).
- L7: Web: coordinates -> ERA5 x regional factor (Loja: raw 3.22 -> 5.65 m/s), synthetic histogram
  Weibull with regional k, P90/P50/P10 shown; assistant (Python and web chat) uses regional k too
  (Otavalo 5 m/s, Bergey 10: Python 12,383 kWh [6,986-19,491], web 12,388 [6,980-19,512]).
  Utility-scale path (Villonaco) keeps k = 2: validated against real production (59 GWh), while
  the regional k comes from low-wind airport stations (documented limit).
- L8: Closed. 133 tests green on Python 3.11 and 3.12; browser check 18/18. Push/PR/merge: user.
- L9: Review of PR #7 (approved, non-blocking): partial validation runs no longer overwrite the calibration; atomic NOAA cache with re-download of corrupt files; coverage filter applied per year; validation uses diseno_fisico.funcion_energia; CSVs renamed estaciones_noaa.csv (input) / evidencia_validacion.csv (generated). Evidence table unchanged byte for byte.
