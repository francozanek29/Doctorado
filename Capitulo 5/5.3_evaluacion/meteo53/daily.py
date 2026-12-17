from zipfile import ZipFile
from pathlib import Path
from lxml import etree as E
import re, csv, datetime as dt, io
D=Path(__file__).parent
z=ZipFile(D/'smn_datos_meteorologicos_1991_2020.xlsx'); ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}; ss=[''.join(x.itertext()) for x in E.fromstring(z.read('xl/sharedStrings.xml'))]; print('station index',[i for i,s in enumerate(ss) if s.strip()=='SALTA AERO']); rows=[]
def get(row):
 a={}
 for c in row:
  v=c.findtext('s:v',namespaces=ns)
  if v is not None:a[re.match(r'[A-Z]+',c.get('r')).group()]=ss[int(v)] if c.get('t')=='s' else v
 return a
# streaming split by row; parse only station rows
with z.open('xl/worksheets/sheet1.xml') as f:
 buf=b''
 while chunk:=f.read(4*1024*1024):
  parts=(buf+chunk).split(b'</row>');buf=parts.pop()
  for p in parts:
   if b'<v>87047</v>' not in p:continue
   p=p[p.rfind(b'<row '):]+b'</row>';a=get(E.fromstring(p.replace(b'x14ac:dyDescent',b'dyDescent'),parser=E.XMLParser(recover=True))) if False else None
   # wrap to supply namespace
   a=get(E.fromstring(b'<wrap xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:x14ac="http://schemas.microsoft.com/office/spreadsheetml/2009/9/ac">'+p+b'</wrap>')[0]);
   if a.get('A')!='87047':continue
   day=dt.date(1899,12,30)+dt.timedelta(days=int(float(a['C'])))
   if day.year==2020:rows.append([day.isoformat(),a.get('D',''),a.get('E',''),a.get('F',''),a.get('M',''),'SMN 1991-2020'])
with ZipFile(D.parent/'Datos-diarios-2021-2026-16122026.zip') as z:
 f=io.TextIOWrapper(z.open('smn_datos_meteorologicos_desde_2021.lst'),encoding='latin1');
 for line in f:
  a=line.strip('\r\n').split('\t');
  if len(a)<14 or a[0].strip()!='87047':continue
  day=dt.datetime.strptime(a[2].strip(),'%d/%m/%Y').date()
  if 2021<=day.year<=2025:rows.append([day.isoformat(),*[a[i].strip() for i in [3,4,5,12]],'SMN 2021-2026'])
rows.sort();print(len(rows),rows[:2],rows[-2:]);
with open(D/'daily_raw.csv','w',newline='') as f:w=csv.writer(f);w.writerow(['fecha','Tmax','Tmin','Tmedia','HRmedia','fuente']);w.writerows(rows)
