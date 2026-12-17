# Ejecución de los capítulos 5 y 6 — Tesis Zanek

## 1. Preparación

### 1.1. Descarga y estructura

El repositorio contiene el código de los capítulos 5 y 6. Para ejecutar el procedimiento completo es **obligatorio** descargar y extraer también [`Tesis_Zanek_Entradas_Ejecucion.zip`](./Tesis_Zanek_Entradas_Ejecucion.zip). Los dos Excel por sí solos no son suficientes.

- Si se descargan los dos ZIP (`Tesis_Zanek_Codigo_Capitulos_5_y_6_final.zip` y `Tesis_Zanek_Entradas_Ejecucion.zip`), descomprimirlos en el mismo directorio. Ambos contienen la carpeta raíz `Tesis_Zanek_Codigo_Capitulos_5_y_6`; combinar sus contenidos conservando las rutas relativas.
- Si se clona o descarga el repositorio de GitHub, extraer el ZIP de entradas en un directorio temporal y copiar **el contenido** de su carpeta `Tesis_Zanek_Codigo_Capitulos_5_y_6` a la carpeta que contiene `requirements.txt`, combinando las carpetas `Capitulo 5` y `Capitulo 6`. No introducir una segunda carpeta raíz dentro del repositorio ni cambiar los nombres de los archivos.

La estructura de trabajo debe quedar así (se muestran solamente los elementos principales):

```text
raíz del repositorio/
├── README.md
├── requirements.txt
├── Capitulo 5/
│   ├── 5.1_residencial/
│   ├── 5.2_RNA/
│   │   └── BaseDatos20162019.xlsx
│   └── 5.3_evaluacion/
│       └── BaseDatos20202025.xlsx
└── Capitulo 6/
    ├── actualizacion_cap6_2025/
    └── cierre_final/
```

El ZIP de entradas aporta los datos, los pesos neuronales y los archivos intermedios de la campaña original necesarios para omitir el entrenamiento, así como los parámetros de calibración. No contiene las predicciones definitivas de 2020–2025 ni las soluciones finales del capítulo 6. No es necesario descargar los dos Excel por separado: ya están incluidos en el ZIP de entradas. El código y las entradas se distribuyen por separado.

### 1.2. Entorno de ejecución

Usar Python 3.13.5, desde la carpeta raíz del repositorio. Instalar las dependencias:

```bash
python -m venv .venv
```

Activar el entorno en Windows (PowerShell): `.venv\Scripts\Activate.ps1`; en Linux/macOS: `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
```

Para reproducir el entorno numérico, usar un hilo de BLAS y backend no interactivo de matplotlib. En PowerShell:

```powershell
$env:OPENBLAS_NUM_THREADS="1"
$env:OMP_NUM_THREADS="1"
$env:MKL_NUM_THREADS="1"
$env:MPLBACKEND="Agg"
```

