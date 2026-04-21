import os
from pathlib import Path
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = PROJECT_ROOT / ".env"

print(f"Loading .env from: {ENV_PATH}")
print(f"Exists: {ENV_PATH.exists()}")

if not ENV_PATH.exists():
    raise RuntimeError(f".env file not found: {ENV_PATH}")

load_dotenv(dotenv_path=ENV_PATH, override=True)

SQLSERVER_USER = os.getenv("SQLSERVER_USER")
SQLSERVER_PASSWORD = os.getenv("SQLSERVER_PASSWORD")
SQLSERVER_HOST = os.getenv("SQLSERVER_HOST")
SQLSERVER_PORT = os.getenv("SQLSERVER_PORT")
SQLSERVER_DB = os.getenv("SQLSERVER_DB")

POSTGRES_USER = os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
POSTGRES_HOST = os.getenv("POSTGRES_HOST")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_DB = os.getenv("POSTGRES_DB")

print("SQLSERVER_HOST =", repr(SQLSERVER_HOST))
print("SQLSERVER_PORT =", repr(SQLSERVER_PORT))
print("SQLSERVER_DB   =", repr(SQLSERVER_DB))
print("SQLSERVER_USER =", repr(SQLSERVER_USER))

missing = [k for k, v in {
    "SQLSERVER_USER": SQLSERVER_USER,
    "SQLSERVER_PASSWORD": SQLSERVER_PASSWORD,
    "SQLSERVER_HOST": SQLSERVER_HOST,
    "SQLSERVER_PORT": SQLSERVER_PORT,
    "SQLSERVER_DB": SQLSERVER_DB,
    "POSTGRES_USER": POSTGRES_USER,
    "POSTGRES_PASSWORD": POSTGRES_PASSWORD,
    "POSTGRES_HOST": POSTGRES_HOST,
    "POSTGRES_DB": POSTGRES_DB,
}.items() if not v]

if missing:
    raise RuntimeError(f"Missing required environment variables: {', '.join(missing)}")

TARGET_SCHEMA = "raw"
TARGET_TABLE = "ContractDimension"

SOURCE_QUERY = """
SELECT *
FROM dbo.ContractDimension
"""

def main():
    sqlserver_params = quote_plus(
        f"DRIVER={{ODBC Driver 18 for SQL Server}};"
        f"SERVER={SQLSERVER_HOST},{SQLSERVER_PORT};"
        f"DATABASE={SQLSERVER_DB};"
        f"UID={SQLSERVER_USER};"
        f"PWD={SQLSERVER_PASSWORD};"
        f"TrustServerCertificate=yes;"
    )

    sqlserver_engine = create_engine(
        f"mssql+pyodbc:///?odbc_connect={sqlserver_params}"
    )

    postgres_engine = create_engine(
        f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}"
        f"@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
    )

    print("Đang đọc dữ liệu từ SQL Server...")
    df = pd.read_sql(SOURCE_QUERY, sqlserver_engine)
    print(f"Đọc được {len(df)} dòng")

    with postgres_engine.begin() as conn:
        conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {TARGET_SCHEMA}"))
        df.to_sql(
            TARGET_TABLE,
            con=conn,
            schema=TARGET_SCHEMA,
            if_exists="replace",
            index=False,
            method="multi",
            chunksize=1000
        )

    print(f"Loaded {len(df)} rows into {TARGET_SCHEMA}.{TARGET_TABLE}")

if __name__ == "__main__":
    main()