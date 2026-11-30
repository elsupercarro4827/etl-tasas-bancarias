from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def limpiar_serie(ruta_csv: Path) -> pd.DataFrame:
    df = pd.read_csv(ruta_csv)

    df["fecha"] = pd.to_datetime(df["date"], errors="coerce")
    df["valor"] = pd.to_numeric(df["value"], errors="coerce")

    df = df.dropna(subset=["fecha"])
    df = df.sort_values("fecha").reset_index(drop=True)

    df["valor_limpio"] = df["valor"].ffill()

    df["variacion_mensual_pct"] = df["valor_limpio"].pct_change() * 100
    df["variacion_interanual_pct"] = df["valor_limpio"].pct_change(periods=12) * 100
    df["media_movil_30d"] = df["valor_limpio"].rolling(window=30, min_periods=1).mean()

    df["variacion_mensual_pct"] = df["variacion_mensual_pct"].replace([np.inf, -np.inf], np.nan)
    df["variacion_interanual_pct"] = df["variacion_interanual_pct"].replace([np.inf, -np.inf], np.nan)

    columnas_finales = [
        "fecha",
        "serie_id",
        "valor",
        "valor_limpio",
        "variacion_mensual_pct",
        "variacion_interanual_pct",
        "media_movil_30d",
    ]
    return df[columnas_finales]


def main() -> None:
    archivos_raw = sorted(RAW_DIR.glob("*.csv"))
    if not archivos_raw:
        raise FileNotFoundError(f"No se encontraron archivos CSV en {RAW_DIR}. Ejecuta primero extract.py")

    # dataframes_limpios = [limpiar_serie(ruta) for ruta in archivos_raw]

    dataframes_limpios = []
    for ruta in archivos_raw:
        df_transformado = limpiar_serie(ruta)
        dataframes_limpios.append(df_transformado)

    df_consolidado = pd.concat(dataframes_limpios, ignore_index=True)
    df_consolidado = df_consolidado.sort_values(["serie_id", "fecha"]).reset_index(drop=True)

    salida_csv = PROCESSED_DIR / "indicadores_limpios.csv"
    df_consolidado.to_csv(salida_csv, index=False)
    print(f"Transformación completada. Guardado en {salida_csv} ({len(df_consolidado)} filas)")


if __name__ == "__main__":
    main()