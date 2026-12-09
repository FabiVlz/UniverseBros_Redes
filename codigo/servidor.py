import json
import os
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = "0.0.0.0"
PUERTO_TCP = 5555
PUERTO_UDP = 5556
PUERTO_HTTP = 8080
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_PUNTAJES = os.path.join(BASE_DIR, "puntajes_servidor.json")

lock = threading.Lock()
jugadores = {}
direcciones_udp = {}
siguiente_id = 1
inicio_srv = time.time()

metricas = {
    "tcp_rx": 0, "tcp_tx": 0,
    "udp_rx": 0, "udp_tx": 0,
    "udp_descartados": 0, "udp_perdidos_est": 0,
}

HTML_MONITOR = """<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <title>Monitor Universe Bros</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 20px; background: #f2f2f2; }
    table { border-collapse: collapse; width: 100%; background: #fff; margin-bottom: 20px; }
    th, td { border: 1px solid #444; padding: 6px 10px; text-align: left; }
    th { background: #333; color: #fff; }
  </style>
</head>
<body>
  <h2>Universe Bros - Monitor de Red</h2>
  <p><b>Estado:</b> Activo | <b>IP Servidor:</b> <span id="ip">-</span> | <b>Tiempo activo:</b> <span id="uptime">0</span>s</p>
  <p>
    <b>TCP (Recibidos/Enviados):</b> <span id="tcp">0 / 0</span> |
    <b>UDP (Recibidos/Enviados):</b> <span id="udp">0 / 0</span> |
    <b>UDP Desordenados/Perdidos:</b> <span id="udp_loss">0 / 0</span>
  </p>

  <h3>Jugadores Conectados (<span id="activos">0</span>)</h3>
  <table>
    <tr><th>ID</th><th>Nombre</th><th>Personaje</th><th>IP</th><th>Posicion (X, Y)</th><th>Puntos</th><th>Seq UDP</th></tr>
    <tbody id="tabla-jugadores"><tr><td colspan="7">Sin jugadores conectados.</td></tr></tbody>
  </table>

  <h3>Tabla de Puntajes (HTTP)</h3>
  <table>
    <tr><th>#</th><th>Nombre</th><th>Personaje</th><th>Puntos</th><th>Fecha</th></tr>
    <tbody id="tabla-ranking"><tr><td colspan="5">Sin puntajes guardados.</td></tr></tbody>
  </table>

  <script>
    async function cargarDatos() {
      try {
        const res = await fetch('/api/estado');
        const d = await res.json();
        document.getElementById('ip').textContent = d.ip;
        document.getElementById('uptime').textContent = d.uptime;
        document.getElementById('tcp').textContent = d.metricas.tcp_rx + ' / ' + d.metricas.tcp_tx;
        document.getElementById('udp').textContent = d.metricas.udp_rx + ' / ' + d.metricas.udp_tx;
        document.getElementById('udp_loss').textContent = d.metricas.udp_descartados + ' / ' + d.metricas.udp_perdidos_est;

        const lista = Object.entries(d.jugadores);
        document.getElementById('activos').textContent = lista.length;
        document.getElementById('tabla-jugadores').innerHTML = lista.length
          ? lista.map(([id, j]) => `<tr><td>${id}</td><td>${j.nombre}</td><td>${j.personaje}</td><td>${j.ip}</td><td>(${j.x}, ${j.y})</td><td>${j.puntos}</td><td>${j.ultimo_seq}</td></tr>`).join('')
          : '<tr><td colspan="7">Sin jugadores conectados.</td></tr>';

        const rank = await (await fetch('/api/puntajes')).json();
        document.getElementById('tabla-ranking').innerHTML = rank.length
          ? rank.slice(0, 10).map((r, i) => `<tr><td>${i + 1}</td><td>${r.nombre}</td><td>${r.personaje}</td><td>${r.puntos}</td><td>${r.fecha}</td></tr>`).join('')
          : '<tr><td colspan="5">Sin puntajes guardados.</td></tr>';
      } catch (e) {}
    }
    cargarDatos();
    setInterval(cargarDatos, 1000);
  </script>
</body>
</html>"""


def obtener_ip_local():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()


IP_LOCAL = obtener_ip_local()


def cargar_puntajes():
    if not os.path.exists(ARCHIVO_PUNTAJES):
        return []
    try:
        with open(ARCHIVO_PUNTAJES, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def guardar_puntaje(nombre, personaje, puntos):
    lista = cargar_puntajes()
    lista.append({
        "nombre": nombre,
        "personaje": personaje,
        "puntos": int(puntos),
        "fecha": time.strftime("%d-%m-%Y %H:%M"),
    })
    lista.sort(key=lambda x: x["puntos"], reverse=True)
    with open(ARCHIVO_PUNTAJES, "w", encoding="utf-8") as f:
        json.dump(lista[:50], f, ensure_ascii=False, indent=2)
    return lista


class MonitorHTTP(BaseHTTPRequestHandler):
    def responder(self, codigo, contenido, tipo="application/json; charset=utf-8"):
        data = contenido.encode("utf-8") if isinstance(contenido, str) else json.dumps(contenido).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/api/estado":
            with lock:
                datos = {"ip": IP_LOCAL, "uptime": int(time.time() - inicio_srv), "metricas": dict(metricas), "jugadores": jugadores}
            self.responder(200, datos)
        elif self.path == "/api/puntajes":
            self.responder(200, cargar_puntajes())
        elif self.path in ("/", "/monitor"):
            self.responder(200, HTML_MONITOR, "text/html; charset=utf-8")
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == "/api/puntajes":
            tam = int(self.headers.get("Content-Length", 0))
            try:
                datos = json.loads(self.rfile.read(tam).decode("utf-8"))
                ranking = guardar_puntaje(datos.get("nombre", "Jugador"), datos.get("personaje", "Pato"), datos.get("puntos", 0))
                print(f"[HTTP] Puntaje guardado: {datos.get('nombre')} ({datos.get('puntos')} pts)")
                self.responder(201, {"ok": True, "ranking": ranking[:10]})
            except Exception as e:
                self.responder(400, {"ok": False, "error": str(e)})
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, *args):
        pass


