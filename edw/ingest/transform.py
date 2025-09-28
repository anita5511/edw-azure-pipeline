import argparse, os, sys, json, pandas as pd
from pathlib import Path

def read_jsonl(path):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line: 
                continue
            rows.append(json.loads(line))
    return pd.DataFrame(rows)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--in", dest="inp", required=True, help="input JSONL path")
    p.add_argument("--out", dest="outp", required=True, help="output Parquet path")
    args = p.parse_args()

    df = read_jsonl(args.inp)
    df["ts"] = pd.to_datetime(df["ts"], utc=True)
    # simple star-ish split
    dim_user = df[["user_id","country"]].drop_duplicates().reset_index(drop=True)
    fact = df[["ts","user_id","event","amount"]].copy()

    outp = Path(args.outp)
    outp.parent.mkdir(parents=True, exist_ok=True)

    # write a single parquet with raw, and separate dim/fact
    df.to_parquet(outp, index=False)
    fact.to_parquet(outp.parent / "fact_events.parquet", index=False)
    dim_user.to_parquet(outp.parent / "dim_user.parquet", index=False)

    print(f"Wrote: {outp}")
    print(f"Wrote: {outp.parent / 'fact_events.parquet'}")
    print(f"Wrote: {outp.parent / 'dim_user.parquet'}")

if __name__ == "__main__":
    main()
