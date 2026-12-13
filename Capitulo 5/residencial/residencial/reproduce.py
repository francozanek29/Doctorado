"""Recalcula la tabla de errores de ASAI 2019 desde su tabla de resultados."""
import numpy as np
import pandas as pd
from weather import ROOT

def metrics(observed, predicted):
    observed, predicted = np.array(observed), np.array(predicted)
    error = predicted - observed
    rmse = np.sqrt(np.mean(error ** 2))
    return {
        "hist_gwh": observed.sum(), "sim_gwh": predicted.sum(),
        "rmse_gwh": rmse, "nrmse_pct": 100*rmse/observed.mean(),
        "mae_gwh": abs(error).mean(), "mape_pct": 100*np.mean(abs(error)/observed),
        "sesgo_sim_menos_obs_pct": 100*error.sum()/observed.sum(),
        "r2_predictivo": 1 - sum(error**2)/sum((observed - observed.mean())**2),
        "pearson": np.corrcoef(observed, predicted)[0, 1],
    }

def reproduce():
    data = pd.read_csv(ROOT / "data/edesa_tabla_publicada.csv")
    results = pd.DataFrame({year: metrics(data[year], data.simulado_publicado_gwh)
                            for year in ("2014", "2015", "2016")}).T
    np.testing.assert_array_equal(results.rmse_gwh.round(2), [12.77, 8.05, 2.90])
    np.testing.assert_allclose(results.sim_gwh, 938.10, rtol=0, atol=1e-10)
    results.index.name = "anio"
    results.to_csv(ROOT / "results/reproduccion_asai2019.csv")
    print(results.to_string())

if __name__ == "__main__":
    reproduce()
