"""
ingest.py
---------
Lê o CSV de leituras IoT e insere os dados no PostgreSQL via SQLAlchemy.
Executa também a criação das views SQL necessárias para o dashboard.
"""

import os
import pandas as pd
from sqlalchemy import create_engine, text

# ─── Configuração da conexão ──────────────────────────────────────────────────
DB_USER     = os.getenv("DB_USER",     "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "iot_senha")
DB_HOST     = os.getenv("DB_HOST",     "localhost")
DB_PORT     = os.getenv("DB_PORT",     "5432")
DB_NAME     = os.getenv("DB_NAME",     "iotdb")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# ─── Caminho do CSV ───────────────────────────────────────────────────────────
CSV_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "IOT-temp.csv")


def get_engine():
    return create_engine(DATABASE_URL)


def criar_tabela(engine):
    """Cria a tabela principal se não existir."""
    ddl = """
    CREATE TABLE IF NOT EXISTS temperature_readings (
        id          SERIAL PRIMARY KEY,
        device_id   VARCHAR(100),
        room_id     VARCHAR(100),
        noted_date  TIMESTAMP,
        temperature NUMERIC(6, 2),
        out_in      VARCHAR(10)          -- 'In' ou 'Out'
    );
    """
    with engine.connect() as conn:
        conn.execute(text(ddl))
        conn.commit()
    print("✅ Tabela temperature_readings verificada/criada.")


def carregar_csv(engine):
    """Lê o CSV, faz limpeza básica e insere no banco."""
    print(f"📂 Lendo arquivo: {CSV_PATH}")
    df = pd.read_csv(CSV_PATH)

    # Normalizar nomes de colunas (o dataset do Kaggle pode variar)
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    # O dataset tem: id, room_id/id, noted_date, temp, out/in
    # Mapeamos para os nomes do nosso schema
    rename_map = {}
    for col in df.columns:
        if "noted" in col:
            rename_map[col] = "noted_date"
        elif col in ("temp", "temperature"):
            rename_map[col] = "temperature"
        elif "out" in col or col == "out/in":
            rename_map[col] = "out_in"
        elif "room" in col:
            rename_map[col] = "room_id"
        elif col == "id":
            rename_map[col] = "device_id"

    df = df.rename(columns=rename_map)

    # Converter data
    df["noted_date"] = pd.to_datetime(df["noted_date"], dayfirst=True, errors="coerce")

    # Remover linhas com temperatura nula
    df = df.dropna(subset=["temperature"])

    # Selecionar apenas colunas relevantes
    cols = [c for c in ["device_id", "room_id", "noted_date", "temperature", "out_in"] if c in df.columns]
    df = df[cols]

    print(f"📊 Registros a inserir: {len(df):,}")
    df.to_sql("temperature_readings", engine, if_exists="append", index=False, chunksize=500)
    print("✅ Dados inseridos com sucesso!")


def criar_views(engine):
    """Cria as 3 views SQL no banco de dados."""
    views = {
        "avg_temp_por_dispositivo": """
            CREATE OR REPLACE VIEW avg_temp_por_dispositivo AS
            SELECT
                device_id,
                out_in,
                ROUND(AVG(temperature)::NUMERIC, 2) AS avg_temp,
                COUNT(*)                             AS total_leituras
            FROM temperature_readings
            GROUP BY device_id, out_in
            ORDER BY avg_temp DESC;
        """,
        "leituras_por_hora": """
            CREATE OR REPLACE VIEW leituras_por_hora AS
            SELECT
                EXTRACT(HOUR FROM noted_date)::INT AS hora,
                COUNT(*)                           AS contagem,
                ROUND(AVG(temperature)::NUMERIC, 2) AS avg_temp
            FROM temperature_readings
            WHERE noted_date IS NOT NULL
            GROUP BY hora
            ORDER BY hora;
        """,
        "temp_max_min_por_dia": """
            CREATE OR REPLACE VIEW temp_max_min_por_dia AS
            SELECT
                noted_date::DATE          AS data,
                ROUND(MAX(temperature)::NUMERIC, 2) AS temp_max,
                ROUND(MIN(temperature)::NUMERIC, 2) AS temp_min,
                ROUND(AVG(temperature)::NUMERIC, 2) AS temp_media
            FROM temperature_readings
            WHERE noted_date IS NOT NULL
            GROUP BY noted_date::DATE
            ORDER BY data;
        """,
    }

    with engine.connect() as conn:
        for nome, ddl in views.items():
            conn.execute(text(ddl))
            conn.commit()
            print(f"✅ View '{nome}' criada/atualizada.")


def main():
    print("🚀 Iniciando pipeline de ingestão IoT\n")
    engine = get_engine()
    criar_tabela(engine)
    carregar_csv(engine)
    criar_views(engine)
    print("\n🎉 Pipeline concluído! Execute: streamlit run src/dashboard.py")


if __name__ == "__main__":
    main()
