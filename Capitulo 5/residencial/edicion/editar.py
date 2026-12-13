from pathlib import Path
import docx,sys,glob,csv,hashlib,re
from docx.shared import Cm,Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.run import Run
base=Path(__file__).resolve().parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else next(Path('upload').glob('*Paralelo*docx'))
assert hashlib.sha256(src.read_bytes()).hexdigest()=='eec359f4b03cd6ce5dd53c6262e7a8f09415b5732d428c4e0f66a4f7cf095ba2'
out=Path(sys.argv[2]) if len(sys.argv)>2 else Path('Tesis_Zanek_Revisada.docx')
assert src.resolve()!=out.resolve()
d=docx.Document(src)
p=d.paragraphs;tab=d.tables
orig=[q.text for q in p]
A={int(i):v.replace('\\n','\n') for i,v in [l.split(' ',1) for l in (base/'redaccion.txt').read_text('utf8').splitlines() if l.strip()]}
A[2932]='En cada conjunto mensual se reservaron observaciones para validar las cinco arquitecturas. Se adoptó una proporción aproximada de cuatro registros de entrenamiento por cada registro de validación. El error de esta última partición se utilizó para seleccionar la arquitectura del mes.'
A[3065]=orig[3065].replace('correspondiente al 80%','correspondiente a aproximadamente el 80 %')
A[3067]=orig[3067].replace('correspondiente al 20% restante','correspondiente a aproximadamente el 20 %')
A[1047]=orig[1047].replace(' el 10 de febrero','')
A[3062]+=' Las marcas horarias abarcan de las 00:00 a las 23:45. Los recuentos no identifican por sí solos los índices de los registros originales.'
A[3685]=orig[3685].replace('Tablas 5.7.2.1 y 5.7.2.2. Energía','Tablas 5.7.2.1 a 5.7.2.3. Suministros y energía')
A[1185]=orig[1185].replace('realizada el 16 de abril de 2025','realizada en 2025')
A[1406]='La búsqueda inicial comprendió publicaciones del período 2016–2026.'+orig[1406].split('2026.',1)[1]
A[1414]='El criterio temporal se aplicó a la bibliografía del período 2016–2026.'+orig[1414].split('2026.',1)[1]
A[1661]=orig[1661].replace('entre el 1 de diciembre de 2025 y el 25 de enero de 2026','en una ventana que abarcó parte de 2025 y 2026')
A[2363]=orig[2363].replace('París, 14 de enero de 2021.','París.')
A[2390]=orig[2390].replace('Argentina, 11 de octubre de 2016.','Argentina.')
for i in [1338,3692,6339]:
 for r in p[i].runs:
  if ', 16 de abril' in r.text or ', 7 de febrero' in r.text:r.text=r.text.replace(', 16 de abril','').replace(', 7 de febrero','')
 if re.search('16 de abril|7 de febrero',p[i].text):
  s=''.join(r.text for r in p[i].runs)
  first=True
  for r in p[i].runs:
   if r.text:r.text=(s.replace(', 16 de abril','').replace(', 7 de febrero','') if first else '');first=False
def setrun(q,s):
 rr=[r for r in q.runs if r.text]
 if not rr:return q.add_run(s)
 rr[0].text=s
 for r in rr[1:]:r.text=''
 return rr[0]
def setcaption(q,v):
 runs=[r for r in q.runs if r.text]
 assert runs[1].text.strip().isdigit(),q.text
 runs[2].text='. '+v
 for r in runs[3:]:r.text=''
 q.paragraph_format.keep_with_next=True
def mathtext(q,v):
 groups=[[]]
 for child in q._p:
  if child.tag==qn('m:oMath'):groups.append([])
  if child.tag==qn('w:r'):
   r=Run(child,q)
   if r.text:groups[-1].append(r)
 if len(groups)==2 and '|' not in v:v='| '+v
 parts=v.split('|')
 assert len(parts)==len(groups),(groups,v)
 for rr,x in zip(groups,parts):
  if not rr:
   assert not x.strip(),x
   continue
  rr[0].text=x
  for r in rr[1:]:r.text=''
