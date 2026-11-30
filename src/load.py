import os
from pathlib import Path
import pandas as pd
import psycopg2
from dotenv import load_dotenv
from typing import cast

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_CSV = BASE_DIR / "data" / "processed" / "indicadores_limpios.csv"
SCHEMA_SQL = BASE_DIR / "sql" / "schema.sql"

CATALOGO_INDICADORES = [
    ("FEDFUNDS", "Tasa de interes de referencia de la Fed", "Mensual", "Porcentaje"),
    ("DGS10", "Rendimiento del Bono del Tesoro a 10 anos", "Diaria", "Porcentaje"),
    ("CPIAUCSL", "Indice de Precios al Consumidor (IPC)", "Mensual", "Indice"),
    ("UNRATE", "Tasa de desempleo en EE.UU.", "Mensual", "Porcentaje"),
]

NOMBRES_MES = {
    1: "Enero",
    2: "Febrero",
    3: "Marzo",
    4: "Abril",
    5: "Mayo",
    6: "Junio",
    7: "Julio",
    8: "Agosto",
    9: "Septiembre",
    10: "Octubre",
    11: "Noviembre",
    12: "Diciembre",
}


def obtener_conexion():
    return psycopg2.connect(
        host="localhost",
        port=5432,
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
    )


def ejecutar_schema(cursor) -> None:
    sql_script = SCHEMA_SQL.read_text(encoding="utf-8")
    cursor.execute(sql_script)


def cargar_dim_indicador(cursor) -> dict[str, int]:
    query = """
        INSERT INTO dim_indicador (codigo_fred, nombre, frecuencia, unidad_medida)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (codigo_fred) DO UPDATE SET
            nombre = EXCLUDED.nombre,
            frecuencia = EXCLUDED.frecuencia,
            unidad_medida = EXCLUDED.unidad_medida;
    """
    for item in CATALOGO_INDICADORES:
        cursor.execute(query, item)

    cursor.execute("SELECT codigo_fred, indicador_id FROM dim_indicador;")
    filas = cursor.fetchall()

    mapa_ids = {}
    for codigo, ind_id in filas:
        mapa_ids[codigo] = ind_id
    return mapa_ids


def cargar_dim_tiempo(cursor, fechas: pd.Series) -> None:
    fechas_unicas = pd.to_datetime(fechas.dropna()).unique()
    query = """
        INSERT INTO dim_tiempo (fecha_id, fecha, anio, mes, nombre_mes, trimestre)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (fecha_id) DO NOTHING;
    """
    for item in fechas_unicas:
        ts = pd.Timestamp(item)
        fecha_obj = ts.date()
        fecha_id = int(ts.strftime("%Y%m%d"))
        anio = int(ts.year)
        mes = int(ts.month)
        nombre_mes = NOMBRES_MES[mes]
        trimestre = int(ts.quarter)
        cursor.execute(query, (fecha_id, fecha_obj, anio, mes, nombre_mes, trimestre))


def limpiar_numero(val):
    if pd.isna(val):
        return None
    return float(val)


def cargar_fact_indicadores(cursor, df: pd.DataFrame, mapa_indicadores: dict[str, int]) -> int:
    query = """
        INSERT INTO fact_indicadores (
            fecha_id,
            indicador_id,
            valor_crudo,
            valor_limpio,
            variacion_mensual_pct,
            variacion_interanual_pct,
            media_movil_30d
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (fecha_id, indicador_id) DO UPDATE SET
            valor_crudo = EXCLUDED.valor_crudo,
            valor_limpio = EXCLUDED.valor_limpio,
            variacion_mensual_pct = EXCLUDED.variacion_mensual_pct,
            variacion_interanual_pct = EXCLUDED.variacion_interanual_pct,
            media_movil_30d = EXCLUDED.media_movil_30d;
    """
    insertados = 0
    for _, fila in df.iterrows():
        ts = pd.to_datetime(fila["fecha"])
        fecha_id = int(str(ts.strftime("%Y%m%d")))
        indicador_id = mapa_indicadores.get(fila["serie_id"])
        if indicador_id is None:
            continue

        valores = (
            fecha_id,
            indicador_id,
            limpiar_numero(fila.get("valor")),
            limpiar_numero(fila.get("valor_limpio")),
            limpiar_numero(fila.get("variacion_mensual_pct")),
            limpiar_numero(fila.get("variacion_interanual_pct")),
            limpiar_numero(fila.get("media_movil_30d")),
        )
        cursor.execute(query, valores)
        insertados += 1

    return insertados


def main() -> None:
    if not PROCESSED_CSV.exists():
        raise FileNotFoundError(f"No existe {PROCESSED_CSV}. Ejecuta primero transform.py")

    df = cast(pd.DataFrame, pd.read_csv(PROCESSED_CSV))
    conn = obtener_conexion()
    try:
        with conn.cursor() as cursor:
            ejecutar_schema(cursor)
            mapa_indicadores = cargar_dim_indicador(cursor)
            cargar_dim_tiempo(cursor, df["fecha"])
            total = cargar_fact_indicadores(cursor, df, mapa_indicadores)
        conn.commit()
        print(f"Carga en PostgreSQL completada. Registros procesados en fact_indicadores: {total}")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()