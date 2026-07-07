import pandas as pd
import matplotlib.pyplot as plt
import glob

def generar_dashboard():
    # ==============================
    # CARGA DE DATOS
    # ==============================

    # Se cargan los archivos CSV con la evolucion del numero de reseñas por mes
    archivos_resenas = glob.glob("data/analiticas/evolucion_num_resenas_por_mes/*.csv")
    
    # Se leen todos los CSV y se juntan en un solo DataFrame
    df_resenas = pd.concat((pd.read_csv(f) for f in archivos_resenas), ignore_index=True)

    # Se cargan los archivos CSV con la evolucion de la media de valoracion por mes
    archivos_valoracion = glob.glob("data/analiticas/evolucion_media_valoracion_por_mes/*.csv")
    
    # Se leen todos los CSV y se juntan en un solo DataFrame
    df_valoracion = pd.concat((pd.read_csv(f) for f in archivos_valoracion), ignore_index=True)

    # Se convierte la columna "anio_mes" en fecha
    df_resenas["anio_mes"] = pd.to_datetime(df_resenas["anio_mes"], format="%Y-%m")
    df_valoracion["anio_mes"] = pd.to_datetime(df_valoracion["anio_mes"], format="%Y-%m")

    # Se ordenan los datos por fecha
    df_resenas = df_resenas.sort_values("anio_mes")
    df_valoracion = df_valoracion.sort_values("anio_mes")

    # ==============================
    # CREACIÓN DEL DASHBOARD
    # ==============================

    # Se crean dos graficos en la misma figura
    fig, graficos = plt.subplots(1, 2, figsize=(18, 7))
    
    # Se pone un color de fondo para el dashboard
    fig.patch.set_facecolor("#f5f5f5")

    # ---- GRÁFICO 1: RESEÑAS ----
    
    # Este es el grafico del numero total de reseñas por mes
    graficos[0].plot(
        df_resenas["anio_mes"],
        df_resenas["total_resenas"],
        color="#1f77b4",
        linewidth=2
    )
    graficos[0].set_title("Evolución del número total de reseñas", fontweight="bold")
    graficos[0].set_xlabel("Año")
    graficos[0].set_ylabel("Total de reseñas")
    graficos[0].grid(True, linestyle="--", alpha=0.4)
    graficos[0].set_xticks(df_resenas["anio_mes"][::12])
    graficos[0].tick_params(axis='x', rotation=45)

    # ---- GRÁFICO 2: VALORACIÓN ----
    
    # Este es el grafico de la valoracion media por mes
    graficos[1].plot(
        df_valoracion["anio_mes"],
        df_valoracion["valoracion_media"],
        color="#d62728",
        linewidth=2
    )
    graficos[1].set_title("Evolución de la valoración media", fontweight="bold")
    graficos[1].set_xlabel("Año")
    graficos[1].set_ylabel("Valoración media")
    graficos[1].grid(True, linestyle="--", alpha=0.4)
    graficos[1].set_xticks(df_valoracion["anio_mes"][::12])
    graficos[1].tick_params(axis='x', rotation=45)


    # ---- TITULO GENERAL ----

    # Este es el título general del dashboard
    plt.suptitle(
        "Dashboard 1 — Contexto general\nEvolución de la actividad y la percepción de los negocios",
        fontsize=16,
        fontweight="bold"
    )

    # Se ajusta el layout para que se vea bien
    plt.tight_layout(rect=[0, 0.05, 1, 0.92])

    # Se devuelve la figura
    return fig