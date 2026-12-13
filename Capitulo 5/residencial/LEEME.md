# Demanda residencial de Salta Capital y su relación con la planificación

La versión de lectura es **Tesis_Zanek_Revisada.docx**. El documento **Seccion_5_1_Zanek.pdf** reproduce las páginas 371 a 405 de la versión en PDF. La paginación en Word puede variar según las fuentes, la impresora y la actualización de campos.

## Qué se revisó

La sección 5.1 se reescribió desde la descripción de las encuestas hasta las conclusiones de 5.1.8. El año 2016 identifica las campañas, la meteorología y la facturación contrastada. El resumen y el capítulo 1 explican las unidades de análisis. La transición a 5.2 y las conclusiones de 5.4 distinguen el modelo por artefactos de las redes. El capítulo 6 especifica la procedencia de la demanda de S1, S4 y S5. El capítulo 7 recoge los hallazgos y sus límites. El anexo 1 distingue las distribuciones de encuesta y la selección de viviendas. Las secciones sobre validación neuronal explican la función del conjunto de validación en la elección de las arquitecturas.

Los índices de párrafos de `edicion/cambios.csv` empiezan en cero. Los párrafos cuyas ideas se integraron en otras partes de la sección se identifican por su posición de origen. Las referencias del índice se contrastaron con los títulos y las páginas de la versión renderizada. Los resultados de las redes y de la optimización se conservan. Las salidas de 5.1 no se utilizan como entradas de esos cálculos.

## Comprobaciones

Usar una copia de trabajo. Se probó la verificación con Python 3.12 en Linux. Desde la carpeta que contiene este archivo, ejecutar los comandos siguientes.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -B verificar.py
python -B residencial_2016/paralelo_2016.py --workers 4 --repeats 1 --out comprobacion_nueva
```

En Windows se puede activar el entorno con `.venv\Scripts\activate`. La verificación lee el manifiesto SHA-256, contrasta los indicadores residenciales, los tiempos por etapa y estrato, las 24 planillas neuronales, los 120 RMSE y las 12 selecciones. La base general contiene 140.064 registros y se contabilizaron 140.047 filas numéricas completas por conjunto de arquitecturas. Se validan también las tablas 107 y 108 y los balances de las salidas mensuales y horarias archivadas de S5. El procedimiento usa las predicciones existentes. No reentrena las redes ni vuelve a optimizar.

La ejecución con cuatro procesos genera 300.000 viviendas con semilla 1951. Produce las energías de doce meses a partir de la serie meteorológica reconstruida incluida en `residencial_2016/resultados`. El programa contrasta cada mes sin ponderar con la referencia, con tolerancia relativa de 1e-12 y absoluta de 1e-12 GWh para admitir diferencias de redondeo en doble precisión. La carpeta `edicion/confirmacion` conserva una ejecución nueva de esta revisión. La diferencia máxima fue 0 GWh. Esta repetición comprobó la energía y se mantuvo separada de la muestra de tiempos de la tesis.

Para repetir la comparación de tiempos pueden usarse cinco pares de ejecuciones.

```bash
python -B residencial_2016/paralelo_2016.py --benchmark --workers 4 --repeats 5 --out tiempos_nuevos
```

Las tablas 77 bis, 77 ter y 77 quater emplean el entorno y los diez registros de `residencial_2016/benchmark`. La mediana de la ejecución completa fue de 42,594 s con un proceso y de 27,150 s con cuatro. Cada equipo tendrá su propio tiempo. El protocolo histórico de la tabla 77 utiliza otra unidad de trabajo.

## Fuentes y alcance de la evidencia

| Resultado | Archivo principal |
|---|---|
| Sensibilidad al exponente de admisión | edicion/pilotos_A3.csv |
| Ocho realizaciones de H2 con correlación latente fija de 0,35 | edicion/H2_semillas.csv |
| Simulación inicial, H1, H2 y referencia estacional | edicion/comparacion.csv |
| Errores mensuales de A3 y proyección de Capital | edicion/balances_GWh.csv |
| Variables meteorológicas y ventanas de contraste | residencial_2016/resultados/meteo_2016_reconstruida.csv e imputacion_validacion_2014_2015.csv |
| Serie horaria de entrada y ejecución por categoría | residencial_2016/resultados y residencial_2016/benchmark |
| Comparación con el Word y cálculos de control | verificar.py, edicion/control.py y verificacion.log |
| Estimación neuronal | RNA, particiones.csv y rna_indicadores.csv |
| Demanda de S1 y resultados S5 | Capitulo 6/reconstruccion/demanda.csv y Capitulo 6/s5_results |

La serie de la tabla 74 se contrasta mensualmente a escala provincial. La energía de las viviendas para el departamento Capital se pondera por 146.268 / 300.000. La facturación de 437,618957 GWh surge del [Anuario Estadístico de Salta, tablas 5.7.2.1 a 5.7.2.3](https://estadisticas.salta.gov.ar/web/archivos/anuarios/anuario2016-2017/anuario2016-2017v2.pdf#page=268). El máximo local de junio es una estimación. La selección de parámetros de A3 fue retrospectiva.

Se conservaron los programas, planillas y fuentes activas del ZIP recibido. De su archivo histórico anidado se extrajeron las series de comparación, las semillas de H2 y los pilotos de A3 utilizados para esta revisión. El ZIP anterior completo queda en el original del autor. Las métricas de imputación se verifican con las ventanas archivadas. Este paquete no reconstruye la adquisición original de las observaciones meteorológicas ni el antiguo programa por minuto. Para los programas auxiliares del capítulo 6 deben consultarse sus propios requisitos y archivos de entrada. Revisar las licencias y permisos de los datos de terceros antes de publicarlos.

## Reproducción de la edición

Para regenerar las figuras en una copia de trabajo, ejecutar `python edicion/figuras.py`. Para reproducir la edición desde el Word adjunto original se necesita el archivo con SHA-256 `eec359f4b03cd6ce5dd53c6262e7a8f09415b5732d428c4e0f66a4f7cf095ba2`. El programa no sobrescribe el documento de partida.

```bash
mkdir revision
python edicion/editar.py "Tesis_Zanek_Cierre_Paralelo_Definitivo(2).docx" revision/tesis.docx
```

El programa incorpora los textos de `edicion/redaccion.txt`, las figuras calculadas y la paginación de referencia de `edicion/indice.json`. Escribe el documento y el registro de cambios en la carpeta de salida. El manifiesto corresponde a la versión distribuida. Cualquier regeneración en otro entorno puede modificar las firmas binarias de gráficos o documentos.
