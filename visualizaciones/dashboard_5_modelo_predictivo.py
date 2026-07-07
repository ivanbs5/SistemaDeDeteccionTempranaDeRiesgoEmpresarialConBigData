import pandas as pd
import matplotlib.pyplot as plt
import glob

def generar_dashboard():

    # ---- CARGA DE DATOS ----

    # Se cargan los archivos CSV con el porcentaje de meses en riesgo por negocio
    archivos_riesgo_negocio = glob.glob("data/analiticas/riesgo_por_negocio/*.csv")

    # Se leen todos los CSV y se juntan en un solo DataFrame
    df = pd.concat(
        (pd.read_csv(f, engine="python", on_bad_lines="skip") for f in archivos_riesgo_negocio),
        ignore_index=True
    )

    # Se eliminan las filas sin el porcentaje de meses en riesgo
    df = df.dropna(subset=["porcentaje_meses_riesgo"])

    
    # ---- PERFILES DE RIESGO ----


    # Se crea un nivel de riesgo segun el porcentaje de meses en riesgo
    df["nivel_riesgo"] = pd.cut(
        df["porcentaje_meses_riesgo"],
        bins=[-0.01, 0.2, 0.5, 1.0],
        labels=["Bajo", "Medio", "Alto"]
    )

    # Se seleccionan algunos negocios de cada nivel de riesgo
    riesgo_alto = df[df["nivel_riesgo"] == "Alto"].sort_values(
        "porcentaje_meses_riesgo", ascending=False
    ).head(5)

    riesgo_medio = df[df["nivel_riesgo"] == "Medio"].sort_values(
        "porcentaje_meses_riesgo", ascending=False
    ).head(5)

    riesgo_bajo = df[df["nivel_riesgo"] == "Bajo"].sort_values(
        "porcentaje_meses_riesgo", ascending=False
    ).head(5)

    # Se juntan los negocios seleccionados para mostrarlos en el dashboard
    df_muestra = pd.concat([riesgo_alto, riesgo_medio, riesgo_bajo])


    # ---- FIGURA PRINCIPAL ----

    # Este es la figura principal del dashboard
    fig = plt.figure(figsize=(18, 11))
    fig.patch.set_facecolor("#f5f5f5")

    gs = fig.add_gridspec(2, 2, height_ratios=[1, 2])

   
    # ---- TABLA SUPERIOR ----

    # Aqui se muestra una tabla con ejemplos de negocios segun su nivel de riesgo
    grafico_tabla = fig.add_subplot(gs[0, :])
    grafico_tabla.axis("off")

    tabla = df_muestra[[
        "business_id",
        "porcentaje_meses_riesgo",
        "nivel_riesgo"
    ]].copy()

    tabla["porcentaje_meses_riesgo"] = tabla["porcentaje_meses_riesgo"].round(2)

    table = grafico_tabla.table(
        cellText=tabla.values,
        colLabels=[
            "Business ID",
            "% Meses en riesgo",
            "Nivel de riesgo"
        ],
        loc="center",
        cellLoc="center"
    )

    table.scale(1.2, 1.6)
    table.auto_set_font_size(False)
    table.set_fontsize(10)

    # ---- GRAFICO 1 — RANKING ----

    # Este es el grafico de barras horizontales con el ranking de negocios segun su nivel de riesgo
    grafico_ranking = fig.add_subplot(gs[1, 0])

    colors = df_muestra["nivel_riesgo"].map({
        "Alto": "#d62728",
        "Medio": "#ff7f0e",
        "Bajo": "#2ca02c"
    })

    grafico_ranking.barh(
        df_muestra["business_id"],
        df_muestra["porcentaje_meses_riesgo"],
        color=colors
    )

    grafico_ranking.set_title("Ranking de negocios por nivel de riesgo", fontweight="bold")
    grafico_ranking.set_xlabel("Porcentaje de meses en riesgo")
    grafico_ranking.invert_yaxis()

    # Se muestran los valores al final de las barras
    for i, v in enumerate(df_muestra["porcentaje_meses_riesgo"]):
        grafico_ranking.text(v + 0.01, i, f"{v:.2f}", va="center")

    grafico_ranking.grid(True, axis="x", linestyle="--", alpha=0.4)

    
    # ---- GRAFICO 2 — DISTRIBUCIÓN GLOBAL ----

    # Este es el grafico del histograma con la distribucion del riesgo en todos los negocios
    grafico_distribucion = fig.add_subplot(gs[1, 1])

    grafico_distribucion.hist(
        df["porcentaje_meses_riesgo"],
        bins=40,
        color="#aec7e8",
        edgecolor="black",
        alpha=0.9
    )

    grafico_distribucion.set_title(
        "Distribución global del riesgo en los negocios",
        fontweight="bold"
    )
    grafico_distribucion.set_xlabel("Porcentaje de meses en riesgo")
    grafico_distribucion.set_ylabel("Número de negocios")

    grafico_distribucion.grid(True, linestyle="--", alpha=0.4)

    
    # ---- TITULO GENERAL ----

    # Este es el título general del dashboard
    plt.suptitle(
        "Dashboard 5 — Predicción temprana de riesgo de cierre\nResultados del modelo predictivo",
        fontsize=16,
        fontweight="bold"
    )

    # Se ajusta el layout para que se vea bien
    plt.tight_layout(rect=[0, 0.03, 1, 0.93])

    # Se devuelve la figura
    return fig