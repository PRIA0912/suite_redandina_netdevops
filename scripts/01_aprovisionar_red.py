"""Aprovisiona Loopback10/20/30 y OSPF (proceso 1, area 0) en los 5 routers."""
import os
from pathlib import Path

from dotenv import load_dotenv
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoAuthenticationException, NetmikoTimeoutException

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
SSH_USER = os.getenv("SSH_USER")
SSH_PASS = os.getenv("SSH_PASS")

ROUTERS = [
    {"hostname": "RTR-CORE-HUARAZ",  "ip": "192.168.1.1", "sede": "Huaraz",   "n": 1},
    {"hostname": "RTR-SUC-CARAZ",    "ip": "192.168.1.2", "sede": "Caraz",    "n": 2},
    {"hostname": "RTR-SUC-CARHUAZ",  "ip": "192.168.1.3", "sede": "Carhuaz",  "n": 3},
    {"hostname": "RTR-SUC-YUNGAY",   "ip": "192.168.1.4", "sede": "Yungay",   "n": 4},
    {"hostname": "RTR-SUC-CHIMBOTE", "ip": "192.168.1.5", "sede": "Chimbote", "n": 5},
]

LOOPBACKS = [
    {"id": 10, "servicio": "Gestion"},
    {"id": 20, "servicio": "Clientes"},
    {"id": 30, "servicio": "Servicios"},
]


def construir_comandos(router):
    n = router["n"]
    cmds = []
    redes_ospf = []
    for lo in LOOPBACKS:
        ip = f"10.{n}.{lo['id']}.1"
        cmds += [
            f"interface Loopback{lo['id']}",
            f"description {lo['servicio']} - Sede {router['sede']}",
            f"ip address {ip} 255.255.255.255",
            "no shutdown",
            "exit",
        ]
        redes_ospf.append(f"network {ip} 0.0.0.0 area 0")
    cmds += [
        "router ospf 1",
        "network 192.168.1.0 0.0.0.255 area 0",
        *redes_ospf,
        "exit",
    ]
    return cmds


def main():
    for r in ROUTERS:
        print(f"\n[+] Configurando {r['hostname']} ({r['ip']})...")
        dispositivo = {
            "device_type": "cisco_ios",
            "host": r["ip"],
            "username": SSH_USER,
            "password": SSH_PASS,
            "conn_timeout": 15,
        }
        try:
            with ConnectHandler(**dispositivo) as conn:
                conn.send_config_set(construir_comandos(r))
                conn.save_config()
            print(f"[OK] {r['hostname']} configurado (3 Loopbacks + OSPF).")
        except NetmikoTimeoutException:
            print(f"[ERROR] {r['hostname']} ({r['ip']}) inalcanzable (timeout).")
        except NetmikoAuthenticationException:
            print(f"[ERROR] {r['hostname']}: fallo de autenticacion.")
        except Exception as e:
            print(f"[ERROR] {r['hostname']}: {e}")


if __name__ == "__main__":
    main()
