import os
import sys
import pandas as pd
from colorama import Fore
import matplotlib.pyplot as plt
import Funciones

# Cambia la carpeta de trabajo a codigo/ para cargar imágenes y música sin error
ruta_proyecto = os.path.dirname(os.path.abspath(__file__))
os.chdir(ruta_proyecto)
sys.path.append(ruta_proyecto)

MenuPrincipal = True
while MenuPrincipal:
    Funciones.mostrar_menu()
    try:
        opcion = str(input(Fore.GREEN + "Seleccione una Opcion: "))

        if opcion == '1':
            (
                ImgQuietoD, ImgQuietoI, ImgCaminandoD, ImgCaminandoI,
                ImgQuietoF, ImgSaltoD, ImgSaltoI, Nombre, PersonajeNombre
            ) = Funciones.seleccion_pj()

            ip_srv = input(
                Fore.CYAN + "IP del servidor (Enter para local 127.0.0.1): "
            ).strip()
            if not ip_srv:
                ip_srv = "127.0.0.1"

            MenuPrincipal = False

            Funciones.Juego(
                ImgQuietoD, ImgQuietoI, ImgCaminandoD, ImgCaminandoI,
                ImgQuietoF, ImgSaltoD, ImgSaltoI, Nombre, PersonajeNombre, ip_srv
            )

        elif opcion == '2':
            try:
                Datos = []
                with open("Estadisticas.txt", "r") as Est:
                    for linea in Est:
                        Nombre, puntos_actual, Fecha = linea.strip().split(";")
                        Datos.append({
                            "Nombres": Nombre,
                            "Puntos": puntos_actual,
                            "Fecha": Fecha
                        })
                df = pd.DataFrame(Datos).head(15)
                df["Puntos"] = df["Puntos"].astype(int)

                plt.bar(df["Nombres"], df["Puntos"], color="red", edgecolor="black")
                plt.xlabel("Nombre")
                plt.ylabel("Puntos")
                plt.title("Puntuaciones")

                for Valor1, Valor2 in enumerate(df["Puntos"]):
                    plt.text(Valor1, Valor2 + 2, str(Valor2), ha='center', va='bottom')
                plt.show()

                df = df.sort_values(by="Puntos", ascending=False)
                print(df)

            except (KeyError, FileNotFoundError):
                print("No hay partidas Jugadas")

        elif opcion == '3':
            Funciones.Despedida()
            break

        else:
            print("Opcion invalida")

    except ValueError:
        print("Solo numeros del 1 al 3")