"""Indicadores de concordancia energética de A3."""
import numpy as np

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
        "pearson": np.nan if np.ptp(observed)==0 or np.ptp(predicted)==0 else np.corrcoef(observed, predicted)[0, 1],
    }
