#!/bin/bash
set -e
# ----PASO1-----
# -Primero para ejecutar el proyecto lo que tienes que hacer colocar los dataset de business y review dentro de la carpeta data,
# y renombrarlos como business.json y review.json.
# También hay que levantar docker con los siguientes comandos:

echo "Levantando contenedores Docker y ejecutando Paso1 estructurando HDFS" 

cd docker/hadoop 
docker compose up -d
sleep 5
cd ..
cd ..

# Despues procedemos a ejecutar el script Paso1.sh el cual se encarga de crear la estructura base del proyecto dentro del sistema de archivos distribuido HDFS mediante los siguientes comando:

docker cp scripts/Paso1.sh namenode:/Paso1.sh
docker exec -it namenode bash -c "bash /Paso1.sh"

echo "Paso1 ejecutado correctamente"


# ----PASO2----
# -Una vez que ya tenemos la estructura creada ahora hay que copiar los json business y review al contenedor namenode de hadoop mediente
# los siguientes comandos:


echo "Ejecutando Paso2: Colocando los datos en sus carpetas correspondientes en HDFS"

docker cp data/business.json namenode:/business.json
docker cp data/review.json namenode:/review.json


#Para poder ejecutar el paso2 el cual se encarga de subir los datos a HDFS y comprobar que se han colocado los datos en sus carpetas correctamente.

docker cp scripts/Paso2.sh namenode:/Paso2.sh
docker exec -it namenode bash -c "bash /Paso2.sh"

echo "Paso2 ejecutado correctamente"


# ----PASO3----
# -Una vez que los datos originales se han almacenado correctamente en HDFS, se realiza el procesamiento inicial de los datos utilizando Apache Spark, 
# para transformar los datos en un dataset preparado para el análisis ejecutando los siguientes comandos:

echo "Ejecutando Paso3: Procesamiento inicial de los datos con Spark"

docker cp docker/spark/Paso3_procesamiento_de_datos_inicial.py spark:/paso3.py
MSYS_NO_PATHCONV=1 docker exec -it spark bash -lc "/opt/spark/bin/spark-submit /paso3.py"

echo "Paso3 ejecutado correctamente"


# ----PASO4----
# -Una vez generado el dataset procesado en el paso anterior, se realiza un análisis exploratorio de los datos para comprender la información disponible 
# y poder extraer los insights relevantes que permitan interpretar el comportamiento de los negocios a lo largo del tiempo.
# -Este paso se ejecuta mediante los siguientes comandos:

echo "Ejecutando Paso4: Análisis exploratorio de los datos con Spark"

docker cp docker/spark/Paso4_analisis_exploratorio.py spark:/paso4.py
MSYS_NO_PATHCONV=1 docker exec -it spark bash -lc "/opt/spark/bin/spark-submit /paso4.py"

docker cp scripts/Paso4.sh namenode:/paso4.sh
docker exec -it namenode bash -c "bash /paso4.sh"

echo "Paso4 ejecutado correctamente"


# ----PASO5----
# -Tras el análisis exploratorio, se procede al desarrollo y entrenamiento de un modelo de inteligencia artificial cuyo objetivo es detectar señales 
# tempranas de riesgo en el comportamiento de los negocios.
# -El modelo se ejecuta mediante los siguientes comandos:

echo "Ejecutando Paso5: Desarrollo y entrenamiento del modelo de inteligencia artificial"

docker cp docker/spark/Paso5_modelo_ia.py spark:/paso5.py
MSYS_NO_PATHCONV=1 docker exec -it spark bash -lc "pip install numpy"
MSYS_NO_PATHCONV=1 docker exec -it spark bash -lc "/opt/spark/bin/spark-submit /paso5.py"

echo "Paso5 ejecutado correctamente"

# ----PASO6----
# Guardamos las analiticas generadas en HDFS a la carpeta data/analiticas para poder usarlas en el dashboard de visualizaciones.
echo "Ejecutando Paso6: Descargando las analiticas desde HDFS y guardandolas en data/analiticas"

docker cp scripts/Paso6.sh namenode:/paso6.sh
docker exec -it namenode bash -c "bash /paso6.sh"
docker cp namenode:/analiticas ./data/

echo "Paso6 ejecutado correctamente"

# ----PASO7----
# Mostramos el menu de las visualizaciones
echo "Ejecutando Paso7: Mostrando el menu de las visualizaciones "

python visualizaciones/Ejecucion_dashboard.py

echo "Paso7 ejecutado correctamente"