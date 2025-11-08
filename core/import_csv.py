import pandas as pd
from .utils import parse_timestamp, normalize_side, ensure_columns

STANDARD_COLS = [
    "timestamp","side","base","quote","qty","price","fee","fee_asset","txid","exchange","note"
]

def load_trades(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    # Try to map common KuCoin/Binance field names to our standard
    rename_map = {
        "Time":"timestamp","time":"timestamp","Date":"timestamp",
        "Side":"side","Operation":"side",
        "Base":"base","baseCurrency":"base","Coin":"base",
        "Quote":"quote","quoteCurrency":"quote",
        "qty_base":"qty","Amount":"qty","Size":"qty","Quantity":"qty",
        "price_quote_per_base":"price","Price":"price",
        "Fee":"fee","fee_amount":"fee",
        "Fee Currency":"fee_asset","fee_asset":"fee_asset",
        "Order ID":"txid","TxId":"txid","TxID":"txid",
        "Exchange":"exchange","Platform":"exchange",
        "Note":"note","Comment":"note"
    }
    for k,v in list(rename_map.items()):
        if k in df.columns and v not in df.columns:
            df = df.rename(columns={k:v})
    df = ensure_columns(df, STANDARD_COLS)
    # Clean / normalize
    df["timestamp"] = df["timestamp"].apply(parse_timestamp)
    df["side"] = df["side"].apply(normalize_side)
    df["base"] = df["base"].astype(str).str.upper()
    df["quote"] = df["quote"].astype(str).str.upper()
    # numeric
    for c in ["qty","price","fee"]:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0.0)
    df = df.sort_values("timestamp").reset_index(drop=True)
    return df[STANDARD_COLS]
