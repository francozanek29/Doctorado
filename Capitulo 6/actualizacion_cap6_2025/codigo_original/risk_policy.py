"""Exact sensitivity of the permitted number of renewable quota failures."""
import json
from risk_contract import build, evaluate, solve_cuts, OUT
import numpy as np
 
 
def main():
    scenarios, n, _, repeats = build('quarterly')
    results = []
    for allowed in (0, 1, 2):
        problem = scenarios, n, allowed, repeats
        _, feasible, _ = evaluate(problem, np.ones(n, int))
        if feasible:
            record = solve_cuts(problem, 15.)
            record['allowed'] = allowed
        else:
            record = dict(allowed=allowed, feasible=False)
        results.append(record)
        (OUT/'policy.json').write_text(json.dumps(results, indent=2))
        print(allowed, record.get('cost'), record.get('bound'), flush=True)
    valid = [r for r in results if r['feasible']]
    for first, second in zip(valid, valid[1:]):
        if first['certified'] and second['certified']:
            assert first['cost'] >= second['cost']-.1
 
 
if __name__ == '__main__':
    main()
