"""Microsimulación horaria reducida a partir de frecuencias de equipamiento."""
import argparse
import hashlib
import json
import time

import numpy as np
import pandas as pd

from reproduce import metrics
from weather import ROOT, CAL, Bootstrap, prepare, standard_years

COUNTS = np.array([160570, 116964, 13382, 7765, 1319])
UPPER = np.array([192., 500., 700., 1400., np.inf])
LOWER = np.array([-np.inf, 192., 500., 700., 1400.])
CONFIG = pd.read_csv(ROOT / "data/equipos.csv")
SURVEY = pd.read_csv(ROOT / "data/encuesta_tablas_186_190.csv", keep_default_na=False)
KINDS = CONFIG.tipo.to_numpy()
KW = CONFIG.kw.to_numpy()
CONVERGENCE = [3000, 10000, 30000, 100000, 300000]
EDESA_LIMITS = {"sesgo_absoluto_pct": 5., "nrmse_pct": 10., "r2_min": 0.}

def distribution(encoded):
    counts = [tuple(map(int, item.split(":"))) for item in encoded.split(";")]
    values, weights = np.array(counts, dtype=float).T
    if (weights < 0).any() or weights.sum() <= 0 or len(set(values)) != len(values):
        raise ValueError(encoded)
    return values, np.cumsum(weights) / weights.sum(), int(weights.sum())

def validate_inputs():
    if len(SURVEY) != 310 or len(CONFIG) != 31 or SURVEY.duplicated(
            ["categoria", "equipo", "estacion"]).any():
        raise ValueError("Especificación de artefactos incompleta")
    for row in SURVEY.itertuples():
        _, _, count = distribution(row.cantidad)
        if count != row.n:
            raise ValueError(f"Cantidad sin cierre: {row}")
        owners = count - sum(int(v.split(":")[1]) for v in row.cantidad.split(";")
                             if v.startswith("0:"))
        if row.uso and distribution(row.uso)[2] != owners:
            raise ValueError(f"Uso sin cierre: {row}")
        kind = KINDS[CONFIG.equipo.to_list().index(row.equipo)]
        if owners and not row.uso and kind not in {"refrigerador", "lavado", "secado"}:
            raise ValueError(f"Faltan duraciones de propietarios: {row}")

def draw(encoded, u):
    values, cdf, _ = distribution(encoded)
    cdf[-1] = 1.0
    return values[np.searchsorted(cdf, u, side="right")]

def draw_homes(category, n, rng, rho=0.):
    # Un rango común liga inviernos y veranos sin atribuir microdatos longitudinales.
    u_count = rng.random((n, len(CONFIG)))
    u_use = rng.random((n, len(CONFIG)))
    if rho:
        from scipy.special import ndtr
        z=rng.standard_normal((n,1))*np.sqrt(rho)
        u_count,u_use=[ndtr(z+np.sqrt(1-rho)*rng.standard_normal(u_count.shape)) for _ in range(2)]
    homes = np.zeros((n, 2, len(CONFIG)), dtype=np.float64)
    strat = SURVEY.loc[SURVEY.categoria == category + 1].set_index(["estacion", "equipo"])
    for s, season in enumerate(("verano", "invierno")):
        counts = np.zeros_like(u_count)
        duration = np.zeros_like(u_use)
        for j, device in enumerate(CONFIG.itertuples()):
            row = strat.loc[(season, device.equipo)]
            counts[:, j] = draw(row.cantidad, u_count[:, j])
            if row.uso:
                scale = 1 / 60 if row.unidad.startswith("min") else 1
                duration[:, j] = scale * draw(row.uso, u_use[:, j])
            elif device.tipo == "refrigerador":
                duration[:, j] = device.parametro
            else:
                duration[:, j] = .55 * device.parametro
        wash = KINDS == "lavado"
        dry = KINDS == "secado"
        # Un secado requiere lavado. Se limitan los ciclos esperados de secado
        # al número esperado de lavados en la misma vivienda.
        wash_count = counts[:, wash].sum(axis=1)
        dry_count = counts[:, dry].sum(axis=1)
        dry_fraction = np.divide(np.minimum(wash_count, dry_count), dry_count,
                                 out=np.zeros(n), where=dry_count > 0)
        duration[:, dry] *= dry_fraction[:, None]
        homes[:, s] = counts * duration * KW
    return homes

