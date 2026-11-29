"""Envia datos/inventario_regional.json por POST con Bearer Token (desde .env)."""
import json
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent.parent
load_dotenv(BASE / ".env")
API_URL = os.getenv("API_URL")
API_TOKEN = os.getenv("API_TOKEN")
JSON_PATH = BASE / "datos" / "inventario_regional.json"


def main():
    if not API_URL or not API_TOKEN:
        print("[ERROR] Faltan API_URL o API_TOKEN en .env")
        sys.exit(1)
    try:
        datos = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print("[ERROR] Ejecuta primero 04_etl_inventario.py")
        sys.exit(1)

    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json",
    }
    try:
        resp = requests.post(API_URL, json=datos, headers=headers, timeout=15)
    except requests.RequestException as e:
        print(f"[ERROR] Fallo la peticion: {e}")
        sys.exit(1)

    print(f"Codigo HTTP: {resp.status_code}")
    print(json.dumps(resp.json().get("json", {}), indent=2, ensure_ascii=False)[:500], "...")


if __name__ == "__main__":
    main()
