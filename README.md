# 📊 Análisis y Predicción del Riesgo de Cierres de Negocios

> Proyecto Final — Grandes Volúmenes de Datos  
> Grado en Ingeniería Informática
> **Grupo 3:** Iván Barroso Serrano · Alejandro Ortega Núñez  


---

## 📌 Descripción

Este proyecto desarrolla un sistema de **Big Data** que analiza cómo evolucionan los negocios a lo largo del tiempo a partir de las reseñas de **Yelp**, con el objetivo de detectar señales tempranas de riesgo de cierre antes de que este ocurra.

El enfoque principal no es simplemente clasificar un negocio como abierto o cerrado, sino analizar su **evolución temporal**: cómo cambian sus valoraciones y su actividad mes a mes. De esta manera se pueden identificar patrones de deterioro progresivo que los valores finales no reflejan.

---

## 🎯 Objetivos

- Almacenar y gestionar grandes volúmenes de datos mediante un sistema Big Data (Hadoop/HDFS)
- Procesar los datos agrupándolos por negocio y por mes
- Analizar tendencias y diferencias entre negocios abiertos y cerrados
- Aplicar un modelo de Machine Learning para detectar situaciones de riesgo
- Identificar qué factores influyen más en el riesgo de cierre
- Visualizar los resultados de forma clara mediante dashboards

---

## 🏗️ Arquitectura del Sistema

```
┌─────────────────────────────────────────────────────────┐
│                        Docker                           │
│                                                         │
│   ┌─────────────┐        ┌──────────────────────────┐  │
│   │    HDFS     │◄──────►│      Apache Spark        │  │
│   │  (Hadoop)   │        │  - Procesamiento         │  │
│   │             │        │  - Análisis exploratorio  │  │
│   │ /data/      │        │  - Modelo IA (Reg. Log.) │  │
│   │  original/  │        └──────────────────────────┘  │
│   │  procesados/│                                       │
│   │  analiticas/│                                       │
│   └─────────────┘                                       │
└─────────────────────────────────────────────────────────┘
```

### Tecnologías utilizadas

| Componente | Tecnología |
|---|---|
| Almacenamiento distribuido | Apache Hadoop / HDFS |
| Procesamiento de datos | Apache Spark (PySpark) |
| Modelo de ML | Regresión Logística (MLlib) |
| Entorno de ejecución | Docker / Docker Compose |
| Lenguaje | Python |
| Dataset | Yelp Open Dataset |

---

## 📁 Estructura del Proyecto

```
analisis-riesgo-cierre-negocios/
│
├── scripts/
│   ├── 01_setup_hdfs.sh              # Configuración inicial de HDFS
│   ├── 02_load_data.sh               # Carga de datos originales a HDFS
│   ├── 03_procesamiento.py           # Limpieza y agrupación mensual
│   ├── 04_analisis_exploratorio.py   # Análisis y métricas por negocio
│   └── 05_modelo_ia.py               # Modelo de riesgo y predicciones
│
├── dashboards/
│   ├── dashboard1_contexto_general.png
│   ├── dashboard2_diferencias_estructurales.png
│   ├── dashboard3_analisis_por_negocio.png
│   ├── dashboard4_señales_de_riesgo.png
│   └── dashboard5_prediccion_riesgo.png
│
├── docker-compose.yml                # Configuración de servicios Docker
├── run_all.sh                        # Script principal de ejecución
├── .gitignore
└── README.md
```

---

## 🚀 Cómo Ejecutar el Proyecto

### Requisitos previos

- [Docker](https://docs.docker.com/) y Docker Compose instalados
- Dataset de Yelp descargado (ver sección Dataset)

### 1. Clonar el repositorio

```bash
git clone https://github.com/TU_USUARIO/analisis-riesgo-cierre-negocios.git
cd analisis-riesgo-cierre-negocios
```

### 2. Colocar los datos de Yelp

Descarga `business.json` y `review.json` desde el [Yelp Open Dataset](https://business.yelp.com/data/resources/open-dataset/) y colócalos en la raíz del proyecto:

```
analisis-riesgo-cierre-negocios/
├── business.json   ← aquí
├── review.json     ← aquí
└── ...
```

### 3. Levantar los servicios

```bash
docker-compose up -d
```

### 4. Ejecutar el pipeline completo

```bash
bash run_all.sh
```

Este script ejecuta en orden:
1. Configuración de HDFS
2. Carga de los datos originales
3. Procesamiento inicial
4. Análisis exploratorio
5. Modelo de IA y generación de predicciones

---

## 🔬 Desarrollo del Proyecto

### Procesamiento de datos
Los datos se limpian, se seleccionan las columnas relevantes y se agrupan por negocio y mes, calculando métricas como número de reseñas, valoración media y desviación estándar.

### Análisis exploratorio
Se analizan tendencias temporales, diferencias entre negocios abiertos y cerrados, y variaciones por ciudad y estado.

### Modelo de IA
Se aplica un modelo de **regresión logística** con las siguientes variables:

- Valoración media mensual
- Número de reseñas
- Desviación estándar de las valoraciones
- Diferencia de valoración respecto al mes anterior
- Diferencia de reseñas respecto al mes anterior
- Meses activos del negocio

Un mes se considera **de riesgo** cuando la valoración media cae más de 0,5 puntos respecto al mes anterior **y** el número de reseñas disminuye simultáneamente.

El modelo se evalúa con la métrica **AUC (Área bajo la curva ROC)**.

---

## 📈 Visualizaciones

El proyecto incluye 5 dashboards generados con los resultados del análisis:

| Dashboard | Descripción |
|---|---|
| Dashboard 1 | Evolución general de la actividad y la valoración media |
| Dashboard 2 | Diferencias estructurales entre negocios (abiertos vs cerrados, por ubicación) |
| Dashboard 3 | Análisis individual: antigüedad, valoración y estabilidad por negocio |
| Dashboard 4 | Señales de riesgo: patrones que preceden a situaciones críticas |
| Dashboard 5 | Resultados del modelo predictivo: ranking de negocios por nivel de riesgo |

---

## 🔍 Principales Hallazgos

- La **actividad** (número de reseñas) cae antes que la valoración media, lo que la convierte en un indicador clave de riesgo temprano.
- Los negocios cerrados tienen una valoración media ligeramente inferior (3,54 vs 3,65) y menos actividad mensual (2,02 vs 2,06 reseñas).
- La **estabilidad** de las valoraciones es tan importante como la media: negocios con valoraciones muy variables pueden estar en riesgo aunque su media sea aceptable.
- La mayoría de los negocios presentan niveles bajos de riesgo; solo una minoría muestra un porcentaje alto de meses en riesgo.

---

## 🔮 Mejoras Futuras

- Incorporar variables adicionales: tipo de negocio, categoría, rango de precios
- Probar modelos más avanzados: árboles de decisión, Random Forest, XGBoost
- Refinar la definición de "mes en riesgo" con umbrales ajustables
- Ampliar los dashboards con filtros interactivos por ciudad, estado y periodo

---

## 📚 Bibliografía

- [Apache Hadoop](https://hadoop.apache.org/)
- [Apache Spark](https://spark.apache.org/)
- [Yelp Open Dataset](https://business.yelp.com/data/resources/open-dataset/)
- [Docker](https://docs.docker.com/)

---

## ⚠️ Nota sobre el Dataset

Los archivos `business.json` y `review.json` **no están incluidos** en este repositorio debido a su tamaño. Deben descargarse directamente desde el [Yelp Open Dataset](https://business.yelp.com/data/resources/open-dataset/) antes de ejecutar el proyecto.
