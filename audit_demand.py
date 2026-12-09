from decimal import Decimal as D
from calendar import monthrange
import json

# A2.3: hours, S1, S/4, S/16 (displayed in MWh).
MONTH_DATA = [['744', '427895.12', '421655.07', '105413.77'],
 ['672', '376799.31', '369356.92', '92339.23'],
 ['744', '402933.91', '398991.80', '99747.95'],
 ['720', '395685.42', '358032.08', '89508.02'],
 ['744', '380023.27', '397096.37', '99274.09'],
 ['720', '415673.26', '411343.35', '102835.84'],
 ['744', '428953.12', '396442.77', '99110.69'],
 ['744', '416349.63', '378887.43', '94721.86'],
 ['720', '397651.54', '361655.46', '90413.86'],
 ['744', '406573.29', '379181.11', '94795.28'],
 ['720', '384619.28', '370014.83', '92503.71'],
 ['744', '410002.56', '390947.02', '97736.75']]
# A2.5: unlabelled numerical sum and sample count.
RAW_DATA = [['1686620.295247', '11904'],
 ['1477427.695293', '10752'],
 ['1595967.219875', '11904'],
 ['1432128.327545', '11520'],
 ['1588385.474178', '11904'],
 ['1645373.405726', '11520'],
 ['1585771.069056', '11904'],
 ['1515549.726746', '11904'],
 ['1446621.832521', '11520'],
 ['1516724.431514', '11808'],
 ['1480059.307732', '11520'],
 ['1563788.061164', '11904']]
