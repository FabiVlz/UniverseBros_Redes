import pygame
from pyfiglet import Figlet
from colorama import Fore, Style
from datetime import datetime
from cliente_red import ClienteRed

fig = Figlet(font="ANSI_Shadow")
Titulo = fig.renderText("Universe Bros")
Jugando = False


def dibujar_hitbox(pantalla, rect, camara_x, color=(0, 255, 0)):
    pygame.draw.rect(
        pantalla,
        color,
        (rect.x - camara_x, rect.y, rect.width, rect.height),
        2
    )


def mostrar_menu():
    print(Fore.BLUE + Titulo)
    print(Fore.LIGHTYELLOW_EX + "\n=======MENU=======")
    print(Fore.GREEN + "1-Jugar")
    print(Fore.BLUE + "2-Mostrar Puntajes")
    print(Fore.RED + "3-Salir")
    print(Fore.LIGHTYELLOW_EX + "------------------")
    print(Style.RESET_ALL)


def seleccion_pj():
    PersonajeExistente = False
    while not PersonajeExistente:
        Personajes = str(input("Seleccione un personaje (1-3: 1=Pato, 2=Tung, 3=Mago): "))

        if Personajes == '1':
            ImgQuietoD = "ImagenesPato/Pato Quieto Derecha.png"
            ImgQuietoI = "ImagenesPato/Pato Quieto Izquierda.png"
            ImgCaminandoD = "ImagenesPato/Pato Caminando Derecha.png"
            ImgCaminandoI = "ImagenesPato/Pato Caminando Izquierda.png"
            ImgQuietoF = "ImagenesPato/Pato Quieto Frente.png"
            ImgSaltoD = "ImagenesPato/Pato Salto Derecha.png"
            ImgSaltoI = "ImagenesPato/Pato Salto Izquierda.png"
            PersonajeNombre = "Pato"
            PersonajeExistente = True
            Nombre = str(input(Fore.GREEN + "Ingrese su nombre: "))

        elif Personajes == '2':
            ImgQuietoD = "ImagenesTung/Tung Quieto Derecha.png"
            ImgQuietoI = "ImagenesTung/Tung Quieto Izquierda.png"
            ImgCaminandoD = "ImagenesTung/Tung Caminando Derecha.png"
            ImgCaminandoI = "ImagenesTung/Tung Caminando Izquierda.png"
            ImgQuietoF = "ImagenesTung/Tung  Quieto Frente.png"
            ImgSaltoD = "ImagenesTung/Tung Salto Derecha.png"
            ImgSaltoI = "ImagenesTung/Tung Salto Izquierda.png"
            PersonajeNombre = "Tung"
            PersonajeExistente = True
            Nombre = str(input(Fore.GREEN + "Ingrese su nombre: "))

        elif Personajes == '3':
            ImgQuietoD = "ImagenesMago/Mago Quieto Derecha.png"
            ImgQuietoI = "ImagenesMago/Mago Quieto Izquierda.png"
            ImgCaminandoD = "ImagenesMago/Mago Caminando Derecha.png"
            ImgCaminandoI = "ImagenesMago/Mago Caminando Izquierda.png"
            ImgQuietoF = "ImagenesMago/Mago Quieto Frente.png"
            ImgSaltoD = "ImagenesMago/Mago Salto Derecha.png"
            ImgSaltoI = "ImagenesMago/Mago Salto Izquierda.png"
            PersonajeNombre = "Mago"
            PersonajeExistente = True
            Nombre = str(input(Fore.GREEN + "Ingrese su nombre: "))

        else:
            print(Fore.RED + "Solo del 1 al 3")

    return (
        ImgQuietoD, ImgQuietoI, ImgCaminandoD, ImgCaminandoI,
        ImgQuietoF, ImgSaltoD, ImgSaltoI, Nombre, PersonajeNombre
    )


def Despedida():
    ADIOS = fig.renderText("ADIOS...")
    print(Fore.RED + ADIOS)
    print(Style.RESET_ALL)


