# Universe Bros — Juego Multijugador con Arquitectura de Red Multiprotocolo

Proyecto de redes y programación en Python que implementa un juego multijugador en red local bajo una arquitectura **Cliente-Servidor**, integrando tres protocolos simultáneos (**TCP**, **UDP** y **HTTP**), simulación de red en Cisco Packet Tracer y pruebas de conectividad en Windows.

## Arquitectura de Red

El servidor escucha en `0.0.0.0` (todas las interfaces de red disponibles: Wi-Fi, Ethernet o hotspot de datos móviles) y levanta tres servicios concurrentes mediante hilos (`threading`):

| Protocolo | Puerto | Función |
|           |        |         |
| **TCP**   | `5555` | Handshake inicial, asignación de ID (`bienvenida`), eventos críticos (`registro`, `meta`, `vida`, `puntos`) y confirmaciones (`ack`) con mensajes JSON delimitados por `\n`.|
| **UDP**   | `5556` | Movimiento en tiempo real (`x`, `y`, `direccion`, `en_suelo`). Usa números de secuencia (`seq`) para descartar paquetes viejos/desordenados y estimar pérdida de paquetes. |
| **HTTP**  | `8080` | Monitor Web en vivo (`/monitor`) y API REST (`/api/estado`, `/api/puntajes`) para consultar métricas y guardar puntajes de forma persistente en `puntajes_servidor.json`. |

## Estructura del Proyecto

```text
Universe-Bros/
├── codigo/
│   ├── main.py                      # Menú principal, selección de personaje, IP dinámica y gráficas locales
│   ├── Funciones.py                 # Lógica gráfica y bucle principal del juego
│   ├── servidor.py                  # Servidor multiprotocolo (TCP 5555, UDP 5556, HTTP 8080)
│   ├── cliente_red.py               # Clase ClienteRed (hilos TCP/UDP, modo sin conexión y POST HTTP)
│   ├── Estadisticas.txt             # Registro local de partidas para gráficas con pandas y matplotlib
│   └── puntajes_servidor.json       # Ranking global persistente gestionado vía HTTP
├── simulacion/
│   └── topologia_universe_bros.pkt  # Simulación de red en Cisco Packet Tracer
└── README.md
```

## Requisitos Previos

- **Python 3.8 o superior**
- Librerías externas:

```bash
pip install pandas matplotlib colorama pygame
```

*(Los módulos `socket`, `threading`, `json`, `http.server` y `urllib.request` forman parte de la biblioteca estándar de Python).*

## Instrucciones de Ejecución

### 1. Iniciar el Servidor (PC Anfitriona)

Desde la carpeta `codigo/`, ejecutar:

```bash
python servidor.py
```

Al arrancar, el servidor detecta automáticamente la IPv4 local de la red activa y muestra en consola la dirección junto con los puertos abiertos:

```text
Servidor iniciado en IP: 192.168.x.x
TCP: 5555 | UDP: 5556 | Monitor Web: [http://192.168.](http://192.168.)x.x:8080/monitor
```

### 2. Conectar Clientes (PC Anfitriona y Segunda PC)

Con ambas computadoras conectadas a la misma red local (Wi-Fi doméstico o hotspot móvil), ejecutar en cada equipo:

```bash
python main.py
```

1. Seleccionar la opción **1** y elegir personaje.
2. Escribir la **IP del servidor** que imprimió la consola del anfitrión (en la PC anfitriona también se puede presionar `Enter` para conectar a `127.0.0.1`).
3. Si el servidor no responde en 3 segundos, `ClienteRed` entra automáticamente en **modo sin conexión** sin cerrar el juego.

### 3. Monitor Web en Vivo

Abrir en cualquier navegador dentro de la misma red:

```text
http://<IP_DEL_SERVIDOR>:8080/monitor
```

El monitor se actualiza cada segundo mostrando IP del servidor, tiempo activo, paquetes TCP/UDP recibidos y enviados, paquetes UDP descartados/perdidos, jugadores conectados con coordenadas `(X, Y)` y tabla de puntajes.

## Configuración del Firewall en Windows

Si Windows Defender bloquea las conexiones entrantes desde la segunda PC (común en redes marcadas como *Públicas* o hotspots), ejecutar en CMD o PowerShell como Administrador en la PC servidor:

```bat
netsh advfirewall firewall add rule name="UniverseBros TCP 5555" dir=in action=allow protocol=TCP localport=5555
netsh advfirewall firewall add rule name="UniverseBros UDP 5556" dir=in action=allow protocol=UDP localport=5556
netsh advfirewall firewall add rule name="UniverseBros HTTP 8080" dir=in action=allow protocol=TCP localport=8080
```
- **Cisco Packet Tracer:** Topología con 1 router Cisco 1941 (`Router0`), 2 switches 2960-24TT (`Switch0` y `Switch1`), 1 servidor y 4 PCs divididos en dos subredes IPv4:
  - `192.168.10.0/24` (`Switch0`) — `Servidor_Juego` y `Monitor_Web`.
  - `192.168.20.0/24` (`Switch1`) — `Jugador_1`, `Jugador_2` y `Jugador_3`.
- **Pruebas en equipos reales (Windows):**
  - Conectividad validada con `ping <IP_SERVIDOR>` (`0%` de pérdida, `TTL=127`).
  - Puertos en escucha verificados con `netstat -ano | findstr "5555 5556 8080"`.
  - Reglas de entrada validadas en el Firewall de Windows Defender.
  - Partidas multijugador probadas entre dos PC en Wi-Fi residencial (`192.168.100.12`) y hotspot de datos móviles.

## Integrantes

- *Fabian Valenzuela*
- *Miguel Galndo*
- *Christian Monge*
- *Isaias Aquintero*
- **Materia: Redes*