# A2.6-A2.7: 24 rounded hourly means per month.
HOURLY_MEANS = [
    (
        "150.285351 132.387243 121.925299 118.228959 115.262639 "
        "111.131366 108.245214 108.471727 115.752783 126.762029 "
        "137.255644 145.155984 149.835152 150.777573 149.553941 "
        "148.896775 150.582905 152.872466 152.238001 156.265349 "
        "175.090553 183.221327 175.988607 164.257256"
    ),
    (
        "144.192968 127.156795 116.959864 113.209154 111.277995 "
        "109.251665 108.552166 109.927533 115.938528 124.951704 "
        "134.825377 142.782935 147.153707 146.892913 143.845746 "
        "142.038190 142.827324 142.899018 142.395470 152.554546 "
        "173.286283 176.671108 169.949953 158.288733"
    ),
    (
        "136.894617 121.548178 111.743279 106.690559 105.258047 "
        "106.495025 109.148011 111.910340 116.703791 123.404437 "
        "131.284806 138.228599 141.142946 139.010422 135.207248 "
        "134.838407 137.268301 138.397151 141.290354 157.177773 "
        "175.895378 175.273899 168.099979 154.764300"
    ),
    (
        "128.426649 116.066243 106.412511 99.697801 98.571771 "
        "101.783862 106.557309 109.917137 109.102627 113.504792 "
        "119.752575 125.054607 126.185886 122.780508 118.955742 "
        "118.050317 117.858759 119.560872 131.013289 156.376668 "
        "168.124603 165.384893 158.383446 146.077816"
    ),
    (
        "135.694822 123.456139 112.067284 103.394707 102.898896 "
        "107.985167 114.715367 119.687634 119.696028 123.717914 "
        "129.509691 133.530889 133.389791 129.898201 127.153772 "
        "126.194439 125.048492 128.634138 146.184953 172.961164 "
        "179.251817 177.708690 171.136371 158.473702"
    ),
    (
        "152.276630 137.683004 124.821047 114.947250 113.171418 "
        "117.967509 125.147425 131.739621 133.561212 138.001315 "
        "142.645101 143.432732 139.441465 133.133881 129.501464 "
        "128.325927 126.583448 130.546202 150.257785 180.185718 "
        "188.286461 188.397838 184.129339 173.677469"
    ),
    (
        "140.807343 127.530759 116.136596 107.386654 105.802605 "
        "109.637505 115.310292 120.671076 122.198164 126.506475 "
        "131.761025 133.998789 131.706373 126.232343 122.726021 "
        "121.675443 120.342551 122.655374 139.590453 169.055792 "
        "177.650339 176.223764 171.303155 160.210200"
    ),
    (
        "132.321332 119.278743 109.172272 101.398658 100.261410 "
        "104.150876 110.390052 115.262457 114.724062 118.355201 "
        "123.553306 127.385127 127.564736 123.694824 120.147559 "
        "119.725001 119.315768 120.014628 132.139633 159.882154 "
        "172.374390 169.751778 163.384674 151.295165"
    ),
    (
        "130.665417 115.845013 106.172255 100.895682 99.411240 "
        "100.917512 104.423528 106.237972 108.345696 114.323702 "
        "121.492126 127.114111 128.708001 125.968900 122.532335 "
        "121.817558 122.021597 122.810308 131.437989 155.554681 "
        "170.669152 167.277570 161.012316 148.140824"
    ),
    (
        "133.065745 116.758779 108.116674 103.913718 101.690482 "
        "100.723586 102.170139 102.929947 108.444900 116.556913 "
        "125.157551 132.125623 134.565312 132.139211 128.979375 "
        "128.977313 130.010534 129.539409 133.546034 154.421155 "
        "172.981143 170.492038 164.342344 151.125310"
    ),
    (
        "134.528758 115.886553 106.726850 103.416167 100.471692 "
        "97.927426 97.415144 100.200052 108.782403 118.566978 "
        "127.541749 133.826380 136.866285 135.491610 132.313751 "
        "131.080866 132.317073 133.426668 135.371225 148.886101 "
        "170.109045 170.355556 162.970414 148.978144"
    ),
    (
        "140.792326 122.266992 111.935260 107.740946 103.823506 "
        "99.673934 96.844548 98.173281 107.030858 118.314359 "
        "128.285775 135.530893 139.488094 139.658767 137.891816 "
        "137.297657 138.578137 139.860204 138.886564 145.321820 "
        "166.550595 174.348826 168.022348 156.481006"
    ),
]
# Table 38: installed MW and experimental USD/MWh for F1-F18.
SOURCE_DATA = [['11.00', '62.55'],
 ['15.00', '62.25'],
 ['20.00', '50.67'],
 ['22.50', '60.75'],
 ['49.50', '50.58'],
 ['100.00', '50.82'],
 ['6.96', '50.52'],
 ['35.00', '65.25'],
 ['20.04', '50.58'],
 ['1.00', '49.26'],
 ['300.00', '188.82'],
 ['80.00', '65.10'],
 ['100.00', '49.62'],
 ['100.00', '67.80'],
 ['6.00', '66.09'],
 ['294.75', '180.06'],
 ['1.00', '154.68'],
 ['19.00', '115.55']]
CONVENTIONAL_COST = D("164.80")
CAPACITY_FACTOR = D("0.25")
# DGE Salta, table 5.7.2.2: annual billed kWh.
# 2016 is inherited; 2017 and 2018 verified in this review.
OFFICIAL = {
    2016: (437618957, 859787587, 925190815, None),
    2017: (440710117, 861064626, 929967901, 1771338000),
    2018: (422405058, 849422332, 902670583, 1748361014),
}

def audit():
    monthly = []
    for m, (record, raw, text) in enumerate(
            zip(MONTH_DATA, RAW_DATA, HOURLY_MEANS), 1):
        hours, s1, s4, s16 = map(D, record)
        total, count = map(D, raw)
        expected = sum(monthrange(y, m)[1] * 96
                       for y in range(2016, 2020))
        mean = sum(map(D, text.split())) / 24
        assert len(text.split()) == 24
        assert abs(s4-total/4) <= D("0.005")
        assert abs(s16-total/16) <= D("0.005")
        assert abs(mean-total/count) <= D("0.000001")
        monthly.append(dict(month=m, hours=hours, s1=s1,
            s4=s4, s16=s16, raw_sum=total, records=count,
            expected=expected, deficit=expected-int(count),
            nonleap_deficit=int(hours)*16-int(count),
            profile_error=mean-total/count))
    assert sum(r['records'] for r in monthly) == 140064
    assert sum(r['expected'] for r in monthly) == 140256
    assert sum(r['s1'] for r in monthly) == D('4843159.71')
    return monthly


