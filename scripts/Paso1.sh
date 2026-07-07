#!/bin/bash

echo "Iniciando configuración del sistema HDFS"

echo "Creando estructura de directorios en HDFS"
hdfs dfs -mkdir -p /data/original
hdfs dfs -mkdir -p /data/procesados
hdfs dfs -mkdir -p /data/analiticas

echo "Estructura de directorios creada:"
hdfs dfs -ls /data

echo "Realizando prueba de escritura y lectura en HDFS"
echo "Prueba de funcionamiento del sistema HDFS" > prueba_hdfs.txt
hdfs dfs -put -f prueba_hdfs.txt /data/original/
hdfs dfs -cat /data/original/prueba_hdfs.txt

echo "Configuración inicial de HDFS completada correctamente."