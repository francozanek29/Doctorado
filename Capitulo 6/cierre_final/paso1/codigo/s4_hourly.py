"""Apply the existing hourly model to S4-2017, without changing supply."""
import json
import numpy as np
import hourly


def main():
    original_demand = np.array(hourly.DEMAND, dtype=float)
    annual_target = 440710.117
    hourly.DEMAND = original_demand * annual_target / original_demand.sum()
    reports = []
    for month in range(12):
        report, _ = hourly.evaluate(month, 'base')
        reports.append(report)
    fine = hourly.annual(reports, 'hourly')
    coarse = hourly.annual(reports, 'monthly')
    assert sum(hourly.HOURS) == 8760
    for result in (fine, coarse):
        assert abs(result['demand'] - annual_target) < 1e-6
        assert abs(result['available'] - 2588032.5) < 1e-5
        assert abs(result['renewable'] + result['conventional'] - annual_target) < 1e-6
    assert fine['cost'] >= coarse['cost'] - 1e-5
    print(json.dumps({'monthly': coarse, 'hourly': fine,
                      'fuel': hourly.fuel(fine['renewable']),
                      'months': reports}, indent=2))


if __name__ == '__main__':
    main()