def basis(index, weather, thresholds=(18., 30.), temperature_delta=0.):
    """Horas equivalentes de uso multiplicadas por el coeficiente individual."""
    if len(index) != len(weather) or not np.isfinite(weather).all():
        raise ValueError("Calendario meteorológico incompleto")
    t, rh = weather.T
    t = t + temperature_delta
    hour = index.hour.to_numpy() + .5
    day = index.dayofyear.to_numpy()
    month = index.month.to_numpy()
    season = np.isin(month, [4, 5, 6, 7, 8, 9]).astype(int)
    weekday = (index.dayofweek.to_numpy() < 5)
    phi = np.deg2rad(-24.85)
    decl = .409 * np.sin(2 * np.pi * day / 365 - 1.39)
    daylength = 24 / np.pi * np.arccos(-np.tan(phi) * np.tan(decl))
    solar_noon = 12 + (65.4833 - 45) / 15
    dark = np.abs(hour - solar_noon) > daylength / 2
    evening = (hour >= 17) & (hour < 24)
    morning = (hour >= 6) & (hour < 10)
    present = np.where(weekday, .35 + .65 * (morning | evening),
                       .55 + .45 * ((hour >= 8) & (hour < 24)))
    active = present * (.28 + .64 * ((hour >= 6) & (hour < 24)))
    kitchen = active * (.45 + .65 * (((hour >= 11) & (hour < 15)) |
                                    ((hour >= 19) & (hour < 23))))
    light = active * (.65 + .75 * dark)
    cool = np.clip((t - thresholds[1] + .035 * np.maximum(rh - 70, 0)) / 6., 0., 1.)
    heat = np.clip((thresholds[0] - t) / 10., 0., 1.)
    fan = np.clip((t - (thresholds[1] - 4)) / 6., 0., 1.)
    weights = {"activo": active, "cocina": kitchen, "luz": light,
               "frio": active, "calor": active, "ventilador": active,
               "lavado": active, "secado": active}
    dynamics = {"frio": cool, "calor": heat, "ventilador": fan,
                "luz": np.clip((24 - daylength) / 12., .85, 1.15)}
    matrix = np.zeros((len(index), 2, len(CONFIG)))
    for kind in set(KINDS):
        j = np.flatnonzero(KINDS == kind)
        if kind == "refrigerador":
            profile = np.clip(1 + .012 * (t - 20), .65, 1.28)
        else:
            raw = weights[kind]
            norm = raw.reshape(-1, 24).sum(axis=1).repeat(24)
            shape = raw / norm
            daily_max = shape.reshape(-1, 24).max(axis=1).repeat(24)
            light_multiplier = dynamics["luz"] if kind == "luz" else 1.
            alpha = np.minimum(1., (1 / (12 * light_multiplier) - 1 / 24)
                               / np.maximum(daily_max - 1 / 24, 1e-15))
            shape = 1 / 24 + alpha * (shape - 1 / 24)
            profile = shape * dynamics.get(kind, 1.)
        # Los equipos de uso activo declaran un máximo de 12 horas diarias.
        # Las curvas horarios conservan su energía programada y respetan potencia.
        if kind not in {"refrigerador", "lavado", "secado"} and np.max(profile) * 12 > 1 + 1e-12:
            raise ValueError(f"Perfil supera potencia nominal de {kind}")
        matrix[np.arange(len(index))[:, None], season[:, None], j] = profile[:, None]
    return matrix.reshape(len(index), -1)

def month_basis(index, b):
    return np.stack([b[index.month == month].sum(axis=0)
                     for month in range(1, 13)], axis=1)