def merit(demand, hours, quota=D(0)):
    capacity = [D(p)*hours*CAPACITY_FACTOR
                for p, c in SOURCE_DATA]
    costs = [D(c) for p, c in SOURCE_DATA]
    if sum(capacity) < quota*demand:
        return None
    remaining = demand
    assigned = [D(0)] * len(costs)
    for i in sorted(range(len(costs)), key=lambda j: (costs[j], j)):
        required = max(D(0), quota*demand-sum(assigned))
        limit = remaining if costs[i] < CONVENTIONAL_COST else required
        assigned[i] = min(capacity[i], remaining, limit)
        remaining -= assigned[i]
    renewable = sum(assigned)
    cost = sum(x*c for x,c in zip(assigned, costs))
    cost += remaining*CONVENTIONAL_COST
    eps = D('0.000000001')
    assert all(0 <= x <= u for x,u in zip(assigned, capacity))
    assert remaining >= 0
    assert abs(renewable+remaining-demand) < eps
    assert renewable+eps >= quota*demand
    return dict(demand=demand, availability=sum(capacity),
                renewable=renewable, conventional=remaining,
                cost=cost, saving=demand*CONVENTIONAL_COST-cost,
                max_share=min(D(1),sum(capacity)/demand),
                assigned=assigned)


def annual(rows):
    totals = {key: sum(r[key] for r in rows) for key in
              ('demand','availability','renewable','conventional',
               'cost','saving')}
    totals['share'] = totals['renewable']/totals['demand']
    totals['unit_cost'] = totals['cost']/totals['demand']
    totals['max_monthly_quota'] = min(r['max_share'] for r in rows)
    totals['max_annual_quota'] = sum(
        min(r['demand'],r['availability']) for r in rows
    )/totals['demand']
    totals['quota_feasibility'] = {
        str(q): all(r['max_share'] >= q for r in rows)
        for q in map(D, ['0.30','0.35','0.40','0.50'])}
    # Alternative full fossil substitution, not additive.
    fuels = {}
    for name,pci,ef,etas in [
        ('gas',48,'56.1',['0.35','0.45','0.55']),
        ('diesel',43,'74.1',['0.30','0.40','0.45'])]:
        fuels[name] = {}
        for eta in map(D,etas):
            heat = totals['renewable']*D('3.6')/eta
            fuels[name][str(eta)] = dict(mass=heat/D(pci),
                                        co2=heat*D(ef)/1000)
    totals['fuels'] = fuels
    return totals


def main():
    data = audit()
    raw_sum = sum(r['raw_sum'] for r in data)
    s1 = sum(r['s1'] for r in data)
    # Annual equivalents only under the stated four-year assumption.
    hypotheses = {name: raw_sum/factor for name,factor in [
        ('MWh_interval',D(4)),('MW_mean',D(16)),
        ('kWh_interval',D(4000)),('kW_mean',D(16000))]}
    result = dict(audit=data,hypotheses=hypotheses,
                  raw_sum=raw_sum, official=OFFICIAL, scenarios={})
    # S4 uses an official annual total and S1 monthly shares, not
    # measured monthly billing or a correction of the neural series.
    for label, target in [('S1',s1),
                          ('S4-2017',D(OFFICIAL[2017][0])/1000),
                          ('S4-2018',D(OFFICIAL[2018][0])/1000)]:
        demand = [r['s1']*target/s1 for r in data]
        demand[-1] = target-sum(demand[:-1])
        rows = [merit(e,r['hours']) for e,r in zip(demand,data)]
        totals = annual(rows)
        assert abs(totals['demand']-target) < D('0.000000001')
        result['scenarios'][label] = dict(monthly=rows,annual=totals)
    assert abs(result['scenarios']['S1']['annual']['renewable']
               -D('1285530')) < D('0.000001')
    print(json.dumps(result, default=str, indent=2))


if __name__ == '__main__':
    main()
