from pyspark.sql import SparkSession
from pyspark.sql.functions import to_date, date_format, year, month, concat_ws, avg, count, stddev, col

# Se crea la sesión Spark para poder trabajar con los datos
spark = SparkSession.builder \
    .appName("Procesamiento de Datos Inicial") \
    .getOrCreate()

# Se uttiliza esta linea para reducir la cantidad de logs que se muestran en consola
spark.sparkContext.setLogLevel("ERROR")

print("Sesión Spark creada correctamente.")

# Se cargan los datasets originales desde la carpeta original en HDFS
print("Leyendo datasets originales desde HDFS")

business_dataset = spark.read.json("hdfs://namenode:9000/data/original/business.json")
review_dataset = spark.read.json("hdfs://namenode:9000/data/original/review.json")

print("Los datasets se han leído correctamente.")

# Nos quedamos solo con las columnas que vamos a necesitar para el análisis,cambiamos los nombres a español y limpiamos los datos
print("Seleccionando las columnas mas importantes y los limpiando datos")

# Seleccionamos las columnas relevantes del dataset de negocios
business_dataset = business_dataset.select(
    col("business_id"),
    col("name").alias("nombre_negocio"),
    col("city").alias("ciudad"),
    col("state").alias("estado"),
    col("stars").alias("valoracion_media_global"),
    col("review_count").alias("total_resenas"),
    col("is_open").alias("esta_abierto")
)

# Seleccionamos las columnas relevantes del dataset de reseñas
review_dataset = review_dataset.select(
    col("business_id"),
    col("stars").alias("valoracion"),
    col("date").alias("fecha")
)

# Se eliminan los valores nulos de las columnas mas importantes para evitar errores en los calculos de despues
business_dataset = business_dataset.dropna(subset=["business_id", "esta_abierto"])
review_dataset = review_dataset.dropna(subset=["business_id", "valoracion", "fecha"])
print("Limpieza de datos completada.")


print("Preparando las fechas de las reseñas")
# Se convierte la columna de fecha a tipo fecha 
review_dataset = review_dataset.withColumn("fecha", to_date("fecha"))

# Se crea una nueva columna con el año y el mes de la reseña para poder agruparlas por meses mas adelante
review_dataset = review_dataset.withColumn("anio_mes", date_format("fecha", "yyyy-MM"))

print("La columna de año-mes se ha creado correctamente.")

# Se agrupan las reseñas por negocio y mes
print("Calculando el resumen mensual de reseñas por negocio")

resenas_mensuales = review_dataset.groupBy(
    "business_id",
    "anio_mes"
).agg(
    count("*").alias("num_resenas"),
    avg("valoracion").alias("media_estrellas"),
    stddev("valoracion").alias("desviacion_estrellas")
)
print("Resumen mensual creado correctamente")

#Se une la tabla de reseñas mensuales con las tabla de negocios para tener toda la información en un solo dataset
print("Uniendo los datos de reseñas mensuales con la información del negocio")
dataset = resenas_mensuales.join(business_dataset, on="business_id", how="inner")

print("Unión completada correctamente")

# Se guarda el dataset procesado en HDFS para utilizarlo mas adelante
print("Guardando dataset procesado en HDFS")

dataset.write \
    .mode("overwrite") \
    .parquet("hdfs://namenode:9000/data/procesados/valoracion_por_mes")

print("Dataset almacenado correctamente en /datos/procesados/valoracion_por_mes.")

# Se cierra la sesión de Spark
spark.stop()
print("Sesión Spark finalizada.")