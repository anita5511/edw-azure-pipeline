# Enterprise Data Warehouse Pipeline (Azure)

A minimal, production-lean scaffold for an **EDW pipeline**:
- **Extract** application logs (JSONL) → **Transform** to columnar **Parquet** → **Load** to **Azure Blob Storage** and **Azure SQL** (star schema).
- Orchestrated via **Apache Airflow** (PythonOperator).

## Quick Start (local demo)
1) Create & activate a virtual env, then install deps:
```bash
python -m venv .venv && . .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
2) Run the transform locally (no Azure needed):
```bash
python -m edw.ingest.transform --in data/raw_logs/sample.jsonl --out data/sample.parquet
```
3) (Optional) Upload to Azure Blob:
```bash
python -m edw.ingest.upload_to_blob --file data/sample.parquet --container edw --blob-path parquet/sample.parquet
```
4) (Optional) Load to Azure SQL (creates simple dim/fact tables):
```bash
python -m edw.ingest.load_to_azure_sql --parquet data/sample.parquet
```

## Airflow
- DAG: `dags/edw_pipeline_dag.py`
- For a quick local run, install Apache Airflow in the same env (see requirements). Set env vars in a `.env` or export in your shell per **config/sample_config.yaml**.

## Configuration
See `config/sample_config.yaml`. You can set environment variables instead of editing the file.

## Repo Naming
Suggested: `edw-azure-pipeline`. After pushing to GitHub, use that link on your resume.

## Security
Do **not** commit credentials. Use env vars or a secret store.
