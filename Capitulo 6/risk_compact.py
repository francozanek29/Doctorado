"""Equivalent evaluation using common technology profiles; quarterly only.
Run after risk_contract.py quarterly. Uses the same search and solver.
"""
import time
import json
import numpy as np
import risk_contract as rc
from temporal_inputs import POWER
 
 
def compact_profiles(problem):
    scenarios, n, _, _ = problem
    powers = np.asarray(POWER)
    periods = n//18
    basis = []
    for d, a, payment, conventional in scenarios:
        cols = []
        for p in range(periods):
            for i in (0, 15, 16):
                cols.append(a[:,18*p+i]/powers[i])
        matrix = np.column_stack(cols)
        for p in range(periods):
            for i in range(18):
                group = 0 if i<15 else 1 if i==15 else 2
                assert np.allclose(a[:,18*p+i],
                    matrix[:,3*p+group]*powers[i], rtol=0, atol=1e-10)
        basis.append(matrix)
    return basis
 
 
def main():
    start = time.perf_counter()
    problem = rc.build('quarterly')
    basis = compact_profiles(problem)
    preparation = time.perf_counter()-start
    original = rc.evaluate
    powers = np.asarray(POWER)
    scenarios, n, failures, _ = problem
 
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
 
    rng = np.random.default_rng(92311)
    max_error = 0.
    for bits in [np.ones(n,int),np.zeros(n,int)]+[rng.integers(0,2,n) for _ in range(100)]:
        a, f, _ = original(problem,bits); b, g, _ = evaluate(problem,bits)
        max_error=max(max_error,abs(a-b)); assert abs(a-b)<1e-5 and f==g
    rc.evaluate = evaluate
    exact = rc.solve_cuts(problem,rc.LIMIT)
    old = json.loads((rc.OUT/'quarterly.json').read_text())['reference']
    assert exact['cost']>=old['bound']-.1
    result = dict(preparation=preparation, max_error=max_error,
                  exact=exact, reference=old, runs=[])
    path=rc.OUT/'compact.json'
    path.write_text(json.dumps(result,indent=2))
    for method in ('AG','ABC'):
        for seed in range(82000,82005):
            run=rc.search(problem,method,seed)
            assert run['cost']>=old['bound']-.1
            result['runs'].append(run)
            path.write_text(json.dumps(result,indent=2))
    result['statistics']=rc.summarize(result['runs'],old['cost'])
    path.write_text(json.dumps(result,indent=2))
    print('compact',max_error,exact['cost'],exact['bound'],result['statistics'])
 
 
if __name__=='__main__':
    main()
