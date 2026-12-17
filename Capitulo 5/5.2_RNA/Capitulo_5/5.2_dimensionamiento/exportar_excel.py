from artifact_tool import Workbook,SpreadsheetFile
from pathlib import Path
import csv,math
P=Path(__file__).resolve().parent;O=P/'seleccion';wb=Workbook.create()
files={'Selección mensual':'seleccion_por_mes.csv','Resumen anchuras':'resumen_anchuras.csv','Ensayos anchura':'ensayos_anchuras.csv','Ensayos profundidad':'ensayos_profundidad.csv','Métricas globales':'metricas_globales.csv','Métricas mensuales':'metricas_mensuales.csv','Sumas mensuales 2019':'metricas_mensuales_2019_agregadas.csv','Remuestreo':'remuestreo_2019.csv','Sensibilidad':'sensibilidad_seleccionada.csv','Residuos':'residuos_seleccionada.csv','Auditoría inferencia':'auditoria_inferencia.csv'}
def val(v):
 if not v:return None
 if v in ('True','False'):return v=='True'
 try:
  x=float(v)
  if not math.isfinite(x):return None
  return int(x) if x.is_integer() and abs(x)<1e12 else x
 except ValueError:return v
s=wb.worksheets.add('LEEME'); data=[['Dimensionamiento RNA — Salta Capital','Descripción'],['Unidad de los errores','Escala original del archivo; unidad física no acreditada.'],['Ajuste / validación','2016–2018; 84480 y 20736 registros.'],['Prueba cronológica','2019; 35040 registros.'],['Criterio','Menor RMSE medio de tres semillas; 2019 no interviene.'],['Archivos de origen','CSV homónimos de la carpeta selección; datos de salida sin redondeo de selección.'],['Advertencia','Ninguna de las doce redes seleccionadas informó convergencia antes del límite.']]
s.get_range_by_indexes(0,0,len(data),2).values=data;s.get_range('A1:B1').format={'fill':'#17365D','font':{'bold':True,'color':'#FFFFFF'},'wrap_text':True};s.get_range('A:A').format.column_width=34;s.get_range('B:B').format.column_width=88;s.get_range('A2:B7').format.wrap_text=True;s.get_range('A2:B7').format.row_height=32
for title,name in files.items():
 with (O/name).open(encoding='utf-8-sig',newline='') as f:rows=list(csv.reader(f))
 s=wb.worksheets.add(title);n=len(rows[0]);s.get_range_by_indexes(0,0,len(rows),n).values=[rows[0]]+[[val(v) for v in r] for r in rows[1:]];rg=s.get_range_by_indexes(0,0,1,n);rg.format={'fill':'#17365D','font':{'bold':True,'color':'#FFFFFF'},'wrap_text':True,'row_height':32};s.get_range_by_indexes(0,0,len(rows),n).format.column_width=19;s.freeze_panes.freeze_rows(1)
 for i,h in enumerate(rows[0]):
  if any(t in h.lower() for t in ('rmse','mae','bias','mape','r2','sd_','mean_','seconds','p025','p975','diff','delta','sum_','percent','lag')):
   s.get_range_by_indexes(1,i,len(rows)-1,1).set_number_format('0.0000')
print(wb.inspect({'kind':'sheet','include':'id,name'}).ndjson)
SpreadsheetFile.export_xlsx(wb).save(str(P/'Resultados_dimensionamiento_RNA.xlsx'))
