from decimal import Decimal as D

# Monthly S1 demand in MWh, table A2.3.
monthly_demand = [
    '427895.12', '376799.31', '402933.91',
    '395685.42', '380023.27', '415673.26',
    '428953.12', '416349.63', '397651.54',
    '406573.29', '384619.28', '410002.56'
]
annual_demand = sum(map(D, monthly_demand))
assert annual_demand == D("4843159.71")
# DGE 2017, table 5.7.2.2; billing in kWh.
capital_residential = D("437618957") / 1000
capital_total = D("859787587") / 1000
province_residential_2016 = D("925190815") / 1000
# Giubergia 2025, provincial SADI demand in MWh (2023).
province_residential_2023 = D("1204760")
province_total_2023 = D("2289918")
for baseline in (capital_residential, capital_total,
                 province_residential_2016,
                 province_residential_2023,
                 province_total_2023):
    print(round(annual_demand / baseline, 4))
# IPCC 2006, table 2.2: kg CO2 per GJ of fuel.
for factor, efficiency in (("56.1", "0.45"),
                           ("74.1", "0.40")):
    print(D(factor) * D("3.6") / D(efficiency) / 1000)

