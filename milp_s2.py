import numpy as np
from scipy.optimize import milp, linprog, Bounds, LinearConstraint
P = np.array([11.0, 15.0, 20.0, 22.5, 49.5, 100.0, 6.96, 35.0, 20.04, 1.0, 300.0, 80.0, 100.0, 100.0, 6.0, 294.75, 1.0, 19.0])
C = np.array([62.55, 62.25, 50.67, 60.75, 50.58, 50.82, 50.52, 65.25, 50.58, 49.26, 188.82, 65.1, 49.62, 67.8, 66.09, 180.06, 154.68, 115.55])
D = np.array([105413.77, 92339.23, 99747.95, 89508.02, 99274.09, 102835.84, 99110.69, 94721.86, 90413.86, 94795.28, 92503.71, 97736.75])
H = np.array([744, 672, 744, 720, 744, 720, 744, 744, 720, 744, 720, 744])
for q in np.arange(11)/10:
    for d, h in zip(D, H):
        u = P*h*0.25
        v = (C-164.8)*u
        z = milp(v, integrality=np.ones(18), bounds=Bounds(0,1),
                 constraints=LinearConstraint(u,q*d,d),
                 options={'mip_rel_gap':0})
        l = linprog(v, A_ub=[u,-u], b_ub=[d,-q*d],
                    bounds=(0,1), method='highs')
        if z.success and l.success:
            print(q,d,z.fun+164.8*d,l.fun+164.8*d,z.mip_gap)
        else:
            print(q,d,z.status,l.status)
