import json
import socket
import threading
import urllib.request


class ClienteRed:
    def __init__(self, host="127.0.0.1", puerto_tcp=5555, puerto_udp=5556, puerto_http=8080):
        self.host = host
        self.puerto_tcp = puerto_tcp
        self.puerto_udp = puerto_udp
        self.puerto_http = puerto_http

        self.sock_tcp = None
        self.sock_udp = None
        self.mi_id = None
        self.conectado = False

        self.seq_salida = 0
        self.ultimo_seq_servidor = 0
        self.lock = threading.Lock()
        self.jugadores = {}

    def conectar(self, nombre, personaje):
        try:
            self.sock_tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock_tcp.settimeout(3.0)
            self.sock_tcp.connect((self.host, self.puerto_tcp))
            self.sock_tcp.settimeout(None)

            self.sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.sock_udp.bind(("0.0.0.0", 0))
            self.conectado = True

            # Esperar mensaje de bienvenida por TCP para obtener nuestro ID
            buffer = ""
            while "\n" not in buffer:
                datos = self.sock_tcp.recv(4096)
                if not datos:
                    raise ConnectionError("El servidor cerró la conexión.")
                buffer += datos.decode("utf-8", errors="ignore")

            linea, resto = buffer.split("\n", 1)
            bienvenida = json.loads(linea)
            self.mi_id = str(bienvenida.get("id"))

            # Hilos de escucha en segundo plano (TCP y UDP)
            threading.Thread(target=self._escuchar_tcp, args=(resto,), daemon=True).start()
            threading.Thread(target=self._escuchar_udp, daemon=True).start()

            # Registrar nombre y personaje elegido por TCP
            self.enviar_evento_tcp("registro", nombre=nombre, personaje=personaje)
            print(f"[RED] Conectado como Jugador #{self.mi_id} en {self.host}")
            return True
        except Exception as e:
            print(f"[RED] Modo offline (no se conectó a {self.host}): {e}")
            self.conectado = False
            return False

    def _escuchar_tcp(self, buffer_inicial=""):
        buffer = buffer_inicial
        try:
            while self.conectado:
                datos = self.sock_tcp.recv(4096)
                if not datos:
                    break
                buffer += datos.decode("utf-8", errors="ignore")
                while "\n" in buffer:
                    linea, buffer = buffer.split("\n", 1)
                    if not linea.strip():
                        continue
                    try:
                        msg = json.loads(linea)
                    except json.JSONDecodeError:
                        continue
                    if msg.get("tipo") == "ack":
                        with self.lock:
                            self.jugadores = msg.get("jugadores", {})
        except Exception:
            pass
        finally:
            self.conectado = False

    def _escuchar_udp(self):
        while self.conectado:
            try:
                data, _ = self.sock_udp.recvfrom(4096)
                msg = json.loads(data.decode("utf-8", errors="ignore"))
                if msg.get("tipo") == "posiciones":
                    seq = int(msg.get("seq", 0))
                    # Descartar paquetes UDP viejos o desordenados
                    if seq > self.ultimo_seq_servidor:
                        self.ultimo_seq_servidor = seq
                        with self.lock:
                            self.jugadores = msg.get("jugadores", {})
            except Exception:
                continue

    def enviar_posicion_udp(self, x, y, direccion, en_suelo):
        if not self.conectado or not self.sock_udp or not self.mi_id:
            return
        self.seq_salida += 1
        paquete = json.dumps({
            "id": self.mi_id,
            "seq": self.seq_salida,
            "x": int(x),
            "y": int(y),
            "direccion": direccion,
            "en_suelo": bool(en_suelo),
        }).encode("utf-8")
        try:
            self.sock_udp.sendto(paquete, (self.host, self.puerto_udp))
        except Exception:
            pass

    def enviar_evento_tcp(self, evento, **datos):
        if not self.conectado or not self.sock_tcp:
            return
        payload = {"evento": evento}
        payload.update(datos)
        mensaje = json.dumps(payload) + "\n"
        try:
            self.sock_tcp.sendall(mensaje.encode("utf-8"))
        except Exception:
            self.conectado = False

    def subir_puntaje_http(self, nombre, personaje, puntos):
        if not self.conectado:
            return
        url = f"http://{self.host}:{self.puerto_http}/api/puntajes"
        cuerpo = json.dumps({
            "nombre": nombre,
            "personaje": personaje,
            "puntos": int(puntos),
        }).encode("utf-8")
        req = urllib.request.Request(
            url, data=cuerpo, headers={"Content-Type": "application/json"}, method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=2.0) as resp:
                resp.read()
            print("[HTTP] Puntaje publicado en el ranking global.")
        except Exception as e:
            print(f"[HTTP] No se pudo subir puntaje: {e}")

    def obtener_otros_jugadores(self):
        with self.lock:
            return {
                pid: info for pid, info in self.jugadores.items()
                if str(pid) != str(self.mi_id)
            }

    def cerrar(self):
        self.conectado = False
        for s in (self.sock_tcp, self.sock_udp):
            if s:
                try:
                    s.close()
                except Exception:
                    pass