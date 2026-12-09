"""Check the new quantitative Word tables against the exported result tables."""
import csv
import sys
from pathlib import Path
from docx import Document
 
ROOT=Path(__file__).resolve().parent/'hourly_results'
 
def es(value, digits=2):
    return f'{float(value):,.{digits}f}'.replace(',','_').replace('.',',').replace('_','.')
 
def rows(name):
    with (ROOT/f'{name}.csv').open() as stream:
        return list(csv.DictReader(stream))
 
def find_table(document, header):
    matches=[t for t in document.tables if [c.text for c in t.rows[0].cells][:len(header)]==header]
    assert len(matches)==1,header
    return [[c.text for c in row.cells] for row in matches[0].rows[1:]]
 
def match(document, header, expected, skip_label=False):
    actual=find_table(document,header)
    assert len(actual)==len(expected),header
    for i,(a,b) in enumerate(zip(actual,expected)):
        if skip_label:a=a[1:]
        assert a==list(b),(header,i,a,b)
    return len(actual)
 
def verify(document):
    count=0
    count+=match(document,['Hora','D','U ren.'],[
        [r['hour'],es(r['demand']),es(r['available']),es(r['renewable']),
         es(r['conventional']),es(r['surplus']),es(r['cost'],0)]
        for r in rows('table_43h_1')])
    count+=match(document,['Mes','D','U ren.'],[
        [r['month'],es(r['demand'],0),es(r['available'],0),
         es(r['monthly_renewable']),es(r['hourly_renewable']),
         es(r['conventional'],0),es(r['cost_difference'])]
        for r in rows('table_43h_2')])
    keys=['demand','available','renewable','conventional','surplus','unused',
          'economic_unused','share','cost','average_cost','savings']
    records={r['metric']:r for r in rows('table_43h_3')}
    count+=match(document,['Indicador','Mensual','Horaria'],[
        [es(records[k][v],3 if k=='share' else 2)
         for v in ('monthly','hourly','difference')] for k in keys],True)
    count+=match(document,['Escenario','U ren.','Ren. hora'],[
        [es(float(r[k])/1000) for k in ('available','renewable','conventional',
         'unused','surplus')]+[es(float(r['cost'])/1e6),es(float(r['savings'])/1e6)]
        for r in rows('table_43h_4')],True)
    count+=match(document,['Escenario','Ren. mes','Δ ren.'],[
        [es(float(r['monthly_renewable'])/1000),
         es(float(r['difference_renewable'])/1000),
         es(float(r['difference_cost'])/1e6,3),es(r['share'],3),
         es(r['difference_share'],3),' / '.join(es(float(r[k])/1000,1)
         for k in ('solar','wind','biomass'))] for r in rows('table_43h_5')],True)
    count+=match(document,['Combustible','η'],[
        [es(r['efficiency']),es(r['monthly_mass']),es(r['hourly_mass']),
         es(r['difference_mass']),es(r['monthly_co2']),es(r['hourly_co2'])]
        for r in rows('table_44t_1')],True)
    count+=match(document,['Escenario','ΔE','R %'],[
        [es(float(r['renewable'])/1000),es(r['share'])]+[
         '–'.join(es(float(r[f'{fuel}_{key}_{bound}'])/1000)
         for bound in ('min','max')) for key in ('tonnes','co2_tonnes')
         for fuel in ('gas','diesel')] for r in rows('table_44t_2')],True)
    print('Verified all seven temporal tables:',count,'data rows')
 
if __name__=='__main__':
    verify(Document(sys.argv[1]))