En Linux/macOS:

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 MPLBACKEND=Agg
```

### 1.3. Orden y condiciones de ejecución

Los comandos de cada apartado indican su carpeta de trabajo, relativa a la raíz. Volver a la raíz antes de cambiar de apartado. No ejecutar los módulos auxiliares individualmente si el controlador los importa. Para la reproducción completa con los modelos neuronales originales, seguir el orden: sección 5.1 → sección 5.2 (apartado 4.2 de este README) → sección 5.3 → capítulo 6. El apartado 4.1 es opcional y solo corresponde al reentrenamiento. La extracción de los archivos nacionales del SMN también es opcional si se dispone de `daily_raw.csv`.

Ejecutar **un comando por vez**, esperar a que termine correctamente antes de iniciar el siguiente y evitar otros procesos intensivos durante los experimentos. Esto no implica desactivar el paralelismo interno del modelo residencial (`--workers 4`), que forma parte de su configuración experimental. Mantener las semillas y los parámetros indicados. Si un programa de optimización con límite temporal no obtiene una solución y termina con un error, repetir ese mismo comando de forma aislada, sin modificar sus parámetros. No utilizar salidas parciales de un comando fallido para continuar el flujo.

Los tiempos de cálculo dependen del hardware, del entorno y de la carga de procesamiento. En los procedimientos sujetos a límites temporales también pueden variar las soluciones, las cotas, la convergencia y el número de iteraciones, aun manteniendo las semillas y los parámetros experimentales. Se recomienda conservar una copia de las entradas originales antes de reentrenar.

## 2. Entradas necesarias

| Ubicación relativa a la raíz | Archivos |
| --- | --- |
| `Capitulo 5/5.1_residencial/Capitulo 5/residencial/data/` | `equipos.csv`, `distribuciones_entrada.csv`, `cuotas.json`, `referencia_energetica.csv`, `referencia_anual.csv`, `sasa_iem_2000_2016.csv`, `sasa_meteostat_subset.csv.gz` |
| `Capitulo 5/5.2_RNA/` | `BaseDatos20162019.xlsx` |
| `Capitulo 5/5.3_evaluacion/` | `BaseDatos20202025.xlsx`, `historicos_CAMMESA_72.csv` |
| `Capitulo 5/5.3_evaluacion/meteo53/` | `daily_raw.csv` (reconstrucción meteorológica) |
| `Capitulo 5/5.2_RNA/Capitulo_5/5.2_dimensionamiento/` | Campañas `comparacion`, `comparacion_500`, `ampliacion_500`, `comparacion_1500`, `profundidad`, `profundidad_final` (solo para omitir entrenamiento) |
| `Capitulo 5/5.2_RNA/RNA_5.2_5.3/resultados/01` a `12` | Modelos y archivos intermedios de arquitectura fija (solo para omitir entrenamiento) |
| `Capitulo 6/cierre_final/paso1/codigo/meta_results/` | `cal_AG_True.json`, `cal_ABC_True.json` |
| `Capitulo 6/actualizacion_cap6_2025/codigo_original/meta_results/` | Los mismos archivos de calibración, en sus rutas originales |

Los Excel 2016–2019 y 2020–2025 son los archivos de entrada suministrados por el autor. No se sustituyen por datos descargados o actualizados. La reconstrucción climática no representa mediciones originales a intervalos de 15 minutos.

## 3. Sección 5.1 — Modelo residencial

Carpeta: `Capitulo 5/5.1_residencial/`.

```bash
python ejecutar_todo.py --out ejecucion --pares 3 --semillas 10 --workers 4
python residencial_2016/contraste_equipamiento.py --out ejecucion
```

El primer comando reconstruye la meteorología, realiza tres pares secuencial/paralelo, nueve realizaciones adicionales, análisis y pilotos, y calcula consumos individuales. Semilla principal 1951; adicionales 1952–1960. Las salidas se generan en `ejecucion/`. Para repetir, usar otra carpeta de salida vacía. El Excel de la sección 5.2 es una entrada original independiente; este controlador no genera ese Excel.

## 4. Sección 5.2 — Redes neuronales

### 4.1. Entrenamiento opcional

Omitir todo este apartado si se han extraído los archivos de la campaña original del ZIP de entradas. Para entrenar desde cero, trabajar en una copia y ejecutar desde `Capitulo 5/5.2_RNA/Capitulo_5/5.2_dimensionamiento/`:

```bash
python comparar.py "../../BaseDatos20162019.xlsx" 1 12
python comparar_500.py "../../BaseDatos20162019.xlsx" 1 12
python comparar_ampliacion.py "../../BaseDatos20162019.xlsx" 1 12
python comparar_1500.py "../../BaseDatos20162019.xlsx" 1 12
python comparar_profundidad.py "../../BaseDatos20162019.xlsx"
python comparar_profundidad_final.py "../../BaseDatos20162019.xlsx"
```

Los cuatro primeros scripts reciben los meses inicial y final. Los dos de profundidad procesan los 12 meses automáticamente. Se conservan las semillas, arquitecturas, criterios de selección y presupuestos originales. La campaña puede requerir tiempo considerable. Para el control de arquitectura fija, desde `Capitulo 5/5.2_RNA/RNA_5.2_5.3/`:

```bash
python entrenar.py "../BaseDatos20162019.xlsx" 1 12
python refinar.py "../BaseDatos20162019.xlsx" 1 12
```

### 4.2. Cálculo de resultados con los modelos disponibles (obligatorio)

Carpeta: `Capitulo 5/5.2_RNA/Capitulo_5/5.2_dimensionamiento/`:

```bash
python resumir_seleccion.py "../../BaseDatos20162019.xlsx"
```

Genera `seleccion/` con pesos seleccionados, predicciones, métricas, resultados de la selección y sensibilidad. Utiliza los archivos de las campañas de 4.1, ya sea originales o recién entrenados. El exportador de Excel archivado no es necesario: las tablas numéricas se generan directamente en CSV.

Carpeta: `Capitulo 5/5.2_RNA/`:

```bash
python analisis_nuevo.py "BaseDatos20162019.xlsx"
python momentos_bloques.py "BaseDatos20162019.xlsx"
```

Genera los contrastes estadísticos, métricas y `nuevos/particiones_dias.csv`, necesario para 5.3.

Carpeta: `Capitulo 5/5.2_RNA/RNA_5.2_5.3/`:

```bash
python resumir_verificar.py "../BaseDatos20162019.xlsx"
python diagnosticos_extra.py "../BaseDatos20162019.xlsx"
python ampliar_diagnosticos.py "../BaseDatos20162019.xlsx"
python diagnosticos_temporales.py
```

Este último bloque calcula las tablas de control de arquitectura fija. No alimenta la demanda de 2025: esta usa los modelos mensuales seleccionados de 4.2. Se conservan los nombres originales de los scripts, incluidos aquellos que calculan métricas y contienen comprobaciones internas.

## 5. Sección 5.3 — Evaluación histórica 2020–2025

Carpeta: `Capitulo 5/5.3_evaluacion/`.

```bash
python meteo53/recrear_matriz.py
python meteo53/simular.py
python meteo53/diagnosticos.py
python final53/simular.py
python final53/validacion.py
```

El primer comando es obligatorio incluso cuando se dispone del Excel climático definitivo: crea `meteo53/training.npy`. Los dos siguientes reconstruyen y evalúan el clima desde `daily_raw.csv`; pueden omitirse si solo se desea calcular la demanda a partir del Excel definitivo. Los últimos dos producen las 210.432 predicciones cuartohorarias, sus agregaciones y el contraste histórico de los 72 meses con CAMMESA. La demanda de 2025 procede de `final53/predicciones_2020_2025.csv`. No se reentrena con 2020–2025.

Los scripts `meteo53/extract.py` y `meteo53/daily.py` son opcionales y solo sirven para reconstruir `daily_raw.csv` a partir de los archivos nacionales SMN originales, no incluidos en los respaldos disponibles. `extract.py` utiliza libarchive de Linux; para prescindir de él se puede extraer manualmente el RAR original en `meteo53/`. Para ejecutar `daily.py` se requieren `meteo53/smn_datos_meteorologicos_1991_2020.xlsx` y `Datos-diarios-2021-2026-16122026.zip` en la carpeta 5.3. No son necesarios con el `daily_raw.csv` original entregado.

## 6. Capítulo 6 — Dimensionamiento y optimización

Desde la raíz:

```bash
python "Capitulo 6/preparar_entrada.py"
```

Genera las entradas mensuales y los 35.040 registros de 2025 en las dos rutas del capítulo 6. No utilizar demanda de otros años.

Carpeta: `Capitulo 6/actualizacion_cap6_2025/`:

```bash
python codigo_original/ejecutar_2025.py .
python codigo_original/complementos_2025.py
```

Calcula los escenarios principales de asignación mensual, horaria, sensibilidad y carteras. Salidas en `resultados/`.

Carpeta: `Capitulo 6/cierre_final/paso1/`:

```bash
python ejecutar_pendientes.py algoritmos
python ejecutar_pendientes.py contratos
python evaluar_s1_2025.py
python evaluar_s2_s3_2025.py
python ejecutar_restantes_s1.py calibration
python ejecutar_restantes_s1.py scaling
python ejecutar_restantes_s1.py hourly
python ejecutar_restantes_s1.py risk
python codigo/s5_verify.py
```

Estos comandos ejecutan AG/ABC, contratación, evaluaciones S1–S3, calibración, escalabilidad e incertidumbre. Las configuraciones de referencia proceden de los JSON originales `cal_AG_True.json` y `cal_ABC_True.json`. Los módulos históricos contienen valores iniciales que los controladores reemplazan por los vectores de 2025. No ejecutar esos módulos aisladamente para replicar los resultados publicados.

Refinamientos trimestrales de riesgo:

```bash
python refinar_riesgo.py 0 60
python refinar_riesgo.py 1 60
python refinar_riesgo.py 2 60
```

**Salvedad:** los respaldos no registran el límite de tiempo solicitado originalmente para estos tres comandos. Se propone 60 s para permitir las 200 iteraciones máximas que admite el código; no se afirma que sea el límite original. Los tiempos observados en el respaldo fueron 3,976 s, 3,328 s y 33,922 s, respectivamente. Los casos 0 y 1 alcanzaron la certificación; el caso 2 alcanzó el límite de 200 iteraciones y no fue certificado como óptimo. El límite temporal puede modificar las soluciones y cotas obtenidas en otros equipos. Los scripts de evaluación y calibración pueden requerir un tiempo considerable. Ejecutar los tres refinamientos de forma consecutiva, no simultánea. El presupuesto de 60 s permitió reproducir los costos y las cotas de referencia en las pruebas realizadas, con una cantidad de iteraciones que puede variar.

## 7. Resultados y alcance

Las salidas se generan en las rutas indicadas; los archivos originales de entrada no se modifican por el flujo principal. El código de cálculo conserva sus ecuaciones, semillas y parámetros. La ruta del Excel 2016–2019 se ha actualizado en `recrear_matriz.py` para coincidir con su nombre de entrega. Las dependencias y comandos anteriores permiten repetir el flujo sin necesitar el manuscrito Word ni auditorías externas. La ejecución de los comandos obligatorios con las entradas originales y sin reentrenamiento neuronal reprodujo los resultados científicos principales de la tesis, incluidos los balances del modelo residencial, las métricas de la sección 5.2, las predicciones 2020–2025 y los indicadores principales de optimización. El entrenamiento neuronal completo desde cero y la extracción de los archivos nacionales del SMN son opcionales y no se incluyen en esa comprobación. No se garantiza igualdad absoluta en las mediciones de tiempo ni en las soluciones individuales de los experimentos con presupuesto temporal.

Como referencias para interpretar los resultados obtenidos (no son archivos de entrada):

| Indicador | Valor publicado en la tesis |
| --- | ---: |
| Consumo residencial anual 2016 | 440.401692 GWh |
| RMSE mensual residencial | 1.9667 GWh |
| MAPE mensual residencial | 4.9292 % |
| RMSE global de ajuste RNA | 12.4997 MWh/intervalo |
| RMSE global de validación RNA | 13.4823 MWh/intervalo |
| RMSE de prueba cronológica 2019 | 15.5726 MWh/intervalo |
| MAPE mensual 2020–2025 | 3.89 % |
| Demanda anual estimada de 2025 | 4648850.583 MWh |
| Demanda anual normalizada S5-Capital | 849422.332 MWh |
| Participación renovable mensual S5-Capital D | 100 % |
| Costo anual S5-Capital D, resolución mensual | 43.19 millones USD |
| Participación renovable horaria S5-Capital D | 64.9222 % |
| Energía renovable horaria S5-Capital D | 551463.874 MWh |
| Costo anual S5-Capital D, resolución horaria | 74.79 millones USD |
