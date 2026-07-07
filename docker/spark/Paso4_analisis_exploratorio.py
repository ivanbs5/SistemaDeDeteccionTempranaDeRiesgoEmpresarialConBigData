from pyspark.sql import SparkSession
from pyspark.sql.functions import to_date, year, month, concat_ws, sum, date_format, avg, count, stddev, countDistinct

# Se crea la sesión Spark para poder trabajar con los datos
spark = SparkSession.builder \
    .appName("Procesamiento de Datos Inicial") \
    .getOrCreate()

# Se uttiliza esta linea para reducir la cantidad de logs que se muestran en consola
spark.sparkContext.setLogLevel("ERROR")

print("Sesión Spark creada correctamente.")

# Se cargan el dataset procesado desde la carpeta procesados en HDFS
dataset = spark.read.parquet("hdfs://namenode:9000/data/procesados/valoracion_por_mes")

print("Mostrando el esquema del dataset valoracion_por_mes: ")
dataset.printSchema()

# Se obtienen el número total de registros
print("Número total de registros en el dataset valoracion_por_mes: " + str(dataset.count()))

# Se calcula el número de negocios distintos
print("Número total de negocios distintos en el dataset valoracion_por_mes: " + str(dataset.select("business_id").distinct().count()))

# Se muestran los primeros meses disponibles en el dataset
print("Mostrando los primeros 12 meses disponibles en el dataset valoracion_por_mes: ")
dataset.select("anio_mes").distinct().orderBy("anio_mes").show(12, False)

# Se muestran los primeros registros del dataset de ejemplo para ver si esta todo correcto
print("Mostrando los primeros 5 registros del dataset valoracion_por_mes: ")
dataset.show(5, truncate=False)

# Se agrupan los datos por mes y se calcula el número total de reseñas por mes
print("Calculando el numero total de reseñas por mes: ")
evolucion = dataset.groupBy("anio_mes") \
    .agg(sum("num_resenas").alias("total_resenas")) \
    .orderBy("anio_mes")

# Se muestran los resultados
evolucion.show(20, truncate=False)

# Se guardan las analiticas en HDFS /data/analiticas/evolucion_num_reseñas_por_mes
print("Guardando analiticas en HDFS")

evolucion.write \
    .mode("overwrite") \
    .option("header", "true") \
    .csv("hdfs://namenode:9000/data/analiticas/evolucion_num_resenas_por_mes")

print("Datos almacenados correctamente en /datos/analiticas/evolucion_num_resenas_por_mes")

# Se calcula la valoración media de los negocios por mes
print("Calculando la valoración media de los negocios por mes: ")
media_mes = dataset.groupBy("anio_mes") \
    .agg(avg("media_estrellas").alias("valoracion_media")) \
    .orderBy("anio_mes")

# Se muestran los resultados
media_mes.show(20, truncate=False)

# Se guardan las analiticas en HDFS /data/analiticas/evolucion_media_valoracion_por_mes
print("Guardando analiticas en HDFS")

media_mes.write \
    .mode("overwrite") \
    .option("header", "true") \
    .csv("hdfs://namenode:9000/data/analiticas/evolucion_media_valoracion_por_mes")

print("Datos almacenados correctamente en /datos/analiticas/evolucion_media_valoracion_por_mes")


# Se comparan los negocios abiertos y cerrados analizando su valoración media y la media de reseñas mensuales
print("Analizando la valoración media y la media de reseñas mensuales según si el negocio está abierto o cerrado: ")
estado_negocio = dataset.groupBy("esta_abierto").agg(
    avg("media_estrellas").alias("valoracion_media"),
    avg("num_resenas").alias("media_reseñas_mensuales"),
    count("*").alias("registros")
)

# Se muestran los resultados
estado_negocio.show()

# Se guardan las analiticas en HDFS /data/analiticas/comparacion_abiertos_cerrados
print("Guardando analiticas en HDFS")

estado_negocio.write \
    .mode("overwrite") \
    .option("header", "true") \
    .csv("hdfs://namenode:9000/data/analiticas/comparacion_abiertos_cerrados")

print("Datos almacenados correctamente en /datos/analiticas/comparacion_abiertos_cerrados")

# Se agrupan los datos por ciudad para analizar las diferencias entre ciudades
print("Analizando las diferencias entre ciudades: ")
analisis_ciudad = dataset.groupBy("ciudad").agg(
    avg("media_estrellas").alias("valoracion_media"),
    avg("num_resenas").alias("media_reseñas_mensuales"),
    countDistinct("business_id").alias("num_negocios")
).orderBy("num_negocios", ascending=False)

# Se muestran los resultados
analisis_ciudad.show(10)

# Se guardan las analiticas en HDFS /data/analiticas/analisis_por_ciudad
print("Guardando analiticas en HDFS")

analisis_ciudad.write \
    .mode("overwrite") \
    .option("header", "true") \
    .csv("hdfs://namenode:9000/data/analiticas/analisis_por_ciudad")

print("Datos almacenados correctamente en /datos/analiticas/analisis_por_ciudad")


# Se agrupan los datos por estado para analizar las diferencias entre estados
print("Analizando las diferencias entre estados: ")
analisis_estado = dataset.groupBy("estado").agg(
    avg("media_estrellas").alias("valoracion_media"),
    avg("num_resenas").alias("media_reseñas_mensuales"),
    countDistinct("business_id").alias("num_negocios")
).orderBy("num_negocios", ascending=False)

# Se muestran los resultados
analisis_estado.show()

# Se guardan las analiticas en HDFS /data/analiticas/analisis_por_estado
print("Guardando analiticas en HDFS")

analisis_estado.write \
    .mode("overwrite") \
    .option("header", "true") \
    .csv("hdfs://namenode:9000/data/analiticas/analisis_por_estado")

print("Datos almacenados correctamente en /datos/analiticas/analisis_por_estado")


# Se analiza cada negocio individualmente agrupando todos los datos y calculando varias metricas importantes
print("Analizando cada negocio individualmente: ")
analisis_negocio = dataset.groupBy(
    "business_id",
    "nombre_negocio",
    "ciudad",
    "estado"
).agg(
    # Media de las valoraciones mensuales del negocio
    avg("media_estrellas").alias("valoracion_media_global"),
    # Número de meses distintos en los que el negocio ha recibido reseñas
    countDistinct("anio_mes").alias("meses_activo"),
    # Número total de reseñas recibidas por el negocio
    sum("num_resenas").alias("total_reseñas"),
    # Desviación estándar de las valoraciones del negocio  
    stddev("media_estrellas").alias("variabilidad_valoracion")
)

# Se filtran los negocios que han estado activos al menos 12 meses y tienen al menos 50 reseñas
print("Filtrando los negocios más relevantes (al menos 12 meses activos y 50 reseñas): ")
negocios_top = analisis_negocio.filter(
    (analisis_negocio.meses_activo >= 12) &
    (analisis_negocio.total_reseñas >= 50)
).orderBy(
    "valoracion_media_global", ascending=False
)

# Se muestran los resultados
negocios_top.show(10)

# Se guardan las analiticas en HDFS /data/analiticas/resumen_por_negocio
print("Guardando analiticas en HDFS")

analisis_negocio.write \
    .mode("overwrite") \
    .option("header", "true") \
    .csv("hdfs://namenode:9000/data/analiticas/resumen_por_negocio")

print("Datos almacenados correctamente en /datos/analiticas/resumen_por_negocio")


# Se cierra la sesión de Spark
spark.stop()
print("Sesión Spark finalizada.")