def servicio_udp():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((HOST, PUERTO_UDP))
    seq_srv = 0

    while True:
        try:
            data, addr = sock.recvfrom(4096)
            msg = json.loads(data.decode("utf-8"))
            pid, seq = str(msg.get("id", "")), int(msg.get("seq", 0))

            with lock:
                metricas["udp_rx"] += 1
                if pid not in jugadores:
                    continue
                j = jugadores[pid]

                # Descartar paquetes viejos/desordenados y contar perdidos
                if seq <= j["ultimo_seq"]:
                    metricas["udp_descartados"] += 1
                    continue
                if j["ultimo_seq"] > 0 and seq > j["ultimo_seq"] + 1:
                    metricas["udp_perdidos_est"] += seq - j["ultimo_seq"] - 1

                j["ultimo_seq"] = seq
                j["x"], j["y"] = int(msg.get("x", j["x"])), int(msg.get("y", j["y"]))
                j["direccion"] = msg.get("direccion", j["direccion"])
                j["en_suelo"] = bool(msg.get("en_suelo", True))
                direcciones_udp[pid] = addr

                seq_srv += 1
                paquete = json.dumps({"tipo": "posiciones", "seq": seq_srv, "jugadores": jugadores}).encode("utf-8")
                destinos = list(direcciones_udp.values())

            for dest in destinos:
                try:
                    sock.sendto(paquete, dest)
                    with lock:
                        metricas["udp_tx"] += 1
                except Exception:
                    pass
        except Exception:
            continue


def atender_tcp(conn, addr, player_id):
    pid = str(player_id)
    print(f"[TCP] Jugador #{pid} conectado ({addr[0]})")
    with lock:
        jugadores[pid] = {
            "ip": addr[0], "nombre": f"Jugador {pid}", "personaje": "Pato",
            "x": 200, "y": 515, "vida": 1, "puntos": 0,
            "direccion": "quieto", "en_suelo": True, "ultimo_seq": 0,
        }

    try:
        conn.sendall((json.dumps({"tipo": "bienvenida", "id": pid}) + "\n").encode("utf-8"))
        with lock:
            metricas["tcp_tx"] += 1

        buffer = ""
        while True:
            datos = conn.recv(4096)
            if not datos:
                break
            buffer += datos.decode("utf-8", errors="ignore")

            while "\n" in buffer:
                linea, buffer = buffer.split("\n", 1)
                if not linea.strip():
                    continue
                msg = json.loads(linea)
                with lock:
                    metricas["tcp_rx"] += 1
                    for k in ("nombre", "personaje", "vida", "puntos", "x", "y"):
                        if k in msg:
                            jugadores[pid][k] = msg[k]
                    if msg.get("evento") in ("registro", "meta"):
                        print(f"[TCP] #{pid} ({jugadores[pid]['nombre']}) -> {msg['evento']} | {jugadores[pid]['puntos']} pts")
                    resp = json.dumps({"tipo": "ack", "jugadores": jugadores}) + "\n"
                    metricas["tcp_tx"] += 1
                conn.sendall(resp.encode("utf-8"))
    except Exception:
        pass
    finally:
        with lock:
            jugadores.pop(pid, None)
            direcciones_udp.pop(pid, None)
        conn.close()
        print(f"[TCP] Jugador #{pid} desconectado")


def iniciar():
    global siguiente_id
    httpd = ThreadingHTTPServer((HOST, PUERTO_HTTP), MonitorHTTP)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    threading.Thread(target=servicio_udp, daemon=True).start()

    srv_tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv_tcp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv_tcp.bind((HOST, PUERTO_TCP))
    srv_tcp.listen(10)
    srv_tcp.settimeout(1.0)

    print(f"Servidor iniciado en IP: {IP_LOCAL}")
    print(f"TCP: {PUERTO_TCP} | UDP: {PUERTO_UDP} | Monitor Web: http://{IP_LOCAL}:{PUERTO_HTTP}/monitor")

    try:
        while True:
            try:
                conn, addr = srv_tcp.accept()
            except socket.timeout:
                continue
            with lock:
                pid = siguiente_id
                siguiente_id += 1
            threading.Thread(target=atender_tcp, args=(conn, addr, pid), daemon=True).start()
    except KeyboardInterrupt:
        print("\nCerrando servidor...")
    finally:
        srv_tcp.close()
        httpd.shutdown()


if __name__ == "__main__":
    iniciar()