def Juego(ImgQuietoD, ImgQuietoI, ImgCaminandoD, ImgCaminandoI, ImgQuietoF, ImgSaltoD, ImgSaltoI, Nombre, PersonajeNombre="Pato", ip_servidor="127.0.0.1"):
    Jugando = True
    pygame.init()
    pygame.mixer.init()
    musica()

    # Conexión al servidor multijugador (TCP + UDP + HTTP)
    red = ClienteRed(host=ip_servidor)
    red.conectar(Nombre, PersonajeNombre)

    Plataforma = "Objetos/PlataformaUa.png"
    Escala_de_P = pygame.transform.scale(pygame.image.load(Plataforma), (96, 96))

    Plataformas = [
        pygame.Rect(-1000, 595, 11000, 20),  # Piso
        pygame.Rect(250, 520, 85, 20),      # Messi
        pygame.Rect(5300, 515, 85, 20),     # cr7
        pygame.Rect(800, 535, 85, 20),
        pygame.Rect(600, 435, 85, 20),
        pygame.Rect(800, 335, 85, 20),
        pygame.Rect(600, 235, 85, 20),
        pygame.Rect(800, 135, 85, 20),
        pygame.Rect(6800, 520, 85, 20),
        pygame.Rect(6600, 420, 85, 20),
        pygame.Rect(6800, 320, 85, 20),
        pygame.Rect(6600, 220, 85, 20),
        pygame.Rect(6800, 110, 85, 20),
    ]

    tiempo_inicial = pygame.time.get_ticks()
    Limite_tiempo = 100

    # Enemigos
    Posicionxy_Hitbox_H = pygame.Rect(4500, 520, 48, 80)
    Escala_de_H = pygame.transform.scale(pygame.image.load("EnemigosIMG/Omero chino.gif"), (96, 96))

    Posicionxy_Hitbox_CJ = pygame.Rect(4000, 520, 48, 80)
    Escala_de_CJ = pygame.transform.scale(pygame.image.load("EnemigosIMG/CJ.png"), (96, 96))

    Posicionxy_Hitbox_TRL = pygame.Rect(3500, 520, 80, 80)
    Escala_de_TRL = pygame.transform.scale(pygame.image.load("EnemigosIMG/tralalero tralala.png"), (128, 96))

    Posicionxy_Hitbox_D = pygame.Rect(3000, 520, 48, 80)
    Escala_de_D = pygame.transform.scale(pygame.image.load("EnemigosIMG/doom derecha .png"), (96, 128))

    Posicionxy_Hitbox_N = pygame.Rect(2500, 520, 100, 100)
    Escala_de_N = pygame.transform.scale(pygame.image.load("EnemigosIMG/enemigo volador .png"), (128, 128))

    Posicionxy_Hitbox_DC = pygame.Rect(6000, 520, 130, 100)
    Escala_de_DC = pygame.transform.scale(pygame.image.load("EnemigosIMG/dragomcaneloni.png"), (200, 200))

    Posicionxy_Hitbox_7 = pygame.Rect(5500, 450, 32, 128)
    Escala_de_7 = pygame.transform.scale(pygame.image.load("EnemigosIMG/Chilena de cr7.png"), (200, 200))

    Posicionxy_Hitbox_10 = pygame.Rect(350, 450, 96, 128)
    Escala_de_10 = pygame.transform.scale(pygame.image.load("EnemigosIMG/messi.png"), (200, 200))

    Posicionxy_Hitbox_LGC = pygame.Rect(6000, 500, 90, 90)
    Escala_de_LGC = pygame.transform.scale(pygame.image.load("EnemigosIMG/LagrandeCombinacion.png"), (90, 90))

    Posicionxy_Hitbox_M = pygame.Rect(1000, 100, 96, 600)
    Escala_de_M = pygame.transform.scale(pygame.image.load("EnemigosIMG/Marvin.png"), (200, 1000))

    Posicionxy_Hitbox_T = pygame.Rect(6900, 75, 96, 600)
    Escala_de_T = pygame.transform.scale(pygame.image.load("EnemigosIMG/Rung.exe.png"), (128, 600))

    pantalla = pygame.display.set_mode((1000, 800))
    pygame.display.set_caption(f"Universe Bros Online — {Nombre} ({PersonajeNombre})")
    Jugador = pygame.Rect(200, 515, 48, 80)
    reloj = pygame.time.Clock()

    fondo = pygame.transform.scale(pygame.image.load("mapa de fondo.png"), (2000, 800))

    AnimD = [
        pygame.transform.scale(pygame.image.load(ImgQuietoD), (96, 96)),
        pygame.transform.scale(pygame.image.load(ImgCaminandoD), (96, 96)),
    ]
    AnimI = [
        pygame.transform.scale(pygame.image.load(ImgQuietoI), (96, 96)),
        pygame.transform.scale(pygame.image.load(ImgCaminandoI), (96, 96)),
    ]
    SaltoD = pygame.transform.scale(pygame.image.load(ImgSaltoD), (96, 96))
    SaltoI = pygame.transform.scale(pygame.image.load(ImgSaltoI), (96, 96))
    Quieto = pygame.transform.scale(pygame.image.load(ImgQuietoF), (96, 96))

    # Sprites para dibujar a otros jugadores conectados según su personaje
    sprites_remotos = {
        "Pato": {
            "quieto": pygame.transform.scale(pygame.image.load("ImagenesPato/Pato Quieto Frente.png"), (96, 96)),
            "derecha": pygame.transform.scale(pygame.image.load("ImagenesPato/Pato Caminando Derecha.png"), (96, 96)),
            "izquierda": pygame.transform.scale(pygame.image.load("ImagenesPato/Pato Caminando Izquierda.png"), (96, 96)),
        },
        "Tung": {
            "quieto": pygame.transform.scale(pygame.image.load("ImagenesTung/Tung  Quieto Frente.png"), (96, 96)),
            "derecha": pygame.transform.scale(pygame.image.load("ImagenesTung/Tung Caminando Derecha.png"), (96, 96)),
            "izquierda": pygame.transform.scale(pygame.image.load("ImagenesTung/Tung Caminando Izquierda.png"), (96, 96)),
        },
        "Mago": {
            "quieto": pygame.transform.scale(pygame.image.load("ImagenesMago/Mago Quieto Frente.png"), (96, 96)),
            "derecha": pygame.transform.scale(pygame.image.load("ImagenesMago/Mago Caminando Derecha.png"), (96, 96)),
            "izquierda": pygame.transform.scale(pygame.image.load("ImagenesMago/Mago Caminando Izquierda.png"), (96, 96)),
        },
    }

    VelEny = 0
    Gravedad = 0.5
    EnElSuelo = True

    Velocidad_Enemigo_H = -3
    liminete_iz_H, liminete_der_H = 4300, 4900

    Velocidad_Enemigo_CJ = -3
    liminete_iz_CJ, liminete_der_CJ = 3800, 4300

    Velocidad_Enemigo_TRL = -3
    liminete_iz_TRL, liminete_der_TRL = 3200, 3800

    Velocidad_Enemigo_D = -3
    liminete_iz_D, liminete_der_D = 2700, 3200

    Velocidad_Enemigo_N = -3
    liminete_Sube_N, liminete_Baja_N = 300, 515

    Velocidad_Enemigo_DC = -3
    liminete_Sube_DC, liminete_Baja_DC = 300, 515

    Velocidad_Enemigo_LGC = -3
    liminete_iz_LGC, liminete_der_LGC = 5700, 6300

    Contador = 0
    PosicionXCamara = 0
    Mapa_Inicio = -1000
    Mapa_Fin = 9000

    Vida = 1
    ImgCorazon = pygame.transform.scale(pygame.image.load("Corazon lleno.png"), (200, 96))
    ImgCorazonVacio = pygame.transform.scale(pygame.image.load("Corazon Vasio.png"), (200, 96))

    mostrar_hitbox = False
    font = pygame.font.SysFont(None, 42)
    font_tag = pygame.font.SysFont(None, 24)
    puntos_actual = 0

    try:
        while Jugando:
            for i in pygame.event.get():
                if i.type == pygame.QUIT:
                    Jugando = False

                if i.type == pygame.KEYDOWN:
                    if i.key == pygame.K_h:
                        mostrar_hitbox = not mostrar_hitbox

            Movimiento = pygame.key.get_pressed()
            Derecha = False
            Izquierda = False

            if Movimiento[pygame.K_RIGHT]:
                Jugador.x += 11
                Derecha = True
            elif Movimiento[pygame.K_LEFT]:
                Jugador.x -= 11
                Izquierda = True

            if Movimiento[pygame.K_SPACE] and EnElSuelo:
                VelEny = -11
                EnElSuelo = False

            VelEny += Gravedad
            Jugador.y += VelEny

            if Jugador.left < Mapa_Inicio:
                Jugador.left = Mapa_Inicio

            if Jugador.right > Mapa_Fin:
                Jugador.right = Mapa_Fin

            tiempo_ms = pygame.time.get_ticks() - tiempo_inicial
            tiempo_seg = tiempo_ms // 1000
            tiempo_restante = Limite_tiempo - tiempo_seg
            puntos_actual = max(0, int((Jugador.x / 10) - tiempo_seg))

            if Jugador.right >= Mapa_Fin:
                with open("Estadisticas.txt", "a") as f:
                    Fecha = datetime.now().strftime("%d-%m-%Y")
                    f.write(f"{Nombre};{puntos_actual};{Fecha}\n")
                red.enviar_evento_tcp("meta", nombre=Nombre, personaje=PersonajeNombre, vida=Vida, puntos=puntos_actual, x=Jugador.x, y=Jugador.y)
                red.subir_puntaje_http(Nombre, PersonajeNombre, puntos_actual)
                Jugando = False

            PosicionXCamara = Jugador.x - 400

            if not EnElSuelo:
                if Derecha:
                    JugadorEstado = SaltoD
                    direccion_str = "derecha"
                elif Izquierda:
                    JugadorEstado = SaltoI
                    direccion_str = "izquierda"
                else:
                    JugadorEstado = Quieto
                    direccion_str = "quieto"
            else:
                if Derecha:
                    Contador += 0.15
                    if Contador >= len(AnimD):
                        Contador = 0
                    JugadorEstado = AnimD[int(Contador)]
                    direccion_str = "derecha"
                elif Izquierda:
                    Contador += 0.15
                    if Contador >= len(AnimI):
                        Contador = 0
                    JugadorEstado = AnimI[int(Contador)]
                    direccion_str = "izquierda"
                else:
                    JugadorEstado = Quieto
                    Contador = 0
                    direccion_str = "quieto"

            # Colisión con piso y plataformas
            for P in Plataformas:
                if Jugador.colliderect(P):
                    if VelEny > 0:
                        Jugador.bottom = P.top
                        VelEny = 0
                        EnElSuelo = True
                    elif VelEny < 0:
                        Jugador.top = P.bottom
                        VelEny = 0

            # Enviar posición continua por UDP al servidor
            red.enviar_posicion_udp(Jugador.x, Jugador.y, direccion_str, EnElSuelo)

            if tiempo_seg >= Limite_tiempo:
                with open("Estadisticas.txt", "a") as f:
                    Fecha = datetime.now().strftime("%d-%m-%Y")
                    f.write(f"{Nombre};{puntos_actual};{Fecha}\n")
                red.enviar_evento_tcp("game_over", nombre=Nombre, personaje=PersonajeNombre, vida=Vida, puntos=puntos_actual, x=Jugador.x, y=Jugador.y)
                red.subir_puntaje_http(Nombre, PersonajeNombre, puntos_actual)
                Jugando = False

            # Mostrar fondos
            pantalla.fill((0, 0, 0))
            for offset in (-2000, 0, 2000, 4000, 6000, 8000):
                pantalla.blit(fondo, (-PosicionXCamara + offset, 0))

            # Dibujar a los OTROS jugadores conectados en red
            otros = red.obtener_otros_jugadores()
            for pid, info in otros.items():
                pj_remoto = info.get("personaje", "Pato")
                dir_remota = info.get("direccion", "quieto")
                rx = int(info.get("x", 200))
                ry = int(info.get("y", 515))
                nombre_remoto = info.get("nombre", f"Jugador #{pid}")

                set_sprites = sprites_remotos.get(pj_remoto, sprites_remotos["Pato"])
                sprite_remoto = set_sprites.get(dir_remota, set_sprites["quieto"])
                pantalla.blit(sprite_remoto, (rx - PosicionXCamara - 23, ry))

                etiqueta = font_tag.render(f"{nombre_remoto} ({pj_remoto})", True, (56, 189, 248))
                pantalla.blit(etiqueta, (rx - PosicionXCamara - 20, ry - 22))

            # Dibujar jugador local y enemigos
            pantalla.blit(JugadorEstado, (Jugador.x - PosicionXCamara - 23, Jugador.y))
            pantalla.blit(Escala_de_H, (Posicionxy_Hitbox_H.x - PosicionXCamara - 30, Posicionxy_Hitbox_H.y - 15))
            pantalla.blit(Escala_de_CJ, (Posicionxy_Hitbox_CJ.x - PosicionXCamara - 30, Posicionxy_Hitbox_CJ.y - 15))
            pantalla.blit(Escala_de_TRL, (Posicionxy_Hitbox_TRL.x - PosicionXCamara - 30, Posicionxy_Hitbox_TRL.y - 15))
            pantalla.blit(Escala_de_D, (Posicionxy_Hitbox_D.x - PosicionXCamara - 30, Posicionxy_Hitbox_D.y - 15))
            pantalla.blit(Escala_de_N, (Posicionxy_Hitbox_N.x - PosicionXCamara - 10, Posicionxy_Hitbox_N.y - 15))
            pantalla.blit(Escala_de_DC, (Posicionxy_Hitbox_DC.x - PosicionXCamara - 40, Posicionxy_Hitbox_DC.y - 30))
            pantalla.blit(Escala_de_7, (Posicionxy_Hitbox_7.x - PosicionXCamara - 100, Posicionxy_Hitbox_7.y))
            pantalla.blit(Escala_de_LGC, (Posicionxy_Hitbox_LGC.x - PosicionXCamara - 10, Posicionxy_Hitbox_LGC.y - 10))

            for idx in range(1, len(Plataformas)):
                dy = -15 if idx == 1 else -10
                pantalla.blit(Escala_de_P, (Plataformas[idx].x - PosicionXCamara, Plataformas[idx].y + dy))

            pantalla.blit(Escala_de_10, (Posicionxy_Hitbox_10.x - PosicionXCamara - 30, Posicionxy_Hitbox_10.y - 50))
            pantalla.blit(Escala_de_M, (Posicionxy_Hitbox_M.x - PosicionXCamara - 30, Posicionxy_Hitbox_M.y))
            pantalla.blit(Escala_de_T, (Posicionxy_Hitbox_T.x - PosicionXCamara - 30, Posicionxy_Hitbox_T.y - 20))

            if mostrar_hitbox:
                dibujar_hitbox(pantalla, Jugador, PosicionXCamara, (0, 255, 0))
                for rect_obj in [
                    Posicionxy_Hitbox_H, Posicionxy_Hitbox_CJ, Posicionxy_Hitbox_TRL,
                    Posicionxy_Hitbox_D, Posicionxy_Hitbox_N, Posicionxy_Hitbox_DC,
                    Posicionxy_Hitbox_7, Posicionxy_Hitbox_10, Posicionxy_Hitbox_M,
                    Posicionxy_Hitbox_T, Posicionxy_Hitbox_LGC
                ] + Plataformas[1:]:
                    dibujar_hitbox(pantalla, rect_obj, PosicionXCamara, (255, 0, 0))

            if Vida == 1:
                pantalla.blit(ImgCorazon, (-65, -10))
            else:
                pantalla.blit(ImgCorazonVacio, (-65, -10))

            # HUD: Tiempo, Puntos y Estado de Red
            estado_red_txt = f"ONLINE ({len(otros) + 1} jug.)" if red.conectado else "OFFLINE"
            color_red = (74, 222, 128) if red.conectado else (248, 113, 113)
            txt_red = font_tag.render(f"RED: {estado_red_txt} | SRV: {ip_servidor}", True, color_red)
            txt_tiempo = font.render(f"Tiempo: {tiempo_restante}", True, (255, 255, 255))
            txt_puntos = font.render(f"Puntos: {puntos_actual}", True, (255, 255, 255))

            pantalla.blit(txt_red, (15, 75))
            pantalla.blit(txt_tiempo, (780, 10))
            pantalla.blit(txt_puntos, (780, 50))

            # Colisiones con enemigos
            enemigos = [
                Posicionxy_Hitbox_H, Posicionxy_Hitbox_TRL, Posicionxy_Hitbox_D,
                Posicionxy_Hitbox_CJ, Posicionxy_Hitbox_N, Posicionxy_Hitbox_7,
                Posicionxy_Hitbox_10, Posicionxy_Hitbox_LGC, Posicionxy_Hitbox_DC,
                Posicionxy_Hitbox_M, Posicionxy_Hitbox_T
            ]
            if any(Jugador.colliderect(e) for e in enemigos):
                Vida -= 1

            if Vida <= 0:
                with open("Estadisticas.txt", "a") as f:
                    Fecha = datetime.now().strftime("%d-%m-%Y")
                    f.write(f"{Nombre};{puntos_actual};{Fecha}\n")
                red.enviar_evento_tcp("game_over", nombre=Nombre, personaje=PersonajeNombre, vida=0, puntos=puntos_actual, x=Jugador.x, y=Jugador.y)
                red.subir_puntaje_http(Nombre, PersonajeNombre, puntos_actual)
                Jugando = False

            # Movimiento de enemigos
            Posicionxy_Hitbox_H.x += Velocidad_Enemigo_H
            if Posicionxy_Hitbox_H.x <= liminete_iz_H:
                Velocidad_Enemigo_H = abs(Velocidad_Enemigo_H)
            elif Posicionxy_Hitbox_H.right >= liminete_der_H:
                Velocidad_Enemigo_H = -abs(Velocidad_Enemigo_H)

            Posicionxy_Hitbox_CJ.x += Velocidad_Enemigo_CJ
            if Posicionxy_Hitbox_CJ.x <= liminete_iz_CJ:
                Velocidad_Enemigo_CJ = abs(Velocidad_Enemigo_CJ)
            elif Posicionxy_Hitbox_CJ.right >= liminete_der_CJ:
                Velocidad_Enemigo_CJ = -abs(Velocidad_Enemigo_CJ)

            Posicionxy_Hitbox_TRL.x += Velocidad_Enemigo_TRL
            if Posicionxy_Hitbox_TRL.x <= liminete_iz_TRL:
                Velocidad_Enemigo_TRL = abs(Velocidad_Enemigo_TRL)
            elif Posicionxy_Hitbox_TRL.right >= liminete_der_TRL:
                Velocidad_Enemigo_TRL = -abs(Velocidad_Enemigo_TRL)

            Posicionxy_Hitbox_D.x += Velocidad_Enemigo_D
            if Posicionxy_Hitbox_D.x <= liminete_iz_D:
                Velocidad_Enemigo_D = abs(Velocidad_Enemigo_D)
            elif Posicionxy_Hitbox_D.right >= liminete_der_D:
                Velocidad_Enemigo_D = -abs(Velocidad_Enemigo_D)

            Posicionxy_Hitbox_N.y += Velocidad_Enemigo_N
            if Posicionxy_Hitbox_N.y <= liminete_Sube_N:
                Velocidad_Enemigo_N = abs(Velocidad_Enemigo_N)
            elif Posicionxy_Hitbox_N.y >= liminete_Baja_N:
                Velocidad_Enemigo_N = -abs(Velocidad_Enemigo_N)

            Posicionxy_Hitbox_DC.y += Velocidad_Enemigo_DC
            if Posicionxy_Hitbox_DC.y <= liminete_Sube_DC:
                Velocidad_Enemigo_DC = abs(Velocidad_Enemigo_DC)
            elif Posicionxy_Hitbox_DC.y >= liminete_Baja_DC:
                Velocidad_Enemigo_DC = -abs(Velocidad_Enemigo_DC)

            Posicionxy_Hitbox_LGC.x += Velocidad_Enemigo_LGC
            if Posicionxy_Hitbox_LGC.x <= liminete_iz_LGC:
                Velocidad_Enemigo_LGC = abs(Velocidad_Enemigo_LGC)
            elif Posicionxy_Hitbox_LGC.right >= liminete_der_LGC:
                Velocidad_Enemigo_LGC = -abs(Velocidad_Enemigo_LGC)

            pygame.display.update()
            reloj.tick(60)
    finally:
        red.cerrar()


def musica():
    try:
        pygame.mixer.music.load("musica/91476_Glorious_morning.wav")
        pygame.mixer.music.play(-1)
        pygame.mixer.music.set_volume(0.5)
    except Exception:
        print("Aviso: Sin música de fondo (archivo no encontrado o vacío).")