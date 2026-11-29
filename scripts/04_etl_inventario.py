"""ETL: XML -> JSON. Valida que cada router tenga 3 loopbacks."""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
XML_PATH = BASE / "datos" / "inventario_regional.xml"
JSON_PATH = BASE / "datos" / "inventario_regional.json"
LOOPBACKS_REQUERIDAS = 3


def main():
    try:
        raiz = ET.parse(XML_PATH).getroot()
    except (FileNotFoundError, ET.ParseError) as e:
        print(f"[ERROR] No se pudo leer el XML: {e}")
        sys.exit(1)

    routers = []
    for nodo in raiz.findall("router"):
        hostname = nodo.findtext("hostname", "").strip()
        total = int(nodo.findtext("total_loopbacks", "0"))
        if total != LOOPBACKS_REQUERIDAS:
            print(f"[ERROR] {hostname}: tiene {total} loopbacks, se requieren {LOOPBACKS_REQUERIDAS}")
            sys.exit(1)
        routers.append({
            "hostname": hostname,
            "ip_gestion": nodo.findtext("ip_gestion", "").strip(),
            "sede": nodo.findtext("sede", "").strip(),
            "modelo": nodo.findtext("modelo", "").strip(),
            "total_loopbacks": total,
        })

    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump({"inventario": routers}, f, indent=4, ensure_ascii=False)
    print(f"[OK] {len(routers)} routers validados -> {JSON_PATH}")


if __name__ == "__main__":
    main()
