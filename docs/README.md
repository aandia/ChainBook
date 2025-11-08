# ChainBook v0.1 

**Contabilidad personal de Bitcoin (offline, local, privada).**

## Cómo ejecutar
1  Edita/pon tus operaciones en `data/trades.csv` 
2
   ```
   python chainbook.py
   ```
6) Se abrirá un servidor local en `http://127.0.0.1:5000` 
7) Los resultados se guardan en `outputs/`:
   - `realized_gains.csv`
   - `open_lots.csv`
   - `holdings_summary.txt`

 El siguiente paso es añadir visualizaciones y exportación a PDF.
