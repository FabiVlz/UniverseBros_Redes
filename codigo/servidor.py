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
ARCHIVO_PUNTAJES = "puntajes_servidor.json"

lock = threading.Lock()
jugadores = {}
direcciones_udp = {}  # player_id -> (ip, puerto_udp)
siguiente_id = 1
inicio_servidor = time.time()

metricas = {
    "tcp_rx": 0,
    "tcp_tx": 0,
    "udp_rx": 0,
    "udp_tx": 0,
    "udp_descartados": 0,
    "udp_perdidos_est": 0,
    "conexiones_totales": 0,
}

HTML_MONITOR = """<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <title>Universe Bros Online — Monitor TCP/UDP/HTTP</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #0f172a; color: #e2e8f0; margin: 0; padding: 24px; }
    h1, h2 { color: #38bdf8; margin-top: 0; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; margin-bottom: 24px; }
    .card { background: #1e293b; border: 1px solid #334155; border-radius: 10px; padding: 14px; }
    .label { font-size: 11px; color: #94a3b8; text-transform: uppercase; }
    .value { font-size: 22px; font-weight: bold; margin-top: 6px; color: #f8fafc; }
    table { width: 100%; border-collapse: collapse; background: #1e293b; border-radius: 10px; overflow: hidden; margin-bottom: 24px; }
    th, td { padding: 10px 12px; text-align: left; border-bottom: 1px solid #334155; }
    th { background: #020617; color: #38bdf8; }
    .ok { color: #4ade80; font-weight: bold; }
  </style>
</head>
<body>
  <h1>Universe Bros Online — Monitor de Red en Vivo</h1>
  <p>Estado: <span class="ok">EN LINEA</span> | IP LAN: <strong id="ip">-</strong> | TCP: <strong>5555</strong> | UDP: <strong>5556</strong> | HTTP: <strong>8080</strong></p>

  <div class="grid">
    <div class="card"><div class="label">Jugadores Activos</div><div class="value" id="activos">0</div></div>
    <div class="card"><div class="label">TCP (RX / TX)</div><div class="value" id="tcp">0 / 0</div></div>
    <div class="card"><div class="label">UDP (RX / TX)</div><div class="value" id="udp">0 / 0</div></div>
    <div class="card"><div class="label">UDP Desorden / Perdidos</div><div class="value" id="udp_loss">0 / 0</div></div>
    <div class="card"><div class="label">Tiempo Activo (s)</div><div class="value" id="uptime">0</div></div>
  </div>

  <h2>Jugadores Conectados en Partida</h2>
  <table>
    <thead>
      <tr><th>ID</th><th>Nombre</th><th>Personaje</th><th>IP Cliente</th><th>Posición (X, Y)</th><th>Vida</th><th>Puntos</th><th>Último Seq UDP</th></tr>
    </thead>
    <tbody id="tabla-jugadores">
      <tr><td colspan="8">Esperando conexiones de jugadores...</td></tr>
    </tbody>
  </table>

  <h2>Ranking Global (Servicio HTTP /api/puntajes)</h2>
  <table>
    <thead>
      <tr><th>#</th><th>Jugador</th><th>Personaje</th><th>Puntos</th><th>Fecha</th></tr>
    </thead>
    <tbody id="tabla-ranking">
      <tr><td colspan="5">Sin puntajes registrados aún.</td></tr>
    </tbody>
  </table>

  <script>
    async function actualizar() {
      try {
        const res = await fetch('/api/estado');
        const data = await res.json();
        document.getElementById('ip').textContent = data.ip;
        document.getElementById('activos').textContent = Object.keys(data.jugadores).length;
        document.getElementById('tcp').textContent = `${data.metricas.tcp_rx} / ${data.metricas.tcp_tx}`;
        document.getElementById('udp').textContent = `${data.metricas.udp_rx} / ${data.metricas.udp_tx}`;
        document.getElementById('udp_loss').textContent = `${data.metricas.udp_descartados} / ${data.metricas.udp_perdidos_est}`;
        document.getElementById('uptime').textContent = data.uptime;

        const tbody = document.getElementById('tabla-jugadores');
        const lista = Object.entries(data.jugadores);
        if (lista.length === 0) {
          tbody.innerHTML = '<tr><td colspan="8">Esperando conexiones de jugadores...</td></tr>';
        } else {
          tbody.innerHTML = lista.map(([id, j]) => `
            <tr>
              <td>#${id}</td>
              <td>${j.nombre}</td>
              <td>${j.personaje}</td>
              <td>${j.ip}</td>
              <td>(${j.x}, ${j.y})</td>
              <td>${j.vida}</td>
              <td>${j.puntos}</td>
              <td>${j.ultimo_seq}</td>
            </tr>
          `).join('');
        }

        const resRank = await fetch('/api/puntajes');
        const ranking = await resRank.json();
        const tbodyRank = document.getElementById('tabla-ranking');
        if (ranking.length === 0) {
          tbodyRank.innerHTML = '<tr><td colspan="5">Sin puntajes registrados aún.</td></tr>';
        } else {
          tbodyRank.innerHTML = ranking.slice(0, 10).map((r, i) => `
            <tr>
              <td>${i + 1}</td>
              <td>${r.nombre}</td>
              <td>${r.personaje}</td>
              <td>${r.puntos}</td>
              <td>${r.fecha}</td>
            </tr>
          `).join('');
        }
      } catch (e) {}
    }
    actualizar();
    setInterval(actualizar, 800);
  </script>
</body>
</html>
"""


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
    lista.sort(key=lambda item: item["puntos"], reverse=True)
    with open(ARCHIVO_PUNTAJES, "w", encoding="utf-8") as f:
        json.dump(lista[:50], f, ensure_ascii=False, indent=2)
    return lista


