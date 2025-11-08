import pandas as pd
from collections import deque

def convert_to_eur(row, rates_df):
    quote = (row.get("quote") or "").upper()
    total_quote = row["qty"] * row["price"]
    fee = row.get("fee", 0.0) or 0.0
    fee_asset = (row.get("fee_asset") or "").upper()
    day = str(pd.to_datetime(row["timestamp"]).date())
    usdt_rate = 1.0
    if rates_df is not None and not rates_df.empty:
        r = rates_df.loc[rates_df["date"]==day]
        if not r.empty:
            usdt_rate = float(r.iloc[0]["USDT_EUR"])
    if quote == "EUR":
        proceeds = total_quote
        fee_eur = fee if fee_asset=="EUR" else (fee*usdt_rate if fee_asset=="USDT" else 0.0)
        return proceeds, fee_eur
    elif quote == "USDT":
        proceeds = total_quote * usdt_rate
        fee_eur = fee*usdt_rate if fee_asset=="USDT" else (fee if fee_asset=="EUR" else 0.0)
        return proceeds, fee_eur
    else:
        # unknown -> treat as EUR
        proceeds = total_quote
        fee_eur = fee if fee_asset=="EUR" else 0.0
        return proceeds, fee_eur

def compute_fifo(trades_df: pd.DataFrame, rates_csv: str=None):
    rates_df = None
    if rates_csv:
        try:
            rates_df = pd.read_csv(rates_csv)
            rates_df["date"] = pd.to_datetime(rates_df["date"]).dt.strftime("%Y-%m-%d")
            rates_df["USDT_EUR"] = pd.to_numeric(rates_df["USDT_EUR"], errors="coerce").fillna(1.0)
        except Exception:
            rates_df = None

    # Filter BTC base
    df = trades_df[trades_df["base"].str.upper()=="BTC"].copy()
    lots = deque()
    realized_rows = []
    for _, row in df.iterrows():
        side = row["side"]
        if side == "BUY":
            proceeds_eur, fee_eur = convert_to_eur(row, rates_df)
            cost_eur = proceeds_eur + fee_eur
            qty = row["qty"]
            # if fee in BTC, reduce qty
            if (row.get("fee_asset") or "").upper()=="BTC":
                qty = max(qty - (row.get("fee") or 0.0), 0.0)
            lots.append({"qty":qty, "cost_eur":cost_eur, "unit": cost_eur/qty if qty else 0.0, "ts":row["timestamp"], "src":"BUY"})
        elif side == "SELL":
            proceeds_eur, fee_eur = convert_to_eur(row, rates_df)
            proceeds_eur = proceeds_eur - fee_eur
            qty_to_sell = row["qty"]
            cost_alloc = 0.0
            while qty_to_sell > 1e-12 and lots:
                lot = lots[0]
                take = min(qty_to_sell, lot["qty"])
                cost_alloc += lot["unit"] * take
                lot["qty"] -= take
                lot["cost_eur"] -= lot["unit"] * take
                qty_to_sell -= take
                if lot["qty"] <= 1e-12:
                    lots.popleft()
            realized = proceeds_eur - cost_alloc
            realized_rows.append({
                "timestamp": pd.to_datetime(row["timestamp"]).strftime("%Y-%m-%d %H:%M:%S"),
                "qty_sold_btc": round(row["qty"],8),
                "proceeds_eur": round(proceeds_eur,2),
                "cost_alloc_eur": round(cost_alloc,2),
                "realized_pnl_eur": round(realized,2),
                "txid": row.get("txid",""),
                "exchange": row.get("exchange",""),
                "note": row.get("note","")
            })
        elif side == "DEPOSIT":
            lots.append({"qty":row["qty"], "cost_eur":0.0, "unit":0.0, "ts":row["timestamp"], "src":"DEPOSIT"})
        elif side in ("WITHDRAW","TRANSFER"):
            # reduce position, if fee in BTC include in reduction
            qty_out = row["qty"]
            if (row.get("fee_asset") or "").upper()=="BTC":
                qty_out += (row.get("fee") or 0.0)
            while qty_out > 1e-12 and lots:
                lot = lots[0]
                take = min(qty_out, lot["qty"])
                lot["qty"] -= take
                lot["cost_eur"] -= lot["unit"] * take
                qty_out -= take
                if lot["qty"] <= 1e-12:
                    lots.popleft()
        else:
            continue

    # Open lots
    open_lots = []
    for lot in list(lots):
        if lot["qty"] > 1e-12:
            open_lots.append({
                "open_ts": pd.to_datetime(lot["ts"]).strftime("%Y-%m-%d %H:%M:%S"),
                "qty_btc": round(lot["qty"],8),
                "cost_eur": round(lot["cost_eur"],2),
                "unit_cost_eur": round((lot["cost_eur"]/lot["qty"]) if lot["qty"] else 0.0,2),
                "source": lot["src"]
            })

    realized_df = pd.DataFrame(realized_rows)
    open_df = pd.DataFrame(open_lots)

    summary = {
        "realized_pnl_total_eur": float(realized_df["realized_pnl_eur"].sum()) if not realized_df.empty else 0.0,
        "open_qty_btc": float(open_df["qty_btc"].sum()) if not open_df.empty else 0.0,
        "open_cost_total_eur": float(open_df["cost_eur"].sum()) if not open_df.empty else 0.0,
        "avg_unit_cost_eur": float((open_df["cost_eur"].sum()/open_df["qty_btc"].sum()) if (not open_df.empty and open_df["qty_btc"].sum()>0) else 0.0)
    }
    return realized_df, open_df, summary
