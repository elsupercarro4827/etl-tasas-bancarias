from pathlib import Path
import sys

# Asegura que Python encuentre los módulos dentro de src/ al ejecutar el script
SRC_DIR: Path = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from extract import main as run_extract
from transform import main as run_transform
from load import main as run_load


def run_pipeline() -> None:
    # Ejecuta el pipeline ETL en orden estricto: Extract -> Transform -> Load.
    print("[1/3] Extrayendo datos desde FRED...")
    run_extract()

    print("[2/3] Transformando y limpiando datos...")
    run_transform()

    print("[3/3] Cargando datos en PostgreSQL...")
    run_load()

    print("Tubería completada con éxito.")

if __name__ == "__main__":
    run_pipeline()