import os
from pathlib import Path
import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("FRED_API_KEY")

SERIES = {
    "FEDFUNDS": "Tasa de interes de referencia de la Fed",
    "DGS10": "Rendimiento del Bono del Tesoro a 10 anos",
    "CPIAUCSL": "Indice de Precios al Consumidor (IPC / Inflacion)",
    "UNRATE": "Tasa de desempleo en EE.UU.",
}

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)
API_URL = "https://api.stlouisfed.org/fred/series/observations"


def descargar_serie(serie_id: str, fecha_inicio: str = "2021-01-01") -> pd.DataFrame:
    if not API_KEY:
        raise ValueError("Falta FRED_API_KEY en el archivo .env")

    params = {
        "series_id": serie_id,
        "api_key": API_KEY,
        "observation_start": fecha_inicio,
        "file_type": "json",
    }

    response = requests.get(API_URL, params=params, timeout=30)
    response.raise_for_status()

    payload = response.json()
    observaciones = payload.get("observations", [])

    df = pd.DataFrame(observaciones)
    df = df[["date", "value"]]
    df["serie_id"] = serie_id
    return df


def main() -> None:
    for codigo, descripcion in SERIES.items():
        print(f"Descargando {codigo} ({descripcion})...")
        df_serie = descargar_serie(codigo)
        ruta_archivo = RAW_DIR / f"{codigo.lower()}.csv"
        df_serie.to_csv(ruta_archivo, index=False)
        print(f"Guardado en {ruta_archivo} ({len(df_serie)} filas)")


if __name__ == "__main__":
    main()