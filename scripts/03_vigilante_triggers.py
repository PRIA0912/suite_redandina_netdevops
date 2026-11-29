"""Vigilante NOC: autoreparacion de interfaces + alerta de vecindad OSPF."""
import os
import re
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoAuthenticationException, NetmikoTimeoutException

BASE = Path(__file__).resolve().parent.parent
load_dotenv(BASE / ".env")
SSH_USER = os.getenv("SSH_USER")
SSH_PASS = os.getenv("SSH_PASS")
LOG_FILE = BASE / "logs" / "auditoria_noc.log"

RONDAS = 3
INTERVALO = 15
VECINOS_ESPERADOS = 4
INTERFACES_VIGILADAS = ("FastEthernet0/1", "Loopback10", "Loopback20", "Loopback30")

ROUTERS = [
    {"hostname": "RTR-CORE-HUARAZ",  "ip": "192.168.1.1"},
    {"hostname": "RTR-SUC-CARAZ",    "ip": "192.168.1.2"},
    {"hostname": "RTR-SUC-CARHUAZ",  "ip": "192.168.1.3"},
    {"hostname": "RTR-SUC-YUNGAY",   "ip": "192.168.1.4"},
    {"hostname": "RTR-SUC-CHIMBOTE", "ip": "192.168.1.5"},
]

# Interfaz  IP  OK?  Method  Status(1-2 palabras)  Protocol
PATRON_INTF = re.compile(
    r"^(\S+)\s+\S+\s+\w+\s+\w+\s+(administratively down|up|down)\s+(up|down)\s*$"
)


def registrar(mensaje):
    """Imprime y guarda en la bitacora con marca de tiempo YYYY-MM-DD HH:MM:SS."""
    linea = f"{datetime.now():%Y-%m-%d %H:%M:%S} | {mensaje}"
    print(linea)
    LOG_FILE.parent.mkdir(exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(linea + "\n")


def conectar(r):
    return ConnectHandler(
        device_type="cisco_ios", host=r["ip"], username=SSH_USER,
        password=SSH_PASS, conn_timeout=10, auth_timeout=10,
    )


def trigger_interfaces(conn, r):
    """Trigger 1: levanta interfaces down / administratively down."""
    salida = conn.send_command("show ip interface brief")
    for linea in salida.splitlines():
        m = PATRON_INTF.match(linea.strip())
        if not m:
            continue
        nombre, estado, protocolo = m.groups()
        if nombre not in INTERFACES_VIGILADAS:
            continue
        if estado != "up" or protocolo != "up":
            registrar(f"REPARACION | {r['hostname']} | {nombre} en estado "
                      f"'{estado}/{protocolo}' -> ejecutando no shutdown")
            conn.send_config_set([f"interface {nombre}", "no shutdown"])
            registrar(f"REPARACION | {r['hostname']} | {nombre} - comando no shutdown aplicado")


def trigger_ospf(conn, r):
    """Trigger 2: el CORE debe tener 4 vecinos OSPF activos."""
    salida = conn.send_command("show ip ospf neighbor")
    vecinos = [l for l in salida.splitlines()
               if re.match(r"^\d+\.\d+\.\d+\.\d+\s", l.strip())
               and ("FULL" in l or "2WAY" in l)]
    n = len(vecinos)
    if n < VECINOS_ESPERADOS:
        registrar(f"ALERTA CRITICA OSPF | {r['hostname']} solo tiene {n} vecino(s) "
                 f"activo(s) (esperados: {VECINOS_ESPERADOS})")
    else:
        print(f"    OSPF OK: {n} vecinos activos en {r['hostname']}")


def auditar(r):
    try:
        with conectar(r) as conn:
            print(f"  [+] {r['hostname']} alcanzable")
            trigger_interfaces(conn, r)
            if r["hostname"] == "RTR-CORE-HUARAZ":
                trigger_ospf(conn, r)
        return True
    except NetmikoTimeoutException:
        registrar(f"CAIDA | {r['hostname']} ({r['ip']}) inalcanzable por SSH (timeout)")
    except NetmikoAuthenticationException:
        registrar(f"CAIDA | {r['hostname']} ({r['ip']}) fallo de autenticacion SSH")
    except Exception as e:
        registrar(f"CAIDA | {r['hostname']} ({r['ip']}) error: {e}")
    return False


def main():
    registrar("INICIO | Vigilante NOC iniciado")
    for ronda in range(1, RONDAS + 1):
        print(f"\n===== RONDA {ronda}/{RONDAS} =====")
        for r in ROUTERS:
            auditar(r)
        if ronda < RONDAS:
            time.sleep(INTERVALO)
    registrar("FIN | Vigilante NOC finalizado")


if __name__ == "__main__":
    main()