bold={2646,2649,2651,2655,2660,2663,2810,2822,2847}
capt={2508,2816,2818,2829,2856,2858,2860}
for i,v in A.items():
 q=p[i]
 if i==2615:
  for element in q._p.xpath('.//w:t'):
   if element.text=='Cálculo de la declinación':element.text=v
   elif element.text==': ':element.text='. '
 elif i==2508:
  q.runs[0].text='Tabla ';q.runs[5].text='73';q.runs[7].text='. '+v.split('. ',1)[1]
 elif q._p.xpath('./m:oMath'):mathtext(q,v)
 elif q.style.name=='Caption' and q._p.xpath('.//w:fldChar'):setcaption(q,v)
 else:
  r=setrun(q,v)
  if not q.style.name.startswith('Heading'):
   r.bold=i in bold or i in capt
   if i in bold:
    q.paragraph_format.keep_with_next=True;q.paragraph_format.space_before=Pt(8)
    q.paragraph_format.first_line_indent=Cm(0);q.alignment=0
   if 2462<i<2884 and i not in bold|capt and i!=2749 and q.style.name=='Normal':
    r.font.name='Book Antiqua';r.font.size=Pt(12);r.italic=False
    q.alignment=3;pf=q.paragraph_format;pf.line_spacing=1.5;pf.first_line_indent=Cm(1.25);pf.space_before=Pt(0);pf.space_after=Pt(0);pf.widow_control=True
   if i==2749:
    r.font.name='Consolas';r.font.size=Pt(9.5);q.alignment=0;pf=q.paragraph_format;pf.first_line_indent=Cm(0);pf.left_indent=Cm(.15);pf.line_spacing=1.18;pf.keep_together=True
 if i in capt:
  for r in q.runs:
   if r.text:r.font.name='Book Antiqua';r.font.size=Pt(9.5);r.bold=True
  pf=q.paragraph_format;pf.keep_with_next=i not in [2818,2829];pf.keep_together=True;pf.line_spacing=1.12;pf.space_before=Pt(6);pf.space_after=Pt(6);pf.first_line_indent=Cm(0);q.alignment=1
for i in (2817,2828):
 q=p[i];q.paragraph_format.keep_with_next=True;q.paragraph_format.line_spacing=1.;q.alignment=1
for i in [2747,2681,2687,2539,2546,2613,2620,2632,2778,2795,2836]:p[i].paragraph_format.keep_with_next=True
for i in [2788]:
 p[i].paragraph_format.keep_with_next=False
for i in range(2462,2884):
 q=p[i]
 if i in A:continue
 if q._p.xpath('.//m:oMath|.//w:drawing|.//w:fldChar|.//w:bookmarkStart|.//w:pict|.//w:sectPr|.//w:object|.//w:br'):continue
 if q.text.strip() or (not 2779<i<2791 and not 2614<i<2620):
  q._p.getparent().remove(q._p)
# No se alteran expresiones de cálculo ni cifras de las tablas de entrada.
entries=[]
def cell(i,j,k,s):
 c=tab[i].cell(j,k)
 entries.append([i,j,k,c.text,s]);setrun(c.paragraphs[0],s)
cell(1,2,1,'Simulación de viviendas y contraste con EDESA. Estimación neuronal mensual con datos agregados y evaluación temporal.')
cell(1,2,2,'Energía residencial anual de Capital, error mensual de referencia y tiempo de ejecución. En las redes se comparan errores por arquitectura y desempeño temporal.')
cell(69,1,3,'Balance anual de Capital y referencia mensual provincial de 2016')
cell(73,0,2,'Viviendas sintéticas')
cell(74,0,0,'Mes')
cell(74,0,4,'Simulación inicial (GWh)')
cell(75,0,4,'Sesgo histórico − simulado (%)')
cell(76,5,0,'Sesgo histórico − simulado (%)')
cell(77,1,0,'Inicial')
cell(77,2,0,'Primer ensayo por equipos')
v=tab[77].add_row()
for c,x in zip(v.cells,['A3','935,55','2,8399','1,119','0,792']):c.text=x
entries.append([77,6,'fila','','A3 | 935,55 | 2,8399 | 1,119 | 0,792'])
cell(78,0,0,'Grupo');cell(78,0,1,'Generación (s)');cell(78,0,2,'Ciclo mensual (s)')
for i in range(72,82):
 t=tab[i]
 for nr,row in enumerate(t.rows):
  for c in row.cells:
   for par in c.paragraphs:
    pf=par.paragraph_format;pf.keep_with_next=nr<len(t.rows)-1;pf.keep_together=True;pf.space_after=Pt(2);pf.space_before=Pt(2);pf.line_spacing=1.;pf.first_line_indent=Cm(0)
    if i>=73:
     par.alignment=1
     for r in par.runs:
      r.font.name='Book Antiqua';r.font.size=Pt(8 if i in (73,79,81) else 9);r.bold=nr==0 or (i==77 and nr==6)
 if i in (73,74,75,76,77,78,79,80,81):
  ww={73:[1.85,2.65,2.25,2.35,2.4,2.5],74:[2.6,2.75,2.75,2.75,3.15],75:[1.7,2.8,2.9,3.5,3.1],76:[5,3,3,3],77:[3.95,2.55,2.9,2.5,2.1],78:[2,4,4],79:[1.65,1.6,2.65,2.7,2.7,2.7],80:[3.5,3.1,2.15,3.1,2.15],81:[1.1,2.25,2.25,1.95,2.25,2.25,1.95]}[i]
  t.autofit=False
  for c,w in zip(t.columns,ww):c.width=Cm(w)
  for row in t.rows:
   if len(set(c._tc for c in row.cells))==len(ww):
    for c,w in zip(row.cells,ww):c.width=Cm(w)
