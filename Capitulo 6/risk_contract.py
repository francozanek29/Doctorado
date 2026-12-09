"""Scenario-count renewable quota with hourly prepaid contracts.
Run sequentially: python risk_contract.py january; annual; quarterly.
All scenarios are synthetic cases already defined by hourly.py.
"""
import os
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[key] = '1'
import sys
import time
import json
import warnings
import platform
from pathlib import Path
import numpy as np
import scipy
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.stats import t, wilcoxon
from hourly import profiles, SCENARIOS
 
TARGET = .40
LIMIT = .5
POPULATION = 10
OUT = Path(__file__).resolve().parent / 'risk_results'
OUT.mkdir(exist_ok=True)
CASES = {
    'january': ([0], 1, ['base', 'solar_low', 'wind_high'], 1, 1),
    'annual': (list(range(12)), 1,
               ['base', 'solar_low', 'wind_high', 'seasonal',
                'conv_high_wind_shift'], 1, 5),
    'quarterly': (list(range(12)), 4,
                  ['base', 'solar_low', 'wind_high', 'seasonal',
                   'conv_high_wind_shift'], 1, 10),
}
 
 
def build(case):
    months, periods, names, failures, repetitions = CASES[case]
    scenarios = []
    for name in names:
        ds, mats, groups = [], [], []
        for m in months:
            d, a, cost, _ = profiles(m, SCENARIOS[name])
            group = m // 3 if periods == 4 else 0
            matrix = np.zeros((len(d), periods * 18))
            matrix[:, group*18:(group+1)*18] = a
            ds.append(d)
            mats.append(matrix)
            groups.append(np.full(len(d), group))
        demand, available = np.concatenate(ds), np.vstack(mats)
        payment = available.sum(axis=0) * np.tile(cost[:18], periods)
        scenarios.append((demand, available, payment, cost[18]))
    return scenarios, periods*18, failures, repetitions
 
 
def evaluate(problem, bits, details=False):
    scenarios, n, failures, _ = problem
    assert len(bits) == n
    costs, shares, records = [], [], []
    for d, a, payment, conventional in scenarios:
        contracted = a @ bits
        used = np.minimum(d, contracted)
        residual = d - used
        surplus = contracted - used
        share = used.sum()/d.sum()
        cost = payment@bits + conventional*residual.sum()
        costs.append(float(cost)); shares.append(float(share))
        if details:
            assert np.all((bits == 0) | (bits == 1))
            ratio = np.divide(used, contracted, out=np.zeros_like(used),
                              where=contracted > 0)
            allocated = a*bits*ratio[:, None]
            assert np.min(allocated) >= -1e-8
            assert np.max(allocated-a) <= 1e-8
            assert np.max(abs(allocated.sum(axis=1)+residual-d)) < 1e-7
            assert np.min(surplus) >= -1e-8
            assert abs(allocated.sum()-used.sum()) < 1e-6
            records.append(dict(demand=float(d.sum()), cost=float(cost),
                share=float(share), used=float(used.sum()),
                conventional=float(residual.sum()),
                surplus=float(surplus.sum()), contracted=float(contracted.sum())))
    violations = sum(x < TARGET-1e-10 for x in shares)
    return float(np.mean(costs)), violations <= failures, records
 
 
def audit(problem, bits):
    value, feasible, records = evaluate(problem, bits, True)
    assert feasible
    return dict(cost=value, feasible=feasible, scenarios=records,
                bits=np.asarray(bits, int).tolist())
 
 
def solve_cuts(problem, limit):
    start = time.perf_counter()
    scenarios, n, failures, _ = problem
    k = len(scenarios)
    totals = np.array([d.sum() for d, _, _, _ in scenarios])
    obj = np.r_[np.mean([p for _, _, p, _ in scenarios], axis=0),
                [c/k for _, _, _, c in scenarios], np.zeros(k)]/1e6
    upper = np.r_[np.ones(n), totals, np.ones(k)]
    integral = np.r_[np.ones(n), np.zeros(k), np.ones(k)]
    rows, lower, high = [], [], []
    for j, total in enumerate(totals):
        row = np.zeros(n+2*k)
        row[n+j], row[n+k+j] = 1., -TARGET*total
        rows.append(row); lower.append(-np.inf)
        high.append((1-TARGET)*total)
    rows.append(np.r_[np.zeros(n+k), np.ones(k)])
    lower.append(-np.inf); high.append(failures)
    bits = np.zeros(n, int)
    best = audit(problem, np.ones(n, int))
    bound = 0.; iterations = 0; history = [[0, best['cost']]]
    while time.perf_counter()-start < limit and iterations < 200:
        for j, (d, a, _, _) in enumerate(scenarios):
            mask = d > a@bits
            row = np.zeros(n+2*k)
            row[:n] = a[mask].sum(axis=0); row[n+j] = 1
            rows.append(row); lower.append(d[mask].sum()); high.append(np.inf)
        remaining = limit-(time.perf_counter()-start)
        if remaining <= 0: break
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            result = milp(obj, integrality=integral,
                bounds=Bounds(np.zeros(n+2*k), upper),
                constraints=LinearConstraint(np.array(rows), lower, high),
                options={'time_limit':remaining, 'mip_rel_gap':0., 'threads':1})
        iterations += 1
        dual = getattr(result, 'mip_dual_bound', None)
        if dual is not None and np.isfinite(dual):
            bound = max(bound, float(dual*1e6))
        if result.x is None: break
        bits = np.rint(result.x[:n]).astype(int)
        value, feasible, _ = evaluate(problem, bits)
        if feasible and value < best['cost']:
            best = audit(problem, bits)
            history.append([time.perf_counter()-start, value])
        assert bound <= best['cost']+.1
        if best['cost']-bound <= .1: break
    return dict(best, method='MILP cuts', bound=bound,
                certified=best['cost']-bound <= .1,
                iterations=iterations, rows=len(rows), variables=n+2*k,
                seconds=time.perf_counter()-start, history=history)
 
 
