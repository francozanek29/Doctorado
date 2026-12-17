"""Compact evaluation and cut generation; equal soft time limit.
Reuses quarterly inputs and reference, not the reference solution.
Run after risk_contract.py quarterly and risk_compact.py.
"""
import time
import json
import warnings
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
import risk_contract as rc
from risk_compact import compact_profiles
from temporal_inputs import POWER
 
 
def make_evaluator(problem, basis):
    powers = np.asarray(POWER)
    scenarios, n, failures, _ = problem
    original = rc.evaluate
 
    def evaluate(problem_arg, bits, details=False):
        if details:
            return original(problem_arg, bits, True)
        contracted_power = bits.reshape(-1,18)*powers
        totals = np.column_stack([contracted_power[:,:15].sum(axis=1),
                   contracted_power[:,15], contracted_power[:,16:].sum(axis=1)])
        costs, shares = [], []
        for matrix, (d, a, payment, c) in zip(basis, scenarios):
            residual = np.maximum(d-matrix@totals.ravel(), 0)
            costs.append(float(payment@bits+c*residual.sum()))
            shares.append(1-residual.sum()/d.sum())
        return float(np.mean(costs)), sum(s<rc.TARGET-1e-10 for s in shares)<=failures, []
    return evaluate
 
 
def solve_compact(problem, basis, limit):
    start = time.perf_counter()
    scenarios, n, failures, _ = problem
    k = len(scenarios); powers = np.asarray(POWER)
    technology = np.r_[np.zeros(15,int),1,2,2]
    group = np.concatenate([3*p+technology for p in range(n//18)])
    power = np.tile(powers,n//18)
    totals = np.array([d.sum() for d, _, _, _ in scenarios])
    obj = np.r_[np.mean([p for _, _, p, _ in scenarios], axis=0),
                [c/k for _, _, _, c in scenarios], np.zeros(k)]/1e6
    upper = np.r_[np.ones(n), totals, np.ones(k)]
    integral = np.r_[np.ones(n), np.zeros(k), np.ones(k)]
    rows, lower, high = [], [], []
    for j, total in enumerate(totals):
        row = np.zeros(n+2*k)
        row[n+j], row[n+k+j] = 1., -rc.TARGET*total
        rows.append(row); lower.append(-np.inf)
        high.append((1-rc.TARGET)*total)
    rows.append(np.r_[np.zeros(n+k), np.ones(k)])
    lower.append(-np.inf); high.append(failures)
 
    def add_cuts(bits):
        amounts = np.bincount(group,weights=bits*power,minlength=3*(n//18))
        for j, (matrix,(d, a, _, _)) in enumerate(zip(basis,scenarios)):
            mask = d > matrix@amounts
            coefficients = matrix[mask].sum(axis=0)[group]*power
            row = np.zeros(n+2*k); row[:n] = coefficients
            row[n+j] = 1.
            rows.append(row); lower.append(d[mask].sum()); high.append(np.inf)
 
    best_bits = np.ones(n,int)
    best_cost, feasible, _ = rc.evaluate(problem,best_bits)
    assert feasible
    bound = 0.; iterations = 0
    history = [[time.perf_counter()-start,best_cost]]
    # Two valid initial sets of cuts, no knowledge of the optimum.
    add_cuts(np.zeros(n,int)); add_cuts(best_bits)
    while time.perf_counter()-start < limit and iterations < 200:
        remaining = limit-(time.perf_counter()-start)
        if remaining <= 0: break
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            result = milp(obj,integrality=integral,
                bounds=Bounds(np.zeros(n+2*k),upper),
                constraints=LinearConstraint(np.array(rows),lower,high),
                options={'time_limit':remaining,'mip_rel_gap':0.,'threads':1})
        iterations += 1
        dual = getattr(result,'mip_dual_bound',None)
        if dual is not None and np.isfinite(dual):
            bound = max(bound,float(dual*1e6))
        if result.x is None: break
        bits = np.rint(result.x[:n]).astype(int)
        assert np.max(abs(bits-result.x[:n]))<1e-5
        value, feasible, _ = rc.evaluate(problem,bits)
        if feasible and value < best_cost:
            best_bits,best_cost = bits.copy(),value
            history.append([time.perf_counter()-start,value])
        assert bound <= best_cost+.1
        if best_cost-bound<=.1: break
        add_cuts(bits)
    checked = rc.audit(problem,best_bits)
    assert abs(checked['cost']-best_cost)<1e-5
    return dict(checked,method='MILP compact cuts',bound=bound,
                certified=best_cost-bound<=.1,iterations=iterations,
                rows=len(rows),variables=n+2*k,history=history,
                seconds=time.perf_counter()-start)
 
 
def greedy(problem,limit):
    start = time.perf_counter()
    bits = np.ones(problem[1],int)
    cost, feasible, _ = rc.evaluate(problem,bits)
    assert feasible
    calls = 1; history = [[time.perf_counter()-start,cost,calls]]
    while time.perf_counter()-start < limit:
        best = cost; winner = None
        for i in range(len(bits)):
            if time.perf_counter()-start >= limit: break
            candidate = bits.copy(); candidate[i] ^= 1
            value, feasible, _ = rc.evaluate(problem,candidate); calls += 1
            if feasible and value < best-1e-7:
                winner, best = candidate, value
        if winner is None: break
        bits,cost = winner,best
        history.append([time.perf_counter()-start,cost,calls])
    result = rc.audit(problem,bits)
    return dict(result,method='Greedy 1-flip',calls=calls,
                history=history,seconds=time.perf_counter()-start)
 
 
def main():
    start=time.perf_counter(); problem=rc.build('quarterly')
    basis=compact_profiles(problem); preparation=time.perf_counter()-start
    original=rc.evaluate; evaluate=make_evaluator(problem,basis)
    rng=np.random.default_rng(92312)
    max_error=0.
    for bits in [np.ones(problem[1],int),np.zeros(problem[1],int)]+[
                 rng.integers(0,2,problem[1]) for _ in range(100)]:
        a,f,_=original(problem,bits); b,g,_=evaluate(problem,bits)
        max_error=max(max_error,abs(a-b)); assert abs(a-b)<1e-5 and f==g
    rc.evaluate=evaluate
    reference=json.loads((rc.OUT/'quarterly.json').read_text())['reference']
    result=dict(preparation=preparation,max_error=max_error,
                reference=reference,exact=[],greedy=[],runs=[])
    path=rc.OUT/'compact_exact.json'
    for key,fn in [('exact',lambda:solve_compact(problem,basis,rc.LIMIT)),
                   ('greedy',lambda:greedy(problem,rc.LIMIT))]:
        for _ in range(5):
            run=fn(); assert run['cost']>=reference['bound']-.1
            result[key].append(run); path.write_text(json.dumps(result,indent=2))
    for method in ('AG','ABC'):
        for seed in range(83000,83010):
            run=rc.search(problem,method,seed)
            assert run['cost']>=reference['bound']-.1
            result['runs'].append(run); path.write_text(json.dumps(result,indent=2))
    result['statistics']=rc.summarize(result['runs'],reference['cost'])
    path.write_text(json.dumps(result,indent=2))
    for key in ('exact','greedy'):
        print(key,[(round(r['cost'],2),round(r['seconds'],3)) for r in result[key]])
    print(result['statistics'])
 
 
if __name__=='__main__':
    main()