# Actualización del índice al abrir el archivo
settings=d.settings.element
field=settings.find(qn('w:updateFields'))
if field is None:field=OxmlElement('w:updateFields');settings.append(field)
field.set(qn('w:val'),'true')
# Figuras calculadas de las series del archivo de investigación.
folder=base if (base/'figura_26.png').exists() else base/'ult/edicion'
for i,fig in [(2788,'figura_26'),(2817,'figura_26_bis'),(2828,'figura_26_ter')]:
 q=p[i]
 for rr in list(q.runs):
  if rr._r.xpath('.//w:drawing'):q._p.remove(rr._r)
 if i==2788:
  for j in range(2780,2788):
   if p[j]._p.getparent() is not None:p[j]._p.getparent().remove(p[j]._p)
  q=q.insert_paragraph_before()
 im=q.add_run().add_picture(str(folder/(fig+'.png')),width=Cm(14.35));im._inline.docPr.set('descr',A[{2788:2788,2817:2818,2828:2829}[i]])
 q.alignment=1;pf=q.paragraph_format;pf.keep_with_next=True;pf.line_spacing=1.;pf.first_line_indent=Cm(0);pf.space_before=Pt(5);pf.space_after=Pt(1)
for i in [2462,2765,2884]:
 p[i].paragraph_format.page_break_before=True
for i in [2468,2527,2597,2640,2669,2705,2751,2865,2791,2833,2810,2822,2847]:
 pf=p[i].paragraph_format;pf.keep_with_next=True;pf.keep_together=True;pf.space_before=Pt(10);pf.space_after=Pt(6)
for i in (2490,2503,2535,2541,2548,2560,2566,2570,2575,2578,2601,2604,2608,2622,2629,2634,2683,2689,2765,2788,2797,2801,2838):
 pf=p[i].paragraph_format;pf.space_before=Pt(5);pf.space_after=Pt(4);pf.keep_together=True
for part in d.part.package.parts:
 if str(part.partname)=='/word/footer1.xml':
  for tt in part.element.xpath('.//w:t'):
   if 'Franco Zanek' in (tt.text or ''):tt.text=' '*77+'Mg. Franco Zanek'
# Actualizar los textos y las páginas almacenadas sin destruir campos PAGEREF.
import json
pages=json.loads((folder/'indice.json').read_text(encoding='utf-8'))
links=[q for q in d._element.xpath('.//w:sdtContent/w:p') if 'PAGEREF' in ''.join(q.xpath('.//w:instrText/text()'))]
assert len(links)==len(pages)==327
for ii,(q,(_,label,page)) in enumerate(zip(links,pages)):
 ts=q.xpath('.//w:t')
 if 142<=ii<=151:
  assert len(ts)==3 and label.startswith(ts[0].text+' ')
  ts[1].text=label.split(' ',1)[1]
 ts[-1].text=str(page)
d.save(out)
new=docx.Document(out);pp=new.paragraphs
assert len(new.tables)==len(tab)
assert len(new.inline_shapes)==len(d.inline_shapes)
ids={q._p:j for j,q in enumerate(d.paragraphs)}
def section(i):
 for k,label in [(50,'Resumen'),(270,'Capítulo 1'),(2456,'Antecedentes'),(2462,'Introducción del capítulo 5'),(2884,'Sección 5.1'),(3646,'Secciones 5.2 y 5.3'),(3680,'Conclusiones del capítulo 5'),(3730,'Referencias'),(6375,'Capítulo 6'),(6500,'Capítulo 7')]:
  if i<k:return label
 return 'Anexos'
with (out.parent/'cambios.csv').open('w',encoding='utf-8-sig',newline='') as fp:
 w=csv.writer(fp);w.writerow(['apartado','índice de origen','índice de destino','acción','texto revisado'])
 for i,q in enumerate(p):
  j=ids.get(q._p)
  if j is None and orig[i].strip():w.writerow([section(i),i,'','integrado en el apartado',''])
  elif j is not None and (pp[j].text!=orig[i] or i==2615):w.writerow([section(i),i,j,'reescrito',pp[j].text or A.get(i,'')])
 for i,j,k,a,b in entries:w.writerow(['Tabla en Word',i,str(j)+' / '+str(k),'celda o fila',b])
text='\n'.join(q.text for q in pp)
for v in ['31 de diciembre de 2016','hasta 2016','31/12/2016','horizonte histórico limitado','terminan en 2016','concluye en 2016','termina el 31']:assert v not in text,v
print(len(pp),len(tab),len(new.inline_shapes),len(A))
print('restantes',[(i,orig[i][:22])for i in range(2462,2884) if orig[i].strip() and p[i]._p in ids and orig[i]==pp[ids[p[i]._p]].text])
print('fechas',[(i,q.text[:45])for i,q in enumerate(pp) if re.search(r'\b\d{1,2} de (enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)\b',q.text,re.I)])
