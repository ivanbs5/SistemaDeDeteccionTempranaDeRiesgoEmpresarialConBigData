import matplotlib.pyplot as plt
import dashboard_1_contexto
import dashboard_2_comparativo
import dashboard_3_analisis_por_negocio
import dashboard_4_senales_de_riesgo 
import dashboard_5_modelo_predictivo


while True:
    print("""
          
--- VISUALIZACIÓN DE LOS DASHBOARDS ---

Seleccione el dashboard a visualizar:

1 - Contexto general (EDA temporal)
2 - Diferencias entre negocios
3 - Analisis por negocio
4 - Señales de riesgo
5 - Modelo predictivo
0 - Salir
""")

    opcion = input("Opción: ")

    if opcion == "1":
        dashboard_1_contexto.generar_dashboard()
        plt.show()

    elif opcion == "2":
        dashboard_2_comparativo.generar_dashboard()
        plt.show()

    elif opcion == "3":
        dashboard_3_analisis_por_negocio.generar_dashboard()
        plt.show()

    elif opcion == "4":
        dashboard_4_senales_de_riesgo.generar_dashboard()
        plt.show()

    elif opcion == "5":
        dashboard_5_modelo_predictivo.generar_dashboard()
        plt.show()

    elif opcion == "0":
        print("Saliendo del sistema de visualización. ¡Hasta pronto!")
        break

    else:
        print("Opción no válida. Inténtelo de nuevo.")