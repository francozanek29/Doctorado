"""Generador conjunto de temperatura y humedad para Salta Aero."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
ZONE = "Etc/GMT+3"  # Convención fija UTC−03 para conservar días de 24 horas.
CAL = pd.date_range("2001-01-01", periods=8760, freq="h")
MONTH = CAL.month.to_numpy().reshape(365, 24)[:, 0]
TRAIN = list(range(2000, 2016))
DEV = [2016, 2017, 2018]
TEST = list(range(2019, 2024))
OBS_SOURCES = {"isd_lite", "metar", "metar_legacy", "synop", "synop_legacy", "dwd_poi"}
LIMITS = {
    "monthly_t_bias": 1.5, "monthly_rh_bias": 10., "monthly_diurnal_rmse": 2.,
    "t_tail_error": 2.5, "rh_tail_error": 12., "joint_correlation_error": .15,
    "lag1_error": .08, "lag24_error": .15, "lag72_error": .20,
    "heating_degree_hours_rel": .20, "cooling_degree_hours_rel": .30,
    "fraction_heating_error": .08, "fraction_cooling_error": .04,
    "hot_humid_fraction_error": .035, "jump99_t_error": 2.,
    "daily_heating_spell95_error": 5., "daily_hot_spell95_error": 3.,
    "annual_heating_sd_ratio": 2.5, "annual_cooling_sd_ratio": 2.5,
}

def vapor(t):
    return 17.625 * t / (243.04 + t)

def prepare(end="2025-12-31 23:00"):
    raw = pd.concat([pd.read_csv(path, parse_dates=["valid"])
                     for path in sorted((ROOT / "data").glob("sasa_iem_*.csv"))])
    available = raw.loc[raw.tmpc.between(-20, 50) & raw.dwpc.between(-70, 45)
                        & (raw.dwpc <= raw.tmpc)].copy()
    available["rh"] = 100 * np.exp(vapor(available.dwpc) - vapor(available.tmpc))
    available["time"] = available.valid.dt.round("h")
    available["offset"] = (available.valid - available.time).abs()
    iem = (available.sort_values(["offset", "valid"]).drop_duplicates("time")
           .set_index("time")[["tmpc", "rh"]].rename(columns={"tmpc": "t"}))
    met = pd.read_csv(ROOT / "data/sasa_meteostat_subset.csv.gz")
    met["time"] = pd.to_datetime(met[["year", "month", "day", "hour"]])
    met = met.loc[met.temp_source.isin(OBS_SOURCES) & met.rhum_source.isin(OBS_SOURCES)
                  & met.temp.between(-20, 50) & met.rhum.between(0, 100)]
    met = met.set_index("time")[["temp", "rhum"]].rename(columns={"temp": "t", "rhum": "rh"})
    idx = pd.date_range("2000-01-01", end, freq="h", tz=ZONE)
    utc = idx.tz_convert("UTC").tz_localize(None)
    grid = iem.combine_first(met).reindex(utc)
    grid.index = idx
    src_iem = iem.reindex(utc).t.notna().to_numpy()
    src_met = grid.t.notna().to_numpy() & ~src_iem
    gaps = grid.t.isna()
    runs = gaps.groupby((gaps != gaps.shift()).cumsum()).transform("sum")
    filled = grid.interpolate(method="time", limit_area="inside")
    filled.loc[gaps & (runs > 3)] = np.nan
    frame = filled.assign(original=~gaps, iem=src_iem, meteostat=src_met)
    coverage = frame.groupby(frame.index.year).agg(
        horas=("t", "size"), iem=("iem", "sum"), meteostat=("meteostat", "sum"),
        observadas=("original", "sum"), utilizables=("t", "count"))
    return frame, coverage

def standard_years(frame, years, observed_only=False):
    output = []
    for year in years:
        data = frame.loc[frame.index.year == year]
        data = data.loc[~((data.index.month == 2) & (data.index.day == 29))]
        values = data[["t", "rh"]].to_numpy(copy=True)
        if observed_only:
            values[~data.original.to_numpy()] = np.nan
        output.append(values.reshape(365, 24, 2))
    return np.array(output)

class Bootstrap:
    def __init__(self, donors, block):
        self.donors = donors
        self.block = block
        # Cada rejilla de días candidatos conserva la hora solar local y la estación.
        good = np.isfinite(donors).all(axis=(2, 3))
        self.candidates = []
        for start in range(0, 365, block):
            size = min(block, 365 - start)
            positions = np.arange(max(0, start - 12), min(365 - size, start + 12) + 1)
            okay = np.stack([good[:, i:i + size].all(axis=1) for i in positions], axis=1)
            y, j = np.where(okay)
            if not len(y):
                raise ValueError(f"Sin bloques completos de {size} días cerca de {start}")
            self.candidates.append((y, positions[j], size))

    def sample(self, count, seed):
        rng = np.random.default_rng(seed)
        pieces = []
        for year, start, size in self.candidates:
            selected = rng.integers(len(year), size=count)
            pieces.append(self.donors[year[selected, None],
                                     start[selected, None] + np.arange(size)])
        return np.concatenate(pieces, axis=1)

def corr(x, y):
    valid = np.isfinite(x) & np.isfinite(y)
    return float(np.corrcoef(x[valid], y[valid])[0, 1])

def heating(t):
    return np.maximum(18. - t, 0.)

def cooling(t):
    return np.maximum(t - 30., 0.)

def indicator(t, predicate):
    return np.where(np.isfinite(t), predicate, np.nan)

def spells(hourly, limit, warm):
    valid = np.isfinite(hourly).sum(axis=-1) >= 20
    daily = np.nanmean(np.where(valid[..., None], hourly, np.nan), axis=-1)
    if warm:
        daily = np.nanmax(np.where(valid[..., None], hourly, np.nan), axis=-1)
    active = (daily > limit if warm else daily < limit) & valid
    lengths = []
    for row in active:
        bounds = np.flatnonzero(np.diff(np.r_[False, row, False]))
        lengths.extend(bounds[1::2] - bounds[::2])
    return np.quantile(lengths, .95) if lengths else 0.

def compare(observed, sample):
    ot, oh = observed[..., 0], observed[..., 1]
    st, sh = sample[..., 0], sample[..., 1]
    groups = [(MONTH == m) for m in range(1, 13)]
    def monthly_diff(a, b):
        return max(abs(np.nanmean(a[:, m]) - np.nanmean(b[:, m])) for m in groups)
    def tail(a, b):
        return max(np.max(np.abs(np.nanquantile(a[:, m], [.05, .95])
                                 - np.nanquantile(b[:, m], [.05, .95]))) for m in groups)
    def lag(a, step):
        a = a.reshape(len(a), -1)
        return corr(a[:, :-step], a[:, step:])
    def sumannual(a):
        return sum(np.nanmean(a[:, m], axis=(1, 2)) * m.sum() * 24 for m in groups)
    def spread(a, b):
        ratio = np.std(sumannual(a), ddof=1) / np.std(sumannual(b), ddof=1)
        return max(ratio, 1 / ratio)
    def yearly_diff(a, b):
        return abs(np.mean(sumannual(a)) / np.mean(sumannual(b)) - 1)
    ot_flat, st_flat = ot.reshape(len(ot), -1), st.reshape(len(st), -1)
    output = {
        "monthly_t_bias": monthly_diff(st, ot),
        "monthly_rh_bias": monthly_diff(sh, oh),
        "monthly_diurnal_rmse": max(np.sqrt(np.mean((np.nanmean(st[:, m], axis=(0, 1))
                                        - np.nanmean(ot[:, m], axis=(0, 1))) ** 2)) for m in groups),
        "t_tail_error": tail(st, ot), "rh_tail_error": tail(sh, oh),
        "joint_correlation_error": max(abs(corr(st[:, m], sh[:, m]) -
                                           corr(ot[:, m], oh[:, m])) for m in groups),
        **{f"lag{k}_error": abs(lag(st, k) - lag(ot, k)) for k in (1, 24, 72)},
        "heating_degree_hours_rel": yearly_diff(heating(st), heating(ot)),
        "cooling_degree_hours_rel": yearly_diff(cooling(st), cooling(ot)),
        "fraction_heating_error": monthly_diff(st < 18, indicator(ot, ot < 18)),
        "fraction_cooling_error": monthly_diff(st > 30, indicator(ot, ot > 30)),
        "hot_humid_fraction_error": monthly_diff((st > 27) & (sh > 60),
                                               indicator(ot, (ot > 27) & (oh > 60))),
        "jump99_t_error": abs(np.nanquantile(abs(np.diff(st_flat)), .99) -
                              np.nanquantile(abs(np.diff(ot_flat)), .99)),
        "daily_heating_spell95_error": abs(spells(st, 15, False) - spells(ot, 15, False)),
        "daily_hot_spell95_error": abs(spells(st, 30, True) - spells(ot, 30, True)),
        "annual_heating_sd_ratio": spread(heating(st), heating(ot)),
        "annual_cooling_sd_ratio": spread(cooling(st), cooling(ot)),
    }
    return {key: float(value) for key, value in output.items()}

