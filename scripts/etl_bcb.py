import requests
import pandas as pd
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

DB_USER = os.getenv("PG_USER")
DB_PASS = os.getenv("PG_PASSWORD")
DB_HOST = os.getenv("PG_HOST")
DB_PORT = os.getenv("PG_PORT")
DB_NAME = os.getenv("PG_DB")
# -------------------- 1) EXTRAIR (API BCB) --------------------
SERIE_ID = 11
SERIE_NOME = "Selic"
FONTE = "BCB SGS"

data_inicial = "01/01/2016"
data_final   = "31/12/2025"

url = (
    f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{SERIE_ID}/dados"
    f"?formato=json&dataInicial={data_inicial}&dataFinal={data_final}"
)

resp = requests.get(url, timeout=30)
print("Status API:", resp.status_code)
resp.raise_for_status()

data = resp.json()
df = pd.DataFrame(data)

# -------------------- 2) TRANSFORMAR (Pandas) --------------------
df["data"] = pd.to_datetime(df["data"], format="%d/%m/%Y").dt.date
df["valor"] = pd.to_numeric(df["valor"].str.replace(",", ".", regex=False), errors="coerce")

print("Linhas:", len(df))
print(df.head(3))

# -------------------- 3) CONECTAR (PostgreSQL) --------------------
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus

USER = "postgres"
PASSWORD = quote_plus("76A[Yk->oXr~j6;@")   # ← troque pela sua senha
HOST = "127.0.0.1"                        # força conexão TCP
PORT = "5432"
DB = "mlb_market"

engine = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}",
    connect_args={"host": "127.0.0.1"}
)
# TESTE DE CONEXÃO 
with engine.connect() as conn:
    print("✅ Conectou no PostgreSQL!")


# -------------------- 4) LOAD (UPSERT no SQL) --------------------
with engine.begin() as conn:
    
    conn.execute(
        text("""
            INSERT INTO dim_series (series_id, series_name, source)
            VALUES (:series_id, :series_name, :source)
            ON CONFLICT (series_id)
            DO UPDATE SET
                series_name = EXCLUDED.series_name,
                source = EXCLUDED.source;
        """),
        {"series_id": SERIE_ID, "series_name": SERIE_NOME, "source": FONTE}
    )

   
    upsert_sql = text("""
        INSERT INTO fact_series_value (series_id, ref_date, value)
        VALUES (:series_id, :ref_date, :value)
        ON CONFLICT (series_id, ref_date)
        DO UPDATE SET
            value = EXCLUDED.value;
    """)

    payload = [
        {"series_id": SERIE_ID, "ref_date": d, "value": v}
        for d, v in zip(df["data"], df["valor"])
    ]

    conn.execute(upsert_sql, payload)

print("✅ Dados gravados no PostgreSQL com UPSERT!")


