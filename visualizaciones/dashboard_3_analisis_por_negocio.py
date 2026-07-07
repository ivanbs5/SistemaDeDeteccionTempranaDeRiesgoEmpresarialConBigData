import pandas as pd
import matplotlib.pyplot as plt
import glob

def generar_dashboard():

   
    # ---- CARGA DE DATOS (ROBUSTA) ----

    # Se cargan los archivos CSV con el resumen por negocio
    archivos_negocio = glob.glob("data/analiticas/resumen_por_negocio/*.csv")

    # Se leen todos los CSV y se juntan en un solo DataFrame
    df_negocios = pd.concat(
        (
            pd.read_csv(
                f,
                engine="python",
                on_bad_lines="skip"
            )
            for f in archivos_negocio
        ),
        ignore_index=True
    )

    # Se eliminan filas con datos incompletos en las columnas importantes
    df_negocios = df_negocios.dropna(subset=[
        "nombre_negocio",
        "valoracion_media_global",
        "meses_activo",
        "total_reseñas",
        "variabilidad_valoracion"
    ])

   
    # ---- NORMALIZACIÓN PARA SCATTER ----

    # Se ajusta el tamaño de los puntos segun el numero total de reseñas
    tamano_puntos = (
        df_negocios["total_reseñas"] /
        df_negocios["total_reseñas"].max()
    ) * 900 + 40

    
    # ---- FIGURA PRINCIPAL ----

    # Se crea la figura principal del dashboard
    fig = plt.figure(figsize=(20, 10))
    fig.patch.set_facecolor("#f5f5f5")

    # ---- 1. SCATTER PRINCIPAL ----

    # Este es el grafico de dispersion con la informacion de cada negocio
    grafico_dispersion = plt.subplot(2, 2, 1)

    dispersion_info = grafico_dispersion.scatter(
        df_negocios["meses_activo"],
        df_negocios["valoracion_media_global"],
        s=tamano_puntos,
        c=df_negocios["variabilidad_valoracion"],
        cmap="coolwarm",
        alpha=0.6,
        edgecolors="black"
    )

    grafico_dispersion.set_title(
        "Madurez, valoración y estabilidad de los negocios",
        fontweight="bold"
    )
    grafico_dispersion.set_xlabel("Meses activo")
    grafico_dispersion.set_ylabel("Valoración media global")
    grafico_dispersion.grid(True, linestyle="--", alpha=0.4)

    # Se añade una barra de color para la variabilidad
    cbar = plt.colorbar(dispersion_info, ax=grafico_dispersion)
    cbar.set_label("Variabilidad de la valoración")

    # ---- 2. HISTOGRAMA DE VARIABILIDAD ----

    # Este es el grafico del histograma de la variabilidad de las valoraciones
    grafico_variabilidad = plt.subplot(2, 2, 2)

    grafico_variabilidad.hist(
        df_negocios["variabilidad_valoracion"],
        bins=40,
        color="#1f77b4",
        edgecolor="black",
        alpha=0.85
    )

    grafico_variabilidad.set_title(
        "Distribución de la variabilidad de las valoraciones",
        fontweight="bold"
    )
    grafico_variabilidad.set_xlabel("Variabilidad de la valoración")
    grafico_variabilidad.set_ylabel("Número de negocios")
    grafico_variabilidad.grid(True, linestyle="--", alpha=0.4)


    # ---- 3. TABLA DE NEGOCIOS INESTABLES ----

    # Aqui se muestra una tabla con los negocios mas inestables
    grafico_tabla = plt.subplot(2, 1, 2)
    grafico_tabla.axis("off")

    negocios_inestables = (
        df_negocios
        .sort_values("variabilidad_valoracion", ascending=False)
        .head(10)
    )

    tabla = grafico_tabla.table(
        cellText=negocios_inestables[[
            "nombre_negocio",
            "valoracion_media_global",
            "meses_activo",
            "total_reseñas",
            "variabilidad_valoracion"
        ]].round(2).values,
        colLabels=[
            "Negocio",
            "Valoración media",
            "Meses activo",
            "Total reseñas",
            "Variabilidad"
        ],
        loc="center",
        cellLoc="center"
    )

    tabla.auto_set_font_size(False)
    tabla.set_fontsize(9)
    tabla.scale(1, 1.6)

    grafico_tabla.set_title(
        "Ejemplos de negocios con alta inestabilidad",
        fontweight="bold",
        pad=15
    )

    # ---- TÍTULO GENERAL ----

    # Este es el título general del dashboard
    plt.suptitle(
        "Dashboard 3 — Análisis por negocio\nCada negocio tiene su propia historia",
        fontsize=16,
        fontweight="bold"
    )

    # Se ajusta el layout para que se vea bien
    plt.tight_layout(rect=[0, 0.03, 1, 0.93])

    # Se devuelve la figura
    return fig