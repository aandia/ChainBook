import os
import pandas as pd
from core.import_csv import load_trades
from core.fifo_engine import compute_fifo
from ui.dashboard import start_dashboard

BASE = os.path.dirname(os.path.abspath(__file__))

def main():
    trades_csv = os.path.join(BASE, "data", "trades.csv")
    rates_csv = os.path.join(BASE, "data", "rates.csv")
    if not os.path.exists(trades_csv):
        raise SystemExit(f"No se encontró {trades_csv}. Pon tus operaciones ahí.")
    df = load_trades(trades_csv)
    realized_df, open_df, summary = compute_fifo(df, rates_csv)

    out_dir = os.path.join(BASE, "outputs")
    os.makedirs(out_dir, exist_ok=True)
    realized_df.to_csv(os.path.join(out_dir, "realized_gains.csv"), index=False)
    open_df.to_csv(os.path.join(out_dir, "open_lots.csv"), index=False)
    with open(os.path.join(out_dir, "holdings_summary.txt"), "w", encoding="utf-8") as f:
        f.write(f"Total realized PnL (EUR): {summary['realized_pnl_total_eur']:.2f}\n")
        f.write(f"Open BTC qty: {summary['open_qty_btc']:.8f}\n")
        f.write(f"Open BTC total cost (EUR): {summary['open_cost_total_eur']:.2f}\n")
        f.write(f"Average unit cost (EUR/BTC): {summary['avg_unit_cost_eur']:.2f}\n")

    # Lanza dashboard mínimo
    start_dashboard((realized_df, open_df, summary))

if __name__ == "__main__":
    main()
