import argparse, os, pandas as pd
from sqlalchemy import create_engine, text

DDL_DIM_USER = """
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[dim_user]') AND type in (N'U'))
BEGIN
    CREATE TABLE dbo.dim_user (
        user_id INT PRIMARY KEY,
        country NVARCHAR(8)
    );
END
"""
DDL_FACT_EVENTS = """
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[fact_events]') AND type in (N'U'))
BEGIN
    CREATE TABLE dbo.fact_events (
        ts DATETIMEOFFSET NOT NULL,
        user_id INT NOT NULL,
        event NVARCHAR(32),
        amount FLOAT,
        CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES dbo.dim_user(user_id)
    );
END
"""

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--parquet", required=True, help="path to parquet (fact_events)")
    args = p.parse_args()

    conn = os.getenv("AZURE_SQL_CONNECTION_STRING")
    if not conn:
        raise SystemExit("AZURE_SQL_CONNECTION_STRING not set")

    engine = create_engine(conn, fast_executemany=True)

    # Ensure tables exist
    with engine.begin() as cxn:
        cxn.execute(text(DDL_DIM_USER))
        cxn.execute(text(DDL_FACT_EVENTS))

    # Load dim and fact parquet files from same folder
    pf = os.path.abspath(args.parquet)
    folder = os.path.dirname(pf)
    dim_user_path = os.path.join(folder, "dim_user.parquet")
    fact_path = os.path.join(folder, "fact_events.parquet")

    dim_df = pd.read_parquet(dim_user_path)
    fact_df = pd.read_parquet(fact_path)

    # Upsert dim_user (simple delete/insert for demo)
    with engine.begin() as cxn:
        cxn.execute(text("TRUNCATE TABLE dbo.dim_user"))
        dim_df.to_sql("dim_user", con=cxn.connection, schema="dbo", if_exists="append", index=False)
        cxn.execute(text("TRUNCATE TABLE dbo.fact_events"))
        fact_df.to_sql("fact_events", con=cxn.connection, schema="dbo", if_exists="append", index=False)

    print("Loaded dim_user and fact_events into Azure SQL.")

if __name__ == "__main__":
    main()
