"""
Energy uncertainty: P90 / P50 / P10, calibrated with measured wind at several stations
(herramientas/validar_estaciones.py -> datos/evidencia_validacion.csv).

Validation findings that drive the model (5 Ecuador stations, NOAA ISD 2022-2024, statistics
balanced by hour of the day so stations that miss calm night hours are not biased upwards):
  - ERA5 underestimates the measured 10 m wind at every station, more in the highlands
    (measured/ERA5 = 1.58-1.73) than on the coast (1.23-1.54): the reanalysis wind is corrected
    by a REGIONAL factor (geometric mean of the region's stations).
  - Assuming Rayleigh (k = 2) when only the mean wind is known errs by -55 % to +15 % in energy:
    measured k is ~1.4 in the highlands and ~2.25 on the coast, so k is set by region.

Method (checked by leave-one-out cross-validation: the measured energy fell inside the 80 %
range [P90, P10] in 16 of 20 station-turbine cases, i.e. the nominal 80 %; the 4 misses are Manta,
whose factor is below every other station's, so the remaining ones cannot anticipate it):
  - Wind uncertainty is multiplicative (log space). A region with >= 3 stations uses its own
    spread of ln(factor); with fewer, the spread of ALL stations (which also contains the
    differences between regions, so it is wider). It is inflated by sqrt(1 + 1/n) to predict a
    NEW site, with a one-sided Student-t quantile because it comes from very few stations.
  - Energy is evaluated at the wind quantiles themselves (energy grows ~ v^2-v^3, so the range is
    asymmetric: the upside is wider).
  - Weibull shape (k +/- sigma_k) and power curve/density (5 %) are added in quadrature on ln E.
"""
import statistics
from dataclasses import dataclass, field
from functools import lru_cache
from math import exp, log, sqrt

from ..datos import locales

ALTITUD_SIERRA_M = 1500.0   # validation stations: highlands 2400-2806 m, coast 6-15 m
SIGMA_CURVA = 0.05          # power curve + density correction (relative)
SIGMA_MEDICION = 0.03       # calibrated cup anemometer, for measured hourly series
MIN_ESTACIONES_DISPERSION = 3  # a region needs this many stations to estimate its own spread
Z90 = 1.2816                # normal one-sided 90 % quantile
# One-sided 90 % Student-t quantiles by degrees of freedom (beyond the table -> normal).
_T90 = {1: 3.078, 2: 1.886, 3: 1.638, 4: 1.533, 5: 1.476, 6: 1.440, 7: 1.415, 8: 1.397,
        9: 1.383, 10: 1.372, 15: 1.341, 20: 1.325, 30: 1.310}


def t90(grados_libertad: int) -> float:
    if grados_libertad < 1:
        raise ValueError("se necesitan al menos 1 grado de libertad")
    claves = [g for g in sorted(_T90) if g <= grados_libertad]
    return _T90[claves[-1]] if grados_libertad <= max(_T90) else Z90


@dataclass(frozen=True)
class Calibracion:
    factor_era5: dict = field(default_factory=dict)   # region -> geometric mean measured/ERA5
    n_region: dict = field(default_factory=dict)      # region -> number of stations
    sigma_ln_factor: dict = field(default_factory=dict)  # region -> sd of ln(measured/ERA5)
    k: dict = field(default_factory=dict)             # region -> median measured k
    sigma_k: float = 0.0           # pooled within-region sd of k
    grados_libertad: dict = field(default_factory=dict)  # region -> degrees of freedom of its sd
    cv_interanual: float = 0.05    # median coefficient of variation of yearly means
    n_estaciones: int = 0


def _pooled_sd(grupos: dict[str, list[float]]) -> tuple[float, int]:
    residuos = [x - statistics.mean(xs) for xs in grupos.values() for x in xs]
    gl = len(residuos) - len(grupos)
    return (sqrt(sum(r * r for r in residuos) / gl) if gl > 0 else 0.0), gl


