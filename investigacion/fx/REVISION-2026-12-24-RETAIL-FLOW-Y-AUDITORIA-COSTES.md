# Revisión EUR/USD — 24-12-2026
## Auditoría de costes y descarte de retail order flow para horizonte <=120 min

Base: `feature/agente-c-forex-eurusd-demo-20261117`.
Rama de investigación independiente. Sin órdenes, sin dinero real y sin cambios en main/PR #71.

## 1. Auditoría del intento de corrección de costes

Se inspeccionó la rama `research/fx-execution-costs-verified-20261223`, commit `4a64b6f5906489913638d91da8c4b149e520310f`, junto con su diff respecto a la rama del PR.

Hallazgo: la corrección NO es completa. En `src/tradinglab/fx/research2.py`, entrada usa `spread[start]*cost_multiplier/2`, salida por gap usa `spread[k]*cost_multiplier/2` y la comprobación intrabar usa `spread[k]*cost_multiplier*PIP/2`; sin embargo, la salida temporal `k == start+24` conserva `spread[k]/2` sin multiplicar. Por ello, el test `test_cost_multiplier_doubles_spread_and_preserves_trade_identity`, que fuerza una salida temporal, espera un incremento de 1.05 pips pero el código visible solo incorpora 0.80 pips (0.25 entrada + 0.30 slippage + 0.25 comisión). El test debe fallar. No se debe declarar corregido el motor ni usar resultados 2x hasta arreglar esta rama temporal y ejecutar pytest.

La elegibilidad continúa basada en spread original; esto es deseable para comparar escenarios con el mismo conjunto de señales, pero debe documentarse explícitamente.

## 2. Investigación nueva: inversión del flujo agregado minorista

Kaourma, Milidonis, Nishiotis y Panayides (Journal of International Financial Markets, Institutions & Money, 2025, 101, 102146; DOI 10.1016/j.intfin.2025.102146) estudian posiciones agregadas minoristas EUR/USD minuto a minuto. Definen order flow como cambio neto de posiciones largas menos cortas y prueban cruces de medias del flujo: 3h contra diaria, 4h contra diaria y 6h contra diaria. Las señales se ejecutan en dirección contraria al flujo minorista. Informan retornos predictivos OOS para horizontes de 4–20 horas, sin incluir costes de transacción; los autores aclaran que el objetivo no era proponer una estrategia optimizada para implementación.

Fuente pública: https://econpapers.repec.org/article/eeeintfin/v_3a101_3ay_3a2025_3ai_3ac_3as1042443125000368.htm
Versión de trabajo / PDF: https://papers.ssrn.com/sol3/Delivery.cfm?abstractid=3796753

### Decisión de elegibilidad

DESCARTADA para este mandato. El menor holding period informado es 4 horas, superior al máximo de 120 minutos. Reducir arbitrariamente el horizonte a 30/60/120 minutos sería una hipótesis nueva no respaldada por el resultado publicado, requeriría datos agregados propietarios minuto a minuto y no podría validarse con OHLC M5. No se adapta el paper para forzar su inclusión.

## 3. Contraste de mercado y comunidad

La discusión de Reddit sobre order flow EUR/USD recuerda que spot FX es OTC y que los datos de un broker no representan el mercado completo; CME 6E ofrece un libro centralizado, pero no es idéntico al spot. Fuente: https://www.reddit.com/r/Daytrading/comments/1ucdifb/orderflow_on_eurusd/

Otra discusión reciente sobre backtesting sistemático de FX informa que scalping, mean reversion y trend-following se degradaron al incorporar spreads y validación temporal. Es anecdótico, no evidencia académica: https://www.reddit.com/r/Daytrading/comments/1tyje9z/tested_10_systematic_fx_strategies_with_proper/

## 4. Estado experimental

- No se ejecutó backtest nuevo: no existe en el repositorio la serie de posiciones minoristas agregadas necesaria.
- No se ejecutó pytest en esta revisión; el test añadido en la rama del 23-12 parece incompatible con el código por la salida temporal sin spread multiplicado.
- No hay resultados OOS, PF, esperanza neta ni consistencia anual nuevos.
- No se ha tocado el código de ejecución ni se ha modificado la rama del PR.
- Estado de aceptación: 0/2.

## 5. Próximo paso técnico

Corregir la salida temporal para usar el spread multiplicado, reforzar el test para comprobar por separado entrada, salida temporal, gap, stop y target; ejecutar pytest/CI y solo después regenerar escenarios 1x/2x sobre BID/ASK histórico. Para nuevas hipótesis, exigir de antemano que el mecanismo pueda generar al menos 200 observaciones fuera de muestra con holding <=120 minutos y datos realmente accesibles.
