#!/bin/bash

echo "Subiendo business.json a HDFS"
hdfs dfs -put -f business.json /data/original/

echo "Subiendo review.json a HDFS"
hdfs dfs -put -f review.json /data/original/

echo "Verificando archivos almacenados en HDFS"
hdfs dfs -ls /data/original

echo "Mostrando tamaño de los archivos en HDFS"
hdfs dfs -du -h /data/original/*

echo "La colocación de los datos en sus carpetas se ha completado correctamente."