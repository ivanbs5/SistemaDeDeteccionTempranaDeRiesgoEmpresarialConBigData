import pandas as pd
import matplotlib.pyplot as plt
import glob

def generar_dashboard():

    # ---- CARGA DE DATOS (ROBUSTA) ----

    # Se cargan los archivos CSV con las predicciones mensuales de riesgo
    archivos_riesgo = glob.glob("data/analiticas/predicciones_mensuales_riesgo/*.csv")

    # Se leen todos los CSV y se juntan en un solo DataFrame
    df = pd.concat(
        (
            pd.read_csv(
                f,
                engine="python",
                on_bad_lines="skip"
            )
            for f in archivos_riesgo
        ),
        ignore_index=True
    )

    # Se eliminan filas con datos incompletos en las columnas que se van a usar
    df = df.dropna(subset=[
        "diferencia_media_estrellas",
        "diferencia_num_resenas",
        "riesgo_predicho"
    ])

    # ---- SEPARACIÓN POR TIPO DE MES ----

    # Estos son los meses que el modelo marca como riesgo
    df_riesgo = df[df["riesgo_predicho"] == 1]
    
    # Estos son los meses que el modelo marca como normales
    df_normal = df[df["riesgo_predicho"] == 0]

    # Se recortan las diferencias de reseñas para que el grafico se vea mejor
    df_resenas_filtrado = df[
        df["diferencia_num_resenas"].between(-20, 20)
    ]

    
    # ---- FIGURA PRINCIPAL ----

    # Se crea la figura principal del dashboard
    fig = plt.figure(figsize=(18, 10))
    fig.patch.set_facecolor("#f5f5f5")

    # ---- 1. HISTOGRAMA — VALORACIÓN ----

    # Este es el histograma de la variacion mensual de la valoracion media
    grafico_valoracion = plt.subplot(2, 2, 1)

    grafico_valoracion.hist(
        df["diferencia_media_estrellas"],
        bins=40,
        color="#d62728",
        edgecolor="black",
        alpha=0.85
    )

    grafico_valoracion.set_title(
        "Variación mensual de la valoración media",
        fontweight="bold"
    )
    grafico_valoracion.set_xlabel("Diferencia de valoración")
    grafico_valoracion.set_ylabel("Número de registros mensuales")
    grafico_valoracion.grid(True, linestyle="--", alpha=0.4)

    # ---- 2. HISTOGRAMA — RESEÑAS ----

    # Este es el histograma de la variacion mensual del numero de reseñas
    grafico_resenas = plt.subplot(2, 2, 2)

    grafico_resenas.hist(
        df_resenas_filtrado["diferencia_num_resenas"],
        bins=40,
        color="#ff9896",
        edgecolor="black",
        alpha=0.85
    )

    grafico_resenas.set_title(
        "Variación mensual del número de reseñas",
        fontweight="bold"
    )
    grafico_resenas.set_xlabel("Diferencia de reseñas (recortada)")
    grafico_resenas.set_ylabel("Número de registros mensuales")
    grafico_resenas.grid(True, linestyle="--", alpha=0.4)

    # ---- 3. BOXPLOT — NORMAL VS RIESGO ----

    # Este es el boxplot comparando las caidas de valoracion entre meses normales y meses de riesgo
    grafico_boxplot = plt.subplot(2, 2, 3)

    data = [
        df_normal["diferencia_media_estrellas"],
        df_riesgo["diferencia_media_estrellas"]
    ]

    grafico_boxplot.boxplot(
        data,
        labels=["Meses normales", "Meses en riesgo"],
        patch_artist=True,
        boxprops=dict(facecolor="#aec7e8"),
        medianprops=dict(color="black")
    )

    grafico_boxplot.set_title(
        "Caídas de valoración según tipo de mes",
        fontweight="bold"
    )
    grafico_boxplot.set_ylabel("Diferencia de valoración")
    grafico_boxplot.grid(True, linestyle="--", alpha=0.4)

    # ---- 4. TABLA — EJEMPLOS DE RIESGO ----

    # Aqui se muestra una tabla con ejemplos reales de meses detectados como riesgo
    grafico_tabla = plt.subplot(2, 2, 4)
    grafico_tabla.axis("off")

    tabla = (
        df_riesgo[[
            "business_id",
            "anio_mes",
            "diferencia_media_estrellas",
            "diferencia_num_resenas"
        ]]
        .head(10)
        .round(2)
    )

    table = grafico_tabla.table(
        cellText=tabla.values,
        colLabels=[
            "Business ID",
            "Mes",
            "Δ Valoración",
            "Δ Reseñas"
        ],
        loc="center",
        cellLoc="center"
    )

    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 1.5)

    grafico_tabla.set_title(
        "Ejemplos reales de meses detectados como riesgo",
        fontweight="bold",
        pad=15
    )


    # ---- TÍTULO GENERAL ----

    # Este es el título general del dashboard
    plt.suptitle(
        "Dashboard 4 — Señales de riesgo\nQué patrones preceden a situaciones críticas",
        fontsize=16,
        fontweight="bold"
    )

    # Se ajusta el layout para que se vea bien
    plt.tight_layout(rect=[0, 0.03, 1, 0.93])

    # Se devuelve la figura
    return fig