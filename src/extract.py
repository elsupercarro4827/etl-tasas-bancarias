import os
from io import StringIO
import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("FRED_API_KEY")

serie_id = "FEDFUNDS"
url = "https://fred.stlouisfed.org/graph/fredgraph.csv"
params = {
    "id": serie_id,
    "api_key": api_key,
    "cosd": "2021-01-01",  # Fecha inicial
}

response = requests.get(url, params=params, timeout=30)
response.raise_for_status()

df = pd.read_csv(StringIO(response.text))
print(df.head(10))
print("\nTipos de datos:\n", df.dtypes)