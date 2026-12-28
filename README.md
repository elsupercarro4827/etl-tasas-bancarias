# Monitor de indicadores macroeconómicos (FRED)

Pipeline ETL en **Python**, **Docker + PostgreSQL** y **Power BI** para extraer, limpiar, modelar y visualizar indicadores macroeconómicos de la Reserva Federal de EE. UU. (FRED).

![Vista previa del tablero en Power BI](dashboard/vista_previa_tablero_1.png)

## Indicadores incluidos

| Código FRED | ¿Qué mide? | Unidad típica |
| :--- | :--- | :--- |
| `FEDFUNDS` | Tasa efectiva de fondos federales | Porcentaje (`%`) |
| `DGS10` | Rendimiento del bono del Tesoro a 10 años | Porcentaje (`%`) |
| `CPIAUCSL` | Índice de Precios al Consumidor (IPC urbano) | Índice de puntos |
| `UNRATE` | Tasa de desempleo | Porcentaje (`%`) |

## Arquitectura y modelo de datos

El flujo se ejecuta de forma secuencial desde `src/pipeline.py`:

1. **Extracción (`src/extract.py`):** Descarga las series desde la API de FRED y guarda los archivos originales en `data/raw/`.
2. **Transformación (`src/transform.py`):** Limpia valores y genera un valor_limpio aplicando relleno hacia adelante (ffill) para completar huecos vacíos con el último dato válido anterior. Luego calcula las variaciones porcentuales (pct_change() * 100 mensual e interanual a 12 periodos) y una media móvil de 30 registros (media_movil_30d), guardando el resultado en `data/processed/indicadores_limpios.csv`.
3. **Carga (`src/load.py`):** Carga los datos en un esquema en estrella en PostgreSQL (`sql/schema.sql`) compuesto por:
   * `dim_tiempo`
   * `dim_indicador`
   * `fact_indicadores`

![Arquitectura del pipeline ETL](dashboard/arquitectura_etl.png)

4. **Visualización (`dashboard/`):** Tablero interactivo en Power BI (`monitor_macroeconomico.pbix`) con segmentadores por indicador y año, tarjetas KPI, gráfico de tendencia vs. media móvil, variación interanual por año y tabla de detalle histórico.

## Estructura del repositorio

```text
etl-tasas-bancarias/
├── dashboard/
│   ├── arquitectura_etl.png
│   └── indicadores_fred.pbix
│   └── vista_previa_tablero_1.png
│   └── vista_previa_tablero_2.png
├── data/
│   ├── processed/
│   │   └── indicadores_limpios.csv
│   └── raw/
│   │   └── cpiaucsl.csv
│   │   └── dgs10.csv
│   │   └── fedfunds.csv
│   │   └── unrate.csv
├── sql/
│   └── schema.sql
├── src/
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   └── pipeline.py
├── .env
├── .gitignore
├── docker-compose.yml
├── README.md
└── requirements.txt
```

## Cómo ejecutarlo

1. **Clonar el repositorio y entrar a la carpeta**
   ```bash
   git clone <url-de-tu-repositorio>
   cd etl-tasas-bancarias
   ```

2. **Crear y activar entorno virtual e instalar dependencias**
   ```bash
   python -m venv .venv
   
   # En Windows (PowerShell):
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. **Configurar variables de entorno**  
Copia el `.env` generado por bash y completa tu `FRED_API_KEY` yendo a la página oficial de FRED (`https://fred.stlouisfed.org/docs/api/api_key.html`) para registrarse y obtenerla y las credenciales de PostgreSQL.

4. **Levantar PostgreSQL con Docker**
   ```bash
   docker compose up -d
   ```

5. **Ejecutar el pipeline completo en orden**
   ```bash
   python src/pipeline.py
   ```

## Notas técnicas y decisiones de diseño
* Hay **valores vacíos al inicio de la serie** en la tabla histórica, ya que el primer registro carece de variación mensual y el primer año carece de variación interanual (`12` periodos) porque no existe historial previo suficiente dentro del tramo cargado para calcular el rezago (`pct_change`).
* Como los **porcentajes ya vienen multiplicados** por `100` desde Python y cada indicador tiene su propia unidad (`%` o índice), en Power BI se filtra por indicador para no promediar magnitudes distintas y se indica `(%)` en las etiquetas correspondientes.
* El archivo `.env` se mantiene excluido en `.gitignore` para no exponer claves ni credenciales.