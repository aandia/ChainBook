# ChainBook v0.1 (esqueleto)

**Contabilidad personal de Bitcoin (offline, local, privada).**

## Cómo ejecutar
1) Instala Python 3.10+
2) Instala dependencias:
   ```
   pip install -r requirements.txt
   ```
3) Edita/pon tus operaciones en `data/trades.csv` (puedes pegar export de KuCoin y renombrar columnas si hace falta).
4) (Opcional) Si usaste USDT, rellena `data/rates.csv` con `USDT_EUR` por día.
5) Ejecuta:
   ```
   python chainbook.py
   ```
6) Se abrirá un servidor local en `http://127.0.0.1:5000` con un resumen mínimo.
7) Los resultados se guardan en `outputs/`:
   - `realized_gains.csv`
   - `open_lots.csv`
   - `holdings_summary.txt`

> Este es un esqueleto funcional. El siguiente paso es añadir visualizaciones y exportación a PDF.
