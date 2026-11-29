# Suite Red-Andina Telecom - Automatización NetDevOps

Suite de scripts Python (Netmiko, requests) para aprovisionar, respaldar,
vigilar y reportar la red troncal regional de Áncash (5 routers Cisco IOS en GNS3).

## Topología

Un switch Ethernet en GNS3 une los 5 routers (FastEthernet0/1), el contenedor
Linux de automatización (eth0) y un nodo NAT para salida a Internet.

| Dispositivo         | IP gestión      | Loopback10    | Loopback20    | Loopback30    |
|---------------------|-----------------|---------------|---------------|---------------|
| RTR-CORE-HUARAZ     | 192.168.1.1/24  | 10.1.10.1/32  | 10.1.20.1/32  | 10.1.30.1/32  |
| RTR-SUC-CARAZ       | 192.168.1.2/24  | 10.2.10.1/32  | 10.2.20.1/32  | 10.2.30.1/32  |
| RTR-SUC-CARHUAZ     | 192.168.1.3/24  | 10.3.10.1/32  | 10.3.20.1/32  | 10.3.30.1/32  |
| RTR-SUC-YUNGAY      | 192.168.1.4/24  | 10.4.10.1/32  | 10.4.20.1/32  | 10.4.30.1/32  |
| RTR-SUC-CHIMBOTE    | 192.168.1.5/24  | 10.5.10.1/32  | 10.5.20.1/32  | 10.5.30.1/32  |
| Nodo-Automatizacion | 192.168.1.100/24| -             | -             | -             |

## Preparación

```bash
pip install netmiko requests python-dotenv
cp .env.example .env     # y completar los valores reales (nunca subir .env)
```

## Ejecución (desde la raíz del proyecto)

| Script | Qué hace | Comando |
|--------|----------|---------|
| 01_aprovisionar_red.py | Crea Loopback10/20/30 y configura OSPF 1 área 0 en los 5 routers | `python3 scripts/01_aprovisionar_red.py` |
| 02_backup_masivo.py | Guarda running-config y show ip route de cada router en `backups/` | `python3 scripts/02_backup_masivo.py` |
| 03_vigilante_triggers.py | 3 rondas (15 s): autoreparación de interfaces + alerta vecinos OSPF; log en `logs/auditoria_noc.log` | `python3 scripts/03_vigilante_triggers.py` |
| 04_etl_inventario.py | Valida y convierte `datos/inventario_regional.xml` a `datos/inventario_regional.json` | `python3 scripts/04_etl_inventario.py` |
| 05_enviar_reporte_api.py | Envía el JSON por POST con Bearer Token a `API_URL` | `python3 scripts/05_enviar_reporte_api.py` |

## Seguridad (OWASP)

Las credenciales y el token viven solo en `.env`, que está en `.gitignore`.
`.env.example` documenta los nombres de las variables sin valores.
