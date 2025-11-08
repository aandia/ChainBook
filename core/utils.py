import pandas as pd
from datetime import datetime

def parse_timestamp(ts):
    try:
        return pd.to_datetime(ts, utc=False)
    except Exception:
        # attempt common format
        return pd.to_datetime(ts, format="%Y-%m-%d %H:%M:%S", utc=False, errors="coerce")

def normalize_side(s):
    s = (s or "").strip().upper()
    mapping = {
        "BUY":"BUY","SELL":"SELL",
        "DEPOSIT":"DEPOSIT","WITHDRAW":"WITHDRAW","TRANSFER":"TRANSFER"
    }
    return mapping.get(s, s)

def ensure_columns(df, cols):
    for c in cols:
        if c not in df.columns:
            df[c] = None
    return df
