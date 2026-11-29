"""Respalda show running-config y show ip route de los 5 routers en backups/."""
import os
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoAuthenticationException, NetmikoTimeoutException

BASE = Path(__file__).resolve().parent.parent
load_dotenv(BASE / ".env")
SSH_USER = os.getenv("SSH_USER")
SSH_PASS = os.getenv("SSH_PASS")
BACKUPS = BASE / "backups"

ROUTERS = [
    {"hostname": "RTR-CORE-HUARAZ",  "ip": "192.168.1.1"},
    {"hostname": "RTR-SUC-CARAZ",    "ip": "192.168.1.2"},
    {"hostname": "RTR-SUC-CARHUAZ",  "ip": "192.168.1.3"},
    {"hostname": "RTR-SUC-YUNGAY",   "ip": "192.168.1.4"},
    {"hostname": "RTR-SUC-CHIMBOTE", "ip": "192.168.1.5"},
]


def main():
    BACKUPS.mkdir(exist_ok=True)
    fecha = date.today().strftime("%Y-%m-%d")
    generados = 0
    for r in ROUTERS:
        print(f"[+] Respaldando {r['hostname']} ({r['ip']})...")
        dispositivo = {
            "device_type": "cisco_ios",
            "host": r["ip"],
            "username": SSH_USER,
            "password": SSH_PASS,
            "conn_timeout": 15,
        }
        try:
            with ConnectHandler(**dispositivo) as conn:
                running = conn.send_command("show running-config")
                rutas = conn.send_command("show ip route")
            (BACKUPS / f"running_{r['hostname']}_{fecha}.txt").write_text(running)
            (BACKUPS / f"rutas_{r['hostname']}_{fecha}.txt").write_text(rutas)
            generados += 2
            print(f"[OK] 2 archivos guardados para {r['hostname']}.")
        except NetmikoTimeoutException:
            print(f"[ERROR] {r['hostname']} inalcanzable (timeout).")
        except NetmikoAuthenticationException:
            print(f"[ERROR] {r['hostname']}: fallo de autenticacion.")
        except Exception as e:
            print(f"[ERROR] {r['hostname']}: {e}")
    print(f"\nArchivos de respaldo generados: {generados}/10")


if __name__ == "__main__":
    main()
