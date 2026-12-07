import json
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = "0.0.0.0"
PUERTO_JUEGO = 5555
PUERTO_MONITOR = 8080

lock = threading.Lock()
jugadores = {}
siguiente_id = 1
inicio_servidor = time.time()
metricas = {
    "paquetes_recibidos": 0,
    "paquetes_enviados": 0,
    "conexiones_totales": 0,
}

HTML_MONITOR = """<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <title>Universe Bros Online — Monitor de Red en Vivo</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #0f172a; color: #e2e8f0; margin: 0; padding: 24px; }
    h1 { color: #38bdf8; margin-top: 0; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin-bottom: 24px; }
    .card { background: #1e293b; border: 1px solid #334155; border-radius: 10px; padding: 16px; }
    .label { font-size: 12px; color: #94a3b8; text-transform: uppercase; }
    .value { font-size: 24px; font-weight: bold; margin-top: 6px; color: #f8fafc; }
    table { width: 100%; border-collapse: collapse; background: #1e293b; border-radius: 10px; overflow: hidden; }
    th, td { padding: 12px; text-align: left; border-bottom: 1px solid #334155; }
    th { background: #020617; color: #38bdf8; }
    .ok { color: #4ade80; font-weight: bold; }
  </style>
</head>
<body>
  <h1>Universe Bros Online — Monitor de Red en Vivo</h1>
  <p>Estado del servidor: <span class="ok">EN LINEA</span> | IP LAN: <strong id="ip">-</strong> | Puerto TCP: <strong id="puerto">-</strong></p>

  <div class="grid">
    <div class="card"><div class="label">Jugadores Activos</div><div class="value" id="activos">0</div></div>
    <div class="card"><div class="label">Paquetes Recibidos</div><div class="value" id="rx">0</div></div>
    <div class="card"><div class="label">Paquetes Enviados</div><div class="value" id="tx">0</div></div>
    <div class="card"><div class="label">Tiempo Activo (s)</div><div class="value" id="uptime">0</div></div>
  </div>

  <table>
    <thead>
      <tr><th>ID</th><th>IP Cliente</th><th>Personaje</th><th>Posición (X, Y)</th><th>Vida</th><th>Puntos</th></tr>
    </thead>
    <tbody id="tabla-jugadores">
      <tr><td colspan="6">Esperando conexiones de jugadores...</td></tr>
    </tbody>
  </table>

  <script>
    async function actualizar() {
      try {
        const res = await fetch('/api/estado');
        const data = await res.json();
        document.getElementById('ip').textContent = data.ip;
        document.getElementById('puerto').textContent = data.puerto_juego;
        document.getElementById('activos').textContent = Object.keys(data.jugadores).length;
        document.getElementById('rx').textContent = data.paquetes_recibidos;
        document.getElementById('tx').textContent = data.paquetes_enviados;
        document.getElementById('uptime').textContent = data.uptime;

        const tbody = document.getElementById('tabla-jugadores');
        const lista = Object.entries(data.jugadores);
        if (lista.length === 0) {
          tbody.innerHTML = '<tr><td colspan="6">Esperando conexiones de jugadores...</td></tr>';
          return;
        }
        tbody.innerHTML = lista.map(([id, j]) => `
          <tr>
            <td>#${id}</td>
            <td>${j.ip}</td>
            <td>${j.personaje}</td>
            <td>(${j.x}, ${j.y})</td>
            <td>${j.vida}</td>
            <td>${j.puntos}</td>
          </tr>
        `).join('');
      } catch (e) {}
    }
    actualizar();
    setInterval(actualizar, 1000);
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


class MonitorHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/estado":
            with lock:
                payload = {
                    "ip": IP_LOCAL,
                    "puerto_juego": PUERTO_JUEGO,
                    "uptime": int(time.time() - inicio_servidor),
                    "paquetes_recibidos": metricas["paquetes_recibidos"],
                    "paquetes_enviados": metricas["paquetes_enviados"],
                    "conexiones_totales": metricas["conexiones_totales"],
                    "jugadores": jugadores,
                }
            body = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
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

    def log_message(self, format, *args):
        return


def iniciar_monitor_http():
    httpd = ThreadingHTTPServer((HOST, PUERTO_MONITOR), MonitorHandler)
    hilo = threading.Thread(target=httpd.serve_forever, daemon=True)
    hilo.start()
    return httpd


def manejar_cliente(conn, addr, player_id):
    print(f"[+] Jugador #{player_id} conectado desde {addr[0]}:{addr[1]}")
    with lock:
        metricas["conexiones_totales"] += 1
        jugadores[str(player_id)] = {
            "ip": addr[0],
            "personaje": "Sin elegir",
            "x": 0,
            "y": 0,
            "vida": 3,
            "puntos": 0,
            "direccion": "derecha",
        }

    try:
        bienvenida = json.dumps({"tipo": "bienvenida", "id": str(player_id)}) + "\n"
        conn.sendall(bienvenida.encode("utf-8"))
        with lock:
            metricas["paquetes_enviados"] += 1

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
                    metricas["paquetes_recibidos"] += 1
                    estado = jugadores[str(player_id)]
                    for campo in ("personaje", "x", "y", "vida", "puntos", "direccion"):
                        if campo in msg:
                            estado[campo] = msg[campo]
                    respuesta = json.dumps({"tipo": "estado", "jugadores": jugadores}) + "\n"
                    metricas["paquetes_enviados"] += 1

                conn.sendall(respuesta.encode("utf-8"))
    except (ConnectionResetError, BrokenPipeError, OSError):
        pass
    finally:
        with lock:
            jugadores.pop(str(player_id), None)
        conn.close()
        print(f"[-] Jugador #{player_id} desconectado ({addr[0]})")


def iniciar_servidor():
    global siguiente_id
    httpd = iniciar_monitor_http()

    servidor_tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor_tcp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor_tcp.bind((HOST, PUERTO_JUEGO))
    servidor_tcp.listen(10)
    servidor_tcp.settimeout(1.0)

    print("==============================================")
    print("  UNIVERSE BROS ONLINE — SERVIDOR ACTIVO")
    print(f"  IP LAN (para otras PCs): {IP_LOCAL}")
    print(f"  Puerto del Juego (TCP) : {PUERTO_JUEGO}")
    print(f"  Monitor Web en Vivo    : http://127.0.0.1:{PUERTO_MONITOR}/monitor")
    print("  Presiona Ctrl + C para detener el servidor.")
    print("==============================================")

    try:
        while True:
            try:
                conn, addr = servidor_tcp.accept()
            except socket.timeout:
                continue

            with lock:
                pid = siguiente_id
                siguiente_id += 1

            hilo = threading.Thread(target=manejar_cliente, args=(conn, addr, pid), daemon=True)
            hilo.start()
    except KeyboardInterrupt:
        print("\n[!] Deteniendo servidor...")
    finally:
        servidor_tcp.close()
        httpd.shutdown()
        print("[OK] Servidor apagado.")


if __name__ == "__main__":
    iniciar_servidor()