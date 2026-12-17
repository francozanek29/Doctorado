"""Acondicionamiento de observaciones IEM y Meteostat hasta 2016."""
from pathlib import Path
import numpy as np
import pandas as pd
ROOT = Path(__file__).resolve().parent
ZONE = "Etc/GMT+3"
OBS_SOURCES = {"isd_lite", "metar", "metar_legacy", "synop", "synop_legacy", "dwd_poi"}

def vapor(t):
    return 17.625 * t / (243.04 + t)

def prepare(end="2016-12-31 23:00"):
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