# ==================== SERVICIO HTTP (PUERTO 8080) ====================
class MonitorHTTPHandler(BaseHTTPRequestHandler):
    def _enviar_json(self, codigo, objeto):
        body = json.dumps(objeto, ensure_ascii=False).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/estado":
            with lock:
                payload = {
                    "ip": IP_LOCAL,
                    "uptime": int(time.time() - inicio_servidor),
                    "metricas": dict(metricas),
                    "jugadores": jugadores,
                }
            self._enviar_json(200, payload)

        elif self.path == "/api/puntajes":
            self._enviar_json(200, cargar_puntajes())

        elif self.path in ("/", "/monitor"):
            body = HTML_MONITOR.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == "/api/puntajes":
            longitud = int(self.headers.get("Content-Length", 0))
            raw = self.rfile.read(longitud).decode("utf-8", errors="ignore")
            try:
                datos = json.loads(raw)
                ranking = guardar_puntaje(
                    datos.get("nombre", "Jugador"),
                    datos.get("personaje", "Pato"),
                    datos.get("puntos", 0),
                )
                print(f"[HTTP] Puntaje guardado: {datos.get('nombre')} -> {datos.get('puntos')} pts")
                self._enviar_json(201, {"ok": True, "ranking": ranking[:10]})
            except Exception as e:
                self._enviar_json(400, {"ok": False, "error": str(e)})
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        return


# ==================== SERVICIO UDP (PUERTO 5556) ====================
def bucle_udp():
    sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock_udp.bind((HOST, PUERTO_UDP))
    seq_servidor = 0

    while True:
        try:
            data, addr = sock_udp.recvfrom(4096)
            msg = json.loads(data.decode("utf-8", errors="ignore"))
            pid = str(msg.get("id", ""))
            seq = int(msg.get("seq", 0))

            with lock:
                metricas["udp_rx"] += 1
                if pid not in jugadores:
                    continue

                jugador = jugadores[pid]
                ultimo = jugador["ultimo_seq"]

                # Control de orden y pérdida de paquetes UDP
                if seq <= ultimo:
                    metricas["udp_descartados"] += 1
                    continue
                if ultimo > 0 and seq > ultimo + 1:
                    metricas["udp_perdidos_est"] += (seq - ultimo - 1)

                jugador["ultimo_seq"] = seq
                jugador["x"] = int(msg.get("x", jugador["x"]))
                jugador["y"] = int(msg.get("y", jugador["y"]))
                jugador["direccion"] = msg.get("direccion", jugador["direccion"])
                jugador["en_suelo"] = bool(msg.get("en_suelo", True))
                direcciones_udp[pid] = addr

                seq_servidor += 1
                snapshot = json.dumps({
                    "tipo": "posiciones",
                    "seq": seq_servidor,
                    "jugadores": jugadores,
                }).encode("utf-8")

                destinos = list(direcciones_udp.values())

            for dest in destinos:
                try:
                    sock_udp.sendto(snapshot, dest)
                    with lock:
                        metricas["udp_tx"] += 1
                except Exception:
                    pass
        except Exception:
            continue


# ==================== SERVICIO TCP (PUERTO 5555) ====================
def manejar_cliente_tcp(conn, addr, player_id):
    pid = str(player_id)
    print(f"[TCP +] Jugador #{pid} conectado desde {addr[0]}:{addr[1]}")
    with lock:
        metricas["conexiones_totales"] += 1
        jugadores[pid] = {
            "ip": addr[0],
            "nombre": f"Jugador {pid}",
            "personaje": "Pato",
            "x": 200,
            "y": 515,
            "vida": 1,
            "puntos": 0,
            "direccion": "quieto",
            "en_suelo": True,
            "ultimo_seq": 0,
        }

    try:
        bienvenida = json.dumps({
            "tipo": "bienvenida",
            "id": pid,
            "puerto_udp": PUERTO_UDP,
            "puerto_http": PUERTO_HTTP,
        }) + "\n"
        conn.sendall(bienvenida.encode("utf-8"))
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
                try:
                    msg = json.loads(linea)
                except json.JSONDecodeError:
                    continue

                with lock:
                    metricas["tcp_rx"] += 1
                    estado = jugadores[pid]
                    evento = msg.get("evento", "actualizar")

                    for campo in ("nombre", "personaje", "vida", "puntos", "x", "y"):
                        if campo in msg:
                            estado[campo] = msg[campo]

                    if evento in ("registro", "meta", "game_over"):
                        print(f"[TCP EVENTO] #{pid} ({estado['nombre']}) -> {evento.upper()} | Puntos: {estado['puntos']}")

                    respuesta = json.dumps({"tipo": "ack", "jugadores": jugadores}) + "\n"
                    metricas["tcp_tx"] += 1

                conn.sendall(respuesta.encode("utf-8"))
    except (ConnectionResetError, BrokenPipeError, OSError):
        pass
    finally:
        with lock:
            jugadores.pop(pid, None)
            direcciones_udp.pop(pid, None)
        conn.close()
        print(f"[TCP -] Jugador #{pid} desconectado ({addr[0]})")


def iniciar_servidor():
    global siguiente_id
    httpd = ThreadingHTTPServer((HOST, PUERTO_HTTP), MonitorHTTPHandler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    threading.Thread(target=bucle_udp, daemon=True).start()

    servidor_tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor_tcp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor_tcp.bind((HOST, PUERTO_TCP))
    servidor_tcp.listen(10)
    servidor_tcp.settimeout(1.0)

    print("=======================================================")
    print("  UNIVERSE BROS ONLINE — SERVIDOR MULTIPROTOCOLO")
    print(f"  IP LAN (comparte esta IP a la PC 2): {IP_LOCAL}")
    print(f"  Puerto TCP (Eventos críticos)     : {PUERTO_TCP}")
    print(f"  Puerto UDP (Posiciones en vivo)   : {PUERTO_UDP}")
    print(f"  Monitor Web & API HTTP            : http://{IP_LOCAL}:{PUERTO_HTTP}/monitor")
    print("  Presiona Ctrl + C para detener.")
    print("=======================================================")

    try:
        while True:
            try:
                conn, addr = servidor_tcp.accept()
            except socket.timeout:
                continue

            with lock:
                pid = siguiente_id
                siguiente_id += 1

            threading.Thread(target=manejar_cliente_tcp, args=(conn, addr, pid), daemon=True).start()
    except KeyboardInterrupt:
        print("\n[!] Deteniendo servidor...")
    finally:
        servidor_tcp.close()
        httpd.shutdown()
        print("[OK] Servidor apagado.")


if __name__ == "__main__":
    iniciar_servidor()