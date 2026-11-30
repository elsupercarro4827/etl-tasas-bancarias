CREATE TABLE IF NOT EXISTS dim_tiempo (
    fecha_id INTEGER PRIMARY KEY,
    fecha DATE NOT NULL UNIQUE,
    anio SMALLINT NOT NULL,
    mes SMALLINT NOT NULL,
    nombre_mes VARCHAR(15) NOT NULL,
    trimestre SMALLINT NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_indicador (
    indicador_id SERIAL PRIMARY KEY,
    codigo_fred VARCHAR(20) NOT NULL UNIQUE,
    nombre VARCHAR(120) NOT NULL,
    frecuencia VARCHAR(20) NOT NULL,
    unidad_medida VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS fact_indicadores (
    hecho_id BIGSERIAL PRIMARY KEY,
    fecha_id INTEGER NOT NULL REFERENCES dim_tiempo(fecha_id),
    indicador_id INTEGER NOT NULL REFERENCES dim_indicador(indicador_id),
    valor_crudo NUMERIC(18, 6),
    valor_limpio NUMERIC(18, 6),
    variacion_mensual_pct NUMERIC(18, 6),
    variacion_interanual_pct NUMERIC(18, 6),
    media_movil_30d NUMERIC(18, 6),
    CONSTRAINT uq_fact_fecha_indicador UNIQUE (fecha_id, indicador_id)
);