from pyspark.sql import SparkSession
from pyspark.sql.window import Window
from pyspark.sql.functions import (avg, lag, col, when, countDistinct, max)

from pyspark.ml.feature import VectorAssembler
from pyspark.ml.classification import LogisticRegression
from pyspark.ml.evaluation import BinaryClassificationEvaluator

# Se crea la sesión Spark para poder trabajar con los datos
spark = SparkSession.builder \
    .appName("Modelo de Riesgo Temprano de Cierre") \
    .getOrCreate()

# Se uttiliza esta linea para reducir la cantidad de logs que se muestran en consola
spark.sparkContext.setLogLevel("ERROR")

print("Sesión Spark iniciada")

# Se cargan el dataset procesado desde la carpeta procesados en HdatasetS
dataset = spark.read.parquet("hdfs://namenode:9000/data/procesados/valoracion_por_mes")

# Se crean variables para comparar el estado actual de un negocio con su estado el mes anterior

# Se agrupan los datos por negocio y se ordenan por mes
window = Window.partitionBy("business_id").orderBy("anio_mes")

# Se obtienen las medias de las valoraciones y el número de reseñas del mes anterior
dataset = dataset.withColumn("media_valoracion_mes_anterior", lag("media_estrellas").over(window)) \
       .withColumn("num_resenas_mes_anterior", lag("num_resenas").over(window))

# Se calculan las diferencias entre la media de estrellas actual y las pasadas, y el número de reseñas actuales y las pasadas
dataset = dataset.withColumn(
    "diferencia_media_estrellas",
    col("media_estrellas") - col("media_valoracion_mes_anterior")
).withColumn(
    "diferencia_num_resenas",
    col("num_resenas") - col("num_resenas_mes_anterior")
)

# Se considera que un negocio está en riesgo de cierre cuando la valoración media ha bajado bastante con respecto al mes anterior 
# y el número de reseñas ha disminuido, si se cumple esta condición se considera que es un mes de riesgo para el negocio.
dataset = dataset.withColumn(
    "riesgo",
    when(
        (col("diferencia_media_estrellas") < -0.5) &
        (col("diferencia_num_resenas") < 0),
        1
    ).otherwise(0)
)

# Se calcula cuantos meses ha estado activo cada negocio (ha tenido reseñas)
meses_activo = dataset.groupBy("business_id") \
    .agg(countDistinct("anio_mes").alias("meses_activo"))

# Se añade esta columna al dataset para que cada registro tenga los meses activos de cada negocio
dataset = dataset.join(meses_activo, on="business_id")

# Se vuelven a eliminar filas con valores nulos que se hayan podido generar
dataset = dataset.dropna()

# Se eligen las variables que se van a utilizar para que el modelo pueda detectar situaciones de riesgo
variables_escogidas = [
    "media_estrellas",
    "num_resenas",
    "desviacion_estrellas",
    "diferencia_media_estrellas",
    "diferencia_num_resenas",
    "meses_activo"
]

# VectorAssembler une todas las variables en una sola columna para que Spark pueda entranar el modelo
assembler = VectorAssembler(
    inputCols=variables_escogidas,
    outputCol="variables_escogidas"
)

dataset_modelo = assembler.transform(dataset)

# Se dividen los datos en conjunto de entrenamiento 80% y conjunto de prueba 20%
train, test = dataset_modelo.randomSplit([0.8, 0.2], seed=42)

# Se utiliza un modelo de regresión logística, el cual usa la columna con las variables y la columna de riesgo para evaluar
regresion_logistica = LogisticRegression(
    featuresCol="variables_escogidas",
    labelCol="riesgo",
    maxIter=20
)
# Se entrena el modelo con los datos de entrenamiento
modelo = regresion_logistica.fit(train)
print("El modelo se ha entrenado correctamente.")

# Una vez entrenado el modelo, se hacen pruebas con los datos de test
testeo = modelo.transform(test)

# Para evaluar el modelo se utiliza el AUC que es el area bajo la curva, cuanto más cerca de 1 mas fiable es el modelo.
evaluator = BinaryClassificationEvaluator(
    labelCol="riesgo",
    metricName="areaUnderROC"
)
auc = evaluator.evaluate(testeo)


print("El AUC del modelo ha dado como resultado:", auc)

# Se muestran los coeficientes de cada variable para ver su importancia en el modelo
coeficientes = modelo.coefficients.toArray()
print("\nImportancia de las variables:")
for f, c in zip(variables_escogidas, coeficientes):
    print(f"{f}: {c:.4f}")


# Ahora seleccionamos las columnas necesarias para mas adelante hacer las visualizaciones
predicciones_mensuales_riesgo = testeo.select(
    col("business_id"),
    col("anio_mes"),
    col("media_estrellas"),
    col("num_resenas"),
    col("diferencia_media_estrellas"),
    col("diferencia_num_resenas"),
    col("meses_activo"),
    col("prediction").alias("riesgo_predicho")
)

# Se guardan las analiticas en HDFS /data/analiticas/predicciones_mensuales_riesgo
print("Guardando resultados del modelo en HDFS")

predicciones_mensuales_riesgo.write \
    .mode("overwrite") \
    .option("header", "true") \
    .csv("hdfs://namenode:9000/data/analiticas/predicciones_mensuales_riesgo")

print("Datos almacenados correctamente en /datos/analiticas/predicciones_mensuales_riesgo")


# Se agrupan los resultados por negocio y se calcula el porcentaje de meses en riesgon y el último mes analizado
riesgo_por_negocio = testeo.groupBy("business_id") \
    .agg(
        avg("prediction").alias("porcentaje_meses_riesgo"),
        max("anio_mes").alias("ultimo_mes_analizado")
    )

# Se guardan las analiticas en HDFS /data/analiticas/riesgo_por_negocio
print("Guardando resultados del modelo en HDFS")

riesgo_por_negocio.write \
    .mode("overwrite") \
    .option("header", "true") \
    .csv("hdfs://namenode:9000/data/analiticas/riesgo_por_negocio")

print("Datos almacenados correctamente en /datos/analiticas/riesgo_por_negocio")

# Se cierra la sesión de Spark
spark.stop()
print("\nSesión Spark finalizada")