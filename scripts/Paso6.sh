#!/bin/bash

echo "Creando directorio en namenode para descargar las analiticas"
hdfs dfs -get /data/analiticas /analiticas