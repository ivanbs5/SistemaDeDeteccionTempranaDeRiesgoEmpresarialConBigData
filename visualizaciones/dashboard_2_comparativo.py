import pandas as pd
import matplotlib.pyplot as plt
import glob

def generar_dashboard():
   
    # ---- CARGA DE DATOS ----

    # Se cargan los archivos CSV con la comparacion entre negocios abiertos y cerrados y se juntan en un solo DataFrame
    df_abierto_cerrado = pd.concat(
        (pd.read_csv(f) for f in glob.glob("data/analiticas/comparacion_abiertos_cerrados/*.csv")),
        ignore_index=True
    )

    # Se cargan los archivos CSV con el analisis por ciudad y se juntan en un solo DataFrame
    df_ciudad = pd.concat(
        (pd.read_csv(f) for f in glob.glob("data/analiticas/analisis_por_ciudad/*.csv")),
        ignore_index=True
    )

    # Se cargan los archivos CSV con el analisis por estado y se juntan en un solo DataFrame
    df_estados = pd.concat(
        (pd.read_csv(f) for f in glob.glob("data/analiticas/analisis_por_estado/*.csv")),
        ignore_index=True
    )

   
    # ---- PREPARACIÓN ----


    # Se cambia el valor 0 y 1 por texto para que se entienda mejor en los graficos
    df_abierto_cerrado["estado_label"] = df_abierto_cerrado["esta_abierto"].map({0: "Cerrado", 1: "Abierto"})

    # Se seleccionan las 10 ciudades con mas negocios
    ciudades_top = df_ciudad.sort_values("num_negocios", ascending=False).head(10)
    
    # Se seleccionan los 10 estados con mas negocios
    estados_top = df_estados.sort_values("num_negocios", ascending=False).head(10)


    # ---- CREACIÓN DEL DASHBOARD ----

    # Se crean los graficos del dashboard
    fig, graficos = plt.subplots(2, 2, figsize=(18, 10))
    fig.patch.set_facecolor("#f5f5f5")

    # ---- 1 VALORACIÓN MEDIA ----
    
    # Este es el grafico de barras con la valoracion media segun si el negocio esta abierto o cerrado
    grafico_valoracion = graficos[0, 0].bar(
        df_abierto_cerrado["estado_label"],
        df_abierto_cerrado["valoracion_media"],
        color="#d62728"
    )
    graficos[0, 0].set_title("Valoración media según estado del negocio", fontweight="bold")
    graficos[0, 0].set_ylabel("Valoración media")
    graficos[0, 0].set_ylim(0, 5)
    graficos[0, 0].grid(True, axis="y", linestyle="--", alpha=0.4)

    # Se muestran los valores encima de las barras
    for bar in grafico_valoracion:
        h = bar.get_height()
        graficos[0, 0].text(
            bar.get_x() + bar.get_width() / 2,
            h,
            f"{h:.2f}",
            ha="center",
            va="bottom",
            fontweight="bold"
        )

    # ---- 2 MEDIA DE RESEÑAS ----
    
    # Este es el grafico de barras con la media de reseñas mensuales segun si el negocio esta abierto o cerrado
    grafico_resenas = graficos[0, 1].bar(
        df_abierto_cerrado["estado_label"],
        df_abierto_cerrado["media_reseñas_mensuales"],
        color="#ff9896"
    )
    graficos[0, 1].set_title("Media de reseñas mensuales según estado", fontweight="bold")
    graficos[0, 1].set_ylabel("Reseñas mensuales")
    graficos[0, 1].grid(True, axis="y", linestyle="--", alpha=0.4)

    # Se muestran los valores encima de las barras
    for bar in grafico_resenas:
        h = bar.get_height()
        graficos[0, 1].text(
            bar.get_x() + bar.get_width() / 2,
            h,
            f"{h:.2f}",
            ha="center",
            va="bottom",
            fontweight="bold"
        )

    # ---- 3️ TOP CIUDADES ----
    
    # Este es el grafico de barras horizontales con las 10 ciudades con mas negocios
    grafico_ciudades = graficos[1, 0].barh(
        ciudades_top["ciudad"],
        ciudades_top["num_negocios"],
        color="#9467bd"
    )
    graficos[1, 0].invert_yaxis()
    graficos[1, 0].set_title("Top 10 ciudades por número de negocios", fontweight="bold")
    graficos[1, 0].set_xlabel("Número de negocios")
    graficos[1, 0].grid(True, axis="x", linestyle="--", alpha=0.4)

    # Se muestran los valores al final de las barras
    for bar in grafico_ciudades:
        w = bar.get_width()
        graficos[1, 0].text(
            w,
            bar.get_y() + bar.get_height() / 2,
            f"{int(w)}",
            va="center",
            ha="left",
            fontweight="bold"
        )

    # ---- 4️ TOP ESTADOS ----
    
    # Este es el grafico de barras con los 10 estados con mas negocios
    grafico_estados = graficos[1, 1].bar(
        estados_top["estado"],
        estados_top["num_negocios"],
        color="#8c564b"
    )
    graficos[1, 1].set_title("Top 10 estados por número de negocios", fontweight="bold")
    graficos[1, 1].set_ylabel("Número de negocios")
    graficos[1, 1].tick_params(axis='x', rotation=45)
    graficos[1, 1].grid(True, axis="y", linestyle="--", alpha=0.4)

    # Se muestran los valores encima de las barras
    for bar in grafico_estados:
        h = bar.get_height()
        graficos[1, 1].text(
            bar.get_x() + bar.get_width() / 2,
            h,
            f"{int(h)}",
            ha="center",
            va="bottom",
            fontweight="bold"
        )

    

    # ---- TÍTULO GENERAL ----

    # Este es el título general del dashboard
    plt.suptitle(
        "Dashboard 2 — Diferencias estructurales entre negocios\nNo todos los negocios se comportan igual",
        fontsize=16,
        fontweight="bold"
    )

    # Se ajusta el layout para que se vea bien
    plt.tight_layout(rect=[0, 0.05, 1, 0.92])

    # Se devuelve la figura
    return fig