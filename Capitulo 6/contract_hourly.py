"""Contract portfolio with prepaid energy and hourly residual procurement.
Requires hourly.py and temporal_inputs.py from Annex A2.23.
Run: python contract_hourly.py january; then python contract_hourly.py annual.
Inputs are S1 and synthetic generation; no external files or solver in repair.
"""
import os
for name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[name] = '1'
import sys
import json
import time
import warnings
from pathlib import Path
import numpy as np
import scipy
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import csr_matrix, eye, hstack, vstack
from hourly import profiles, SCENARIOS
 
TARGET = .35
BUDGET = 3000
POPULATION = 10
SEEDS = range(70000, 70005)
OUT = Path(__file__).resolve().parent / 'contract_results'
OUT.mkdir(exist_ok=True)
 
 
def build(months, scenario='base', monthly=False):
    demand, available = [], []
    for month in months:
        d, a, costs, _ = profiles(month, SCENARIOS[scenario])
        demand.append(np.array([d.sum()]) if monthly else d)
        available.append(a.sum(axis=0, keepdims=True) if monthly else a)
    d, a = np.concatenate(demand), np.vstack(available)
    return d, a, a.sum(axis=0)*costs[:18], costs[18]
 
 
def evaluate(problem, bits):
    demand, available, payment, conventional = problem
    contracted = available @ bits
    residual = np.maximum(demand-contracted, 0)
    used = demand-residual
    surplus = contracted-used
    return (float(payment@bits+conventional*residual.sum()),
            float(used.sum()), float(surplus.sum()))
 
 
def audit(problem, bits, require_quota=True):
    demand, available, payment, conventional = problem
    bits = np.asarray(bits)
    assert bits.shape == (18,) and np.all((bits == 0) | (bits == 1))
    contracted = available*bits
    # Allocate accepted energy proportionally; all contracted energy is prepaid.
    total = contracted.sum(axis=1)
    ratio = np.divide(np.minimum(total, demand), total,
                      out=np.zeros_like(total), where=total>0)
    allocated = contracted*ratio[:, None]
    residual = demand-allocated.sum(axis=1)
    assert residual.min() >= -1e-8 and allocated.min() >= -1e-8
    assert np.all(allocated <= available+1e-8)
    assert np.max(np.abs(allocated.sum(axis=1)+residual-demand)) < 1e-7
    use = float(allocated.sum())
    if require_quota:
        assert use >= TARGET*demand.sum()-1e-6
    cost = float(payment@bits + conventional*residual.sum())
    expected = evaluate(problem, bits)
    assert abs(cost-expected[0]) < .001 and abs(use-expected[1]) < 1e-6
    assert abs(contracted.sum()-use-expected[2]) < 1e-6
    return dict(cost=cost, used=use, share=100*use/demand.sum(),
                surplus=expected[2], conventional=float(residual.sum()),
                demand=float(demand.sum()), contracted=float(contracted.sum()),
                bits=bits.astype(int).tolist())
 
 
def solve_milp(problem, limit=15.):
    start = time.perf_counter()
    demand, available, payment, conventional = problem
    n = len(demand)
    matrix = hstack([csr_matrix(available), eye(n)], format='csr')
    quota = csr_matrix(np.r_[np.zeros(18), np.ones(n)][None, :])
    matrix = vstack([matrix, quota], format='csr')
    low = np.r_[demand, -np.inf]
    high = np.r_[np.full(n, np.inf), (1-TARGET)*demand.sum()]
    cost = np.r_[payment, np.full(n, conventional)]/1e6
    bounds = Bounds(np.zeros(18+n), np.r_[np.ones(18), demand])
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', RuntimeWarning)
        result = milp(cost, integrality=np.r_[np.ones(18), np.zeros(n)],
                      bounds=bounds, constraints=LinearConstraint(matrix, low, high),
                      options={'time_limit':limit, 'mip_rel_gap':0., 'threads':1})
    record = dict(method='MILP extensive', status=int(result.status),
                  message=result.message, variables=n+18, rows=n+1,
                  seconds=time.perf_counter()-start)
    bound = getattr(result, 'mip_dual_bound', None)
    record['bound'] = float(bound*1e6) if bound is not None else None
    if result.x is not None:
        bits = np.rint(result.x[:18]).astype(int)
        assert np.max(abs(bits-result.x[:18])) < 1e-5
        record.update(audit(problem, bits))
        assert record['cost'] <= result.fun*1e6+.02
        if result.status == 0:
            assert abs(record['cost']-result.fun*1e6) < .02
    return record
 
 
def solve_cuts(problem, limit=15.):
    """Exact outer approximation of convex hourly residual; 18 binaries + R.
    Each cut is valid for every portfolio, with no enumeration of hours in MILP.
    """
    start = time.perf_counter()
    demand, available, payment, conventional = problem
    rows, low = [], []
    # A full portfolio is an independent feasibility witness, not a warm start.
    incumbent = audit(problem, np.ones(18, int))
    bits = np.zeros(18, int)
    lower_bound = 0.
    status = 'limit'
    iterations = 0
    while time.perf_counter()-start < limit and iterations < 200:
        mask = demand > available@bits
        rows.append(np.r_[available[mask].sum(axis=0), 1.])
        low.append(demand[mask].sum())
        remaining = max(.001, limit-(time.perf_counter()-start))
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', RuntimeWarning)
            result = milp(np.r_[payment, conventional]/1e6,
                          integrality=np.r_[np.ones(18), 0],
                          bounds=Bounds(np.zeros(19),
                                        np.r_[np.ones(18), (1-TARGET)*demand.sum()]),
                          constraints=LinearConstraint(np.array(rows), low, np.inf),
                          options={'time_limit':remaining, 'mip_rel_gap':0., 'threads':1})
        iterations += 1
        dual = getattr(result, 'mip_dual_bound', None)
        if dual is not None:
            lower_bound = max(lower_bound, float(dual*1e6))
        if result.x is None:
            break
        bits = np.rint(result.x[:18]).astype(int)
        assert np.max(abs(bits-result.x[:18])) < 1e-5
        value, used, _ = evaluate(problem, bits)
        if used >= TARGET*demand.sum()-1e-6 and value < incumbent['cost']:
            incumbent = audit(problem, bits)
        assert lower_bound <= incumbent['cost']+.02
        if incumbent['cost']-lower_bound <= .02:
            status = 'certified'
            break
    return dict(incumbent, method='MILP cuts', status=status,
                bound=lower_bound, rows=len(rows), variables=19,
                seconds=time.perf_counter()-start, iterations=iterations)
 
 
