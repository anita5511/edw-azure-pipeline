from datetime import datetime, timedelta
import os
from airflow import DAG
from airflow.operators.python import PythonOperator
import subprocess
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

RAW = BASE_DIR / "data" / "raw_logs" / "sample.jsonl"
PARQUET = BASE_DIR / "data" / "sample.parquet"

def run_transform():
    cmd = ["python","-m","edw.ingest.transform","--in", str(RAW), "--out", str(PARQUET)]
    subprocess.check_call(cmd)

def run_upload():
    container = os.getenv("AZURE_BLOB_CONTAINER","edw")
    blob_path = os.getenv("AZURE_BLOB_PATH","parquet/sample.parquet")
    cmd = ["python","-m","edw.ingest.upload_to_blob","--file", str(PARQUET), "--container", container, "--blob-path", blob_path]
    subprocess.check_call(cmd)

def run_load_sql():
    cmd = ["python","-m","edw.ingest.load_to_azure_sql","--parquet", str(PARQUET)]
    subprocess.check_call(cmd)

default_args = {
    "owner": "anita",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="edw_azure_pipeline",
    default_args=default_args,
    start_date=datetime(2025, 9, 1),
    schedule_interval="@daily",
    catchup=False,
    tags=["edw","azure","parquet"],
) as dag:

    t_transform = PythonOperator(task_id="transform_to_parquet", python_callable=run_transform)
    t_upload = PythonOperator(task_id="upload_to_blob", python_callable=run_upload)
    t_load = PythonOperator(task_id="load_to_azure_sql", python_callable=run_load_sql)

    t_transform >> t_upload >> t_load
