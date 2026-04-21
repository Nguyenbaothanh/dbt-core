from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

# ====== CẤU HÌNH ======
PROJECT_ROOT = Path(__file__).resolve().parents[1]
CSV_FILE = PROJECT_ROOT / "data" / "raw" / "chi_tiet_lenh_cap_phat_202604161553.csv"

POSTGRES_USER = "postgres"
POSTGRES_PASSWORD = "123456"
POSTGRES_HOST = "localhost"
POSTGRES_PORT = "5432"
POSTGRES_DB = "dbt_lab"

TARGET_SCHEMA = "raw"
TARGET_TABLE = "chi_tiet_lenh_cap_phat"

# nếu file CSV dùng dấu ; thì đổi thành ";"
CSV_SEPARATOR = ","

# nếu lỗi font, thử "utf-8-sig" hoặc "cp1258"
CSV_ENCODING = "utf-8"


def main() -> None:
    if not CSV_FILE.exists():
        raise FileNotFoundError(f"Không tìm thấy file CSV: {CSV_FILE}")

    print(f"Đang đọc file: {CSV_FILE}")

    df = pd.read_csv(
        CSV_FILE,
        sep=CSV_SEPARATOR,
        encoding=CSV_ENCODING,
    )

    print(f"Số dòng đọc được: {len(df)}")
    print("Tên cột:")
    print(df.columns.tolist())
    print("5 dòng đầu:")
    print(df.head())

    engine = create_engine(
        f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
    )

    with engine.begin() as conn:
        conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {TARGET_SCHEMA}"))

        # replace = xóa bảng cũ và tạo lại
        # append = thêm dữ liệu vào bảng hiện có
        df.to_sql(
            TARGET_TABLE,
            con=conn,
            schema=TARGET_SCHEMA,
            if_exists="replace",
            index=False,
            method="multi",
            chunksize=1000,
        )

    print(f"Đã load thành công vào {TARGET_SCHEMA}.{TARGET_TABLE}")


if __name__ == "__main__":
    main()