def search(problem, method, seed):
    start = time.perf_counter()
    rng = np.random.default_rng(seed)
    target = TARGET*problem[0].sum()
    count = repair_checks = scouts = repairs = 0
    best = np.inf
    best_bits = None
    history = []
 
    def fix(bits):
        nonlocal repairs, repair_checks
        repair_checks += 1
        if evaluate(problem, bits)[1] < target-1e-6:
            repairs += 1
            for i in rng.permutation(np.flatnonzero(bits == 0)):
                bits[i] = 1
                repair_checks += 1
                if evaluate(problem, bits)[1] >= target-1e-6:
                    break
        return bits
 
    def score(bits):
        nonlocal count, best, best_bits
        value, used, _ = evaluate(problem, bits)
        assert used >= target-1e-6
        count += 1
        if value < best-1e-7:
            best, best_bits = value, bits.copy()
            history.append([count, time.perf_counter()-start, best])
        return value
 
    def init():
        return fix(rng.integers(0, 2, 18))
 
    pop = np.array([init() for _ in range(POPULATION)])
    values = np.array([score(x) for x in pop])
    failures = np.zeros(POPULATION, int)
    while count < BUDGET:
        if method == 'AG':
            children, child_values = [], []
            for _ in range(POPULATION):
                if count >= BUDGET:
                    break
                a, b = [min(rng.integers(POPULATION, size=2),
                            key=lambda j: values[j]) for _ in range(2)]
                child = np.where(rng.random(18)<.5, pop[a], pop[b])
                child ^= (rng.random(18)<.05).astype(int)
                child = fix(child)
                children.append(child)
                child_values.append(score(child))
            pool = np.vstack([pop, children])
            combined = np.r_[values, child_values]
            ids = np.argsort(combined, kind='stable')[:POPULATION]
            pop, values = pool[ids], combined[ids]
        else:
            for phase in range(2):
                weights = 1/(1+(values-values.min())/(np.ptp(values)+1))
                weights /= weights.sum()
                for j in range(POPULATION):
                    if count >= BUDGET:
                        break
                    i = j if phase == 0 else rng.choice(POPULATION, p=weights)
                    other = rng.integers(POPULATION-1)
                    other += other >= i
                    idx = rng.integers(18)
                    child = pop[i].copy()
                    if child[idx] != pop[other, idx] or rng.random()<.2:
                        child[idx] ^= 1
                    child = fix(child)
                    value = score(child)
                    if value < values[i]:
                        pop[i], values[i], failures[i] = child, value, 0
                    else:
                        failures[i] += 1
            for i in range(POPULATION):
                if count >= BUDGET:
                    break
                if failures[i] >= 10:
                    pop[i] = init()
                    values[i] = score(pop[i])
                    failures[i] = 0
                    scouts += 1
    checked = audit(problem, best_bits)
    assert abs(checked['cost']-best)<.001
    return dict(checked, method=method, seed=int(seed), evaluations=count,
                repair_checks=repair_checks, repairs=repairs, scouts=scouts,
                seconds=time.perf_counter()-start, history=history)
 
 
def run(label, months):
    start = time.perf_counter()
    problem = build(months)
    prep = time.perf_counter()-start
    witness = audit(problem, np.ones(18, int))
    # Solve the exact extensive and compact models before stochastic search.
    exact = solve_milp(problem)
    compact = solve_cuts(problem)
    assert 'cost' in compact
    if exact.get('cost') is not None and exact['status'] == 0:
        assert abs(compact['cost']-exact['cost']) < .02
    bound = max(compact['bound'], exact['bound'] or 0)
    reference = min(compact['cost'], exact.get('cost', np.inf))
    assert abs(reference-bound)<.02
    monthly = build(months, monthly=True)
    monthly_exact = solve_cuts(monthly)
    assert monthly_exact['status'] == 'certified'
    transfer = audit(problem, monthly_exact['bits'], require_quota=False)
    assert reference >= monthly_exact['cost']-.02
    data = dict(label=label, hours=len(problem[0]), quota=TARGET,
                preparation=prep, witness=witness, exact=exact,
                compact=compact, reference=reference, bound=bound,
                monthly=monthly_exact, transfer=transfer,
                numpy=np.__version__, scipy=scipy.__version__, runs=[])
    path = OUT/(label+'.json')
    path.write_text(json.dumps(data, indent=2))
    # Finish AG before starting ABC; each first seed is checked immediately.
    for method in ('AG', 'ABC'):
        for seed in SEEDS:
            row = search(problem, method, seed)
            row['gap_pct'] = 100*(row['cost']-reference)/reference
            assert row['gap_pct'] >= -1e-7
            data['runs'].append(row)
            path.write_text(json.dumps(data, indent=2))
    print(label, 'reference', reference, 'full', exact['status'],
          exact['seconds'], 'cuts',compact['seconds'], 'monthly',
          monthly_exact['cost'], 'transfer',transfer['share'],
          transfer['cost'], flush=True)
    for method in ('AG','ABC'):
        subset = [r for r in data['runs'] if r['method']==method]
        print(method, np.mean([r['gap_pct'] for r in subset]),
              np.mean([r['seconds'] for r in subset]),
              [r['gap_pct'] for r in subset], flush=True)
 
 
if __name__ == '__main__':
    label = sys.argv[1]
    assert label in ('january', 'annual')
    run(label, [0] if label=='january' else range(12))