def search(problem, method, seed):
    start = time.perf_counter(); rng = np.random.default_rng(seed)
    _, n, _, _ = problem
    calls = scouts = 0; history = []; best = None; best_cost = np.inf
 
    def score(bits):
        nonlocal calls, best, best_cost
        value, feasible, _ = evaluate(problem, bits); calls += 1
        while not feasible:
            available = np.flatnonzero(bits == 0)
            bits[rng.choice(available)] = 1
            value, feasible, _ = evaluate(problem, bits); calls += 1
        if value < best_cost:
            best, best_cost = bits.copy(), value
            history.append([time.perf_counter()-start, value, calls])
        return value
 
    pop = np.array([np.ones(n, int)] + [rng.integers(0, 2, n)
                                      for _ in range(POPULATION-1)])
    values = np.array([score(x) for x in pop])
    stagnation = np.zeros(POPULATION, int)
    while time.perf_counter()-start < LIMIT:
        if method == 'AG':
            parents = [min(rng.integers(POPULATION, size=2),
                           key=lambda j: values[j]) for _ in range(2)]
            child = np.where(rng.random(n)<.5, *pop[parents])
            child ^= (rng.random(n)<.05).astype(int)
            value = score(child); worst = int(np.argmax(values))
            if value < values[worst]: pop[worst], values[worst] = child, value
        else:
            for phase in range(2):
                weights = 1/(1+(values-values.min())/(np.ptp(values)+1))
                weights /= weights.sum()
                for j in range(POPULATION):
                    if time.perf_counter()-start >= LIMIT: break
                    i = j if phase == 0 else rng.choice(POPULATION, p=weights)
                    other = rng.integers(POPULATION-1); other += other >= i
                    child = pop[i].copy(); idx = rng.integers(n)
                    if child[idx] != pop[other, idx] or rng.random()<.2:
                        child[idx] ^= 1
                    value = score(child)
                    if value < values[i]:
                        pop[i], values[i], stagnation[i] = child, value, 0
                    else: stagnation[i] += 1
            for i in range(POPULATION):
                if time.perf_counter()-start >= LIMIT: break
                if stagnation[i] >= 10:
                    child = rng.integers(0, 2, n)
                    pop[i], values[i] = child, score(child)
                    stagnation[i] = 0; scouts += 1
    result = audit(problem, best)
    return dict(result, method=method, seed=seed, calls=calls,
                scouts=scouts, seconds=time.perf_counter()-start,
                history=history)
 
 
def summarize(runs, reference):
    result = {}
    for method in ('AG', 'ABC'):
        sample = [r for r in runs if r['method']==method]
        gaps = np.array([100*(r['cost']/reference-1) for r in sample])
        n = len(gaps); mean = float(gaps.mean())
        sd = float(gaps.std(ddof=1)) if n>1 else None
        half = float(t.ppf(.975, n-1)*sd/np.sqrt(n)) if n>1 else None
        result[method] = dict(n=n, mean=mean, median=float(np.median(gaps)),
            sd=sd, ci=[mean-half, mean+half] if n>1 else None,
            minimum=float(gaps.min()), maximum=float(gaps.max()),
            optimal=int(sum(abs(r['cost']-reference)<=.1 for r in sample)),
            seconds=float(np.mean([r['seconds'] for r in sample])))
    a = [r['cost'] for r in runs if r['method']=='AG']
    b = [r['cost'] for r in runs if r['method']=='ABC']
    diff = np.array(a)-np.array(b)
    result['paired'] = dict(mean_difference=float(diff.mean()),
        rank_effect=float(np.mean(np.sign(diff))),
        p=float(wilcoxon(diff).pvalue) if np.any(diff) and len(diff)>1 else None)
    return result
 
 
def main(case):
    start = time.perf_counter(); problem = build(case)
    preparation = time.perf_counter()-start
    assert evaluate(problem, np.ones(problem[1], int))[1]
    exact = solve_cuts(problem, LIMIT)
    reference = exact if exact['certified'] else solve_cuts(problem, 15.)
    record = dict(case=case, configuration=CASES[case],
        target=TARGET, limit=LIMIT, preparation=preparation,
        environment=[platform.platform(), platform.python_version(),
                     np.__version__, scipy.__version__],
        exact=exact, reference=reference, runs=[])
    path = OUT / (case+'.json')
    path.write_text(json.dumps(record, indent=2))
    for method in ('AG', 'ABC'):
        for seed in range(81000, 81000+problem[3]):
            run = search(problem, method, seed)
            assert run['cost'] >= reference['bound']-.1
            record['runs'].append(run)
            path.write_text(json.dumps(record, indent=2))
    record['statistics'] = summarize(record['runs'], reference['cost'])
    path.write_text(json.dumps(record, indent=2))
    print(case, exact['cost'], exact['bound'], exact['seconds'],
          reference['certified'], record['statistics'], flush=True)
 
 
if __name__ == '__main__':
    main(sys.argv[1])