def calibrar(filas: list[dict]) -> Calibracion:
    """Calibration from evidence rows (fields factor_era5, region, k_medido, cv_interanual)."""
    regiones = sorted({f["region"] for f in filas})
    ln_f = {r: [log(float(f["factor_era5"])) for f in filas if f["region"] == r] for r in regiones}
    ks = {r: [float(f["k_medido"]) for f in filas if f["region"] == r] for r in regiones}
    todos = [x for v in ln_f.values() for x in v]
    sigma_ln, gl = {}, {}
    for r, v in ln_f.items():
        propia = len(v) >= MIN_ESTACIONES_DISPERSION
        muestra = v if propia else todos
        sigma_ln[r] = statistics.stdev(muestra) if len(muestra) > 1 else 0.0
        gl[r] = max(len(muestra) - 1, 1)
    sigma_k, _ = _pooled_sd(ks)
    return Calibracion(
        factor_era5={r: exp(statistics.mean(v)) for r, v in ln_f.items()},
        n_region={r: len(v) for r, v in ln_f.items()},
        sigma_ln_factor=sigma_ln, k={r: statistics.median(v) for r, v in ks.items()},
        sigma_k=sigma_k, grados_libertad=gl,
        # single-year stations have an unknown CV (empty in the CSV): left out of the median
        cv_interanual=statistics.median(float(f["cv_interanual"]) for f in filas
                                        if f["cv_interanual"] not in ("", None)),
        n_estaciones=len(filas))


@lru_cache(maxsize=None)
def calibracion() -> Calibracion:
    """Calibration read once from datos/evidencia_validacion.csv."""
    return calibrar(locales.leer_validacion())


def region(altura_m: float) -> str:
    return "sierra" if altura_m >= ALTITUD_SIERRA_M else "costa"


def k_regional(altura_m: float, cal: Calibracion | None = None) -> tuple[float, float]:
    """(k, sigma_k) for a site where only the mean wind is known."""
    cal = cal or calibracion()
    return cal.k[region(altura_m)], cal.sigma_k


def correccion_era5(altura_m: float, cal: Calibracion | None = None) -> dict:
    """Regional factor to apply to ERA5 wind, and the log-space spread and t quantile to use
    for a NEW site (prediction, not just the spread of the calibration stations)."""
    cal = cal or calibracion()
    reg = region(altura_m)
    return {"region": reg, "factor": cal.factor_era5[reg],
            "sigma_ln": cal.sigma_ln_factor[reg] * sqrt(1 + 1 / cal.n_region[reg]),
            "t": t90(cal.grados_libertad[reg])}


def sigma_viento_medido(anios: float, cal: Calibracion | None = None) -> float:
    """Log-space wind uncertainty of a measured series of `anios` years: anemometer plus how
    far a short record can be from the long-term mean (interannual CV / sqrt(years))."""
    cal = cal or calibracion()
    return sqrt(SIGMA_MEDICION ** 2 + (cal.cv_interanual / sqrt(max(anios, 1e-9))) ** 2)


def rango_energia(energia, v50: float, k: float, sigma_ln_v: float, t: float = Z90,
                  sigma_k: float = 0.0, sigma_curva: float = SIGMA_CURVA) -> dict:
    """P90/P50/P10 of the annual energy. `energia(v, k)` returns the energy for mean wind v and
    Weibull shape k. The wind quantiles are propagated through the energy function itself."""
    p50 = energia(v50, k)
    if p50 <= 0:
        return {"p50": 0.0, "p90": 0.0, "p10": 0.0, "t": t,
                "componentes": {"viento_baja": 0.0, "viento_alta": 0.0, "forma_k": 0.0,
                                "curva_densidad": sigma_curva}}
    e_baja = energia(v50 * exp(-t * sigma_ln_v), k)
    e_alta = energia(v50 * exp(t * sigma_ln_v), k)
    # equivalent log-space sigmas of the wind component, below and above the median
    viento_baja = (log(p50) - log(e_baja)) / t if e_baja > 0 else float("inf")
    viento_alta = (log(e_alta) - log(p50)) / t
    forma = 0.0
    if sigma_k:
        e_k1, e_k2 = energia(v50, k + sigma_k), energia(v50, max(k - sigma_k, 0.5))
        if e_k1 > 0 and e_k2 > 0:
            forma = abs(log(e_k1) - log(e_k2)) / 2
    otros = sigma_curva ** 2 + forma ** 2
    p90 = 0.0 if viento_baja == float("inf") else p50 * exp(-t * sqrt(viento_baja ** 2 + otros))
    p10 = p50 * exp(t * sqrt(viento_alta ** 2 + otros))
    return {"p50": p50, "p90": p90, "p10": p10, "t": t,
            "componentes": {"viento_baja": viento_baja, "viento_alta": viento_alta,
                            "forma_k": forma, "curva_densidad": sigma_curva}}
