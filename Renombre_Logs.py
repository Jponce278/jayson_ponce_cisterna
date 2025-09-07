from pathlib import Path
import re
import os

# === CONFIGURACIÓN ===
RUTA_LOGS   = Path(r"C:\Users\dell\Desktop\IACC\Procesos Informaticos\Semana 3\Logs") 
BASE_NOMBRE = "Jayson_Ponce"  
RECURSIVO   = True           

PATRON_FINAL = re.compile(rf"^{re.escape(BASE_NOMBRE)}_(\d+)\.log$", re.IGNORECASE)

def recolectar_logs(carpeta: Path, recursivo: bool) -> list[Path]:
    if not carpeta.exists() or not carpeta.is_dir():
        raise SystemExit(f"[ERROR] La ruta no existe o no es carpeta: {carpeta}")
    it = carpeta.rglob("*.log") if recursivo else carpeta.glob("*.log")
    archivos = [p for p in it if p.is_file()]
    return sorted(archivos, key=lambda p: str(p).lower())

def ya_formateado(p: Path) -> bool:
    return PATRON_FINAL.match(p.name) is not None

def numero_inicial(archivos: list[Path]) -> int:
    max_n = 0
    for p in archivos:
        m = PATRON_FINAL.match(p.name)
        if m:
            try:
                n = int(m.group(1))
                if n > max_n:
                    max_n = n
            except ValueError:
                pass
    return max_n + 1

def main():
    todos = recolectar_logs(RUTA_LOGS, RECURSIVO)
    if not todos:
        print("[INFO] No se encontraron archivos .log en la ruta indicada.")
        return

    candidatos = [p for p in todos if not ya_formateado(p)]
    if not candidatos:
        print("[INFO] Todos los .log ya están con el formato final. Nada que hacer.")
        return

    print(f"[INFO] Carpeta base: {RUTA_LOGS}")
    print(f"[INFO] Encontrados {len(todos)} .log, candidatos a renombrar: {len(candidatos)}")
    for c in candidatos:
        print(f"  - Candidato: {c}")

    n = numero_inicial(todos)

    print("\n[RENOMBRANDO ARCHIVOS]")
    for src in candidatos:
        dst = src.parent / f"{BASE_NOMBRE}_{n}.log"

        while dst.exists():
            n += 1
            dst = src.parent / f"{BASE_NOMBRE}_{n}.log"

        try:
            os.chmod(src, 0o666)  
            src.rename(dst)
            print(f"[OK] {src.name}  ->  {dst.name}")
        except PermissionError:
            print(f"[ADVERTENCIA] Permiso denegado al renombrar: {src}")
        except FileNotFoundError:
            print(f"[ADVERTENCIA] El archivo desapareció durante el proceso: {src}")
        except OSError as e:
            print(f"[ERROR] No se pudo renombrar {src.name}: {e}")

        n += 1

    print("\n[FIN] Proceso completado.")

if __name__ == "__main__":
    main()
