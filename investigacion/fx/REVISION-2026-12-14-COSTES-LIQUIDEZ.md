# Revisión 2026-12-14 — auditoría de costes y microestructura FX

## Resultado ejecutivo

- Estado de estrategias aprobadas: **0/2**. El informe plurianual del 17-11-2026 sigue mostrando 12 hipótesis M5 sin esperanza positiva estable y 96 políticas de salida sin superar simultáneamente los umbrales.
- Se ha reproducido por inspección del código un defecto real: `cost_multiplier` multiplicaba slippage y comisión, pero no el spread BID/ASK.
- Se corrigió el simulador en esta rama de investigación y se sustituyó una prueba vacía por una prueba de regresión con una señal forzada. La prueba comprueba que duplicar el spread empeora el PnL del mismo trade, manteniendo las señales congeladas.
- No se ejecutó el conjunto pytest ni backtests con históricos en este entorno. No se afirma que la corrección haya pasado CI ni que exista edge.
- No se ha tocado main ni la rama del PR original; no se enviaron órdenes.

## Hallazgo reproducible

En la versión previa de `src/tradinglab/fx/research2.py`, el array `spread` se cargaba sin multiplicador, aunque el código multiplicaba por `cost_multiplier` el slippage de 0,15 pips por lado y la comisión equivalente de 0,25 pips. Por tanto, el escenario llamado «costes dobles» no duplicaba el spread.

La corrección en esta rama aplica el multiplicador al spread completo usado en entrada, salida, evaluación intrabar de stop/objetivo y gaps. La selección de señales no cambia entre escenarios; la comparación es de ejecución, no de una nueva regla de trading.

La prueba nueva usa datos sintéticos estables y una señal forzada únicamente para verificar el mecanismo de costes. No constituye evidencia de rentabilidad.

## Investigación nueva: resiliencia de liquidez y coste de impacto condicionado por hora

No se propone todavía una estrategia operable. La línea distinta que merece una investigación de datos es medir si el coste de ejecución y el impacto de flujo varían por franja horaria y estado de liquidez, en vez de asumir un spread constante o que el flujo tiene la misma capacidad predictiva todo el día.

### Evidencia académica

1. Federal Reserve, *Order Flow and Exchange Rate Dynamics in Electronic Brokerage System Data* (2005): la asociación entre flujo y retornos EUR/USD varía intradía; la sensibilidad estimada es menor durante las horas de mayor actividad. La evidencia es de microestructura interdealer histórica, no una señal minorista directamente transferible.
   https://www.federalreserve.gov/econres/ifdp/order-flow-and-exchange-rate-dynamics-in-electronic-brokerage-system-data.htm

2. Huang, O’Neill, Ranaldo y Yu, FCA Occasional Paper 63 (2023; página actualizada 2026): HFT y bancos dealers cumplen papeles distintos; la liquidez HFT es menos sensible a shocks amplios de volatilidad, mientras la liquidez dealer resiste mejor antes de anuncios macro discretos. No demuestra una estrategia spot retail rentable.
   https://www.fca.org.uk/publications/occasional-papers/op-63-hfts-dealer-banks-liquidity-fx-trading

3. Daníelsson y Payne, *Liquidity determination in an order driven market* (2012): la oferta y demanda de liquidez responden a la actividad y volatilidad; los spreads y profundidad se deterioran cuando aumenta la actividad y la volatilidad.
   https://www.riskresearch.org/papers/DanielssonPayne2012/

4. Frömmel, Han y Van Gysegem, *News, Liquidity Dynamics and Intraday Jumps*: en su mercado HUF/EUR, los saltos se asocian más con demanda concentrada de inmediatez que con una caída previa anormal de liquidez; después del salto cambia la colocación de órdenes. Es un mercado y muestra distintos, así que sirve como mecanismo a contrastar, no como prueba EUR/USD.
   https://wps-feb.ugent.be/Papers/wp_13_848.pdf

### Contraste Reddit

- Un backtest EUR/USD M15 publicado el 30-11-2026 informa PF 0,97 después de fricción estimada de 1,2 pips, con 142 operaciones en 60 días. Es anecdótico y su muestra es corta, pero ilustra que los costes pueden borrar una señal bruta.
  https://www.reddit.com/r/Forex/comments/1y98nns/honest_eurusd_m15_liquidity_sweep_back_test_in/
- Discusión sobre la diferencia entre ejecuciones midpoint y precios realmente negociables BID/ASK; útil como advertencia de modelado, no como evidencia de edge.
  https://www.reddit.com/r/algotrading/comments/1tnl249/the_single_biggest_gap_between_my_backtests_and/
- Discusión sobre spreads variables y su muestreo en el momento de señal.
  https://www.reddit.com/r/algotrading/comments/1keqcaq/

## Protocolo antes de cualquier hipótesis operativa

1. Reunir ticks BID y ASK sincronizados, no inferir fills de OHLC midpoint. Mantener el proveedor y zona horaria identificados.
2. Estimar por separado spread, slippage y comisión; publicar coste por trade en pips y R. Probar costes normales y el doble de cada componente.
3. Medir primero descriptivamente el impacto/retorno posterior por hora, percentil de spread y volatilidad, con bins fijados en entrenamiento.
4. Si aparece una relación económica estable, congelar una sola regla y su horizonte (máximo 120 minutos) antes de consultar el período OOS.
5. Contrastar con señal invertida, entradas aleatorias emparejadas por hora y régimen, y walk-forward. No convertir la segmentación descriptiva en filtros optimizados sobre validación.
6. Requerir dos estrategias distintas, cada una con al menos 200 trades OOS, esperanza neta >= +0,10R, PF >= 1,20, consistencia interanual y supervivencia a costes dobles.

## Limitaciones y decisión

El repositorio contiene M5 OHLC y spread histórico agregado según el informe. No contiene en esta revisión un histórico de transacciones interdealer con lado agresor, profundidad de libro ni cotizaciones institucionales tick a tick sincronizadas. Por ello, no se puede estimar el impacto de flujo ni validar una regla de resiliencia de libro con rigor usando solamente esas velas.

**Decisión: 0/2 aprobadas.** La corrección del coste es una reparación del instrumento de medición, no un resultado de estrategia. No se han ejecutado órdenes, no se ha habilitado dinero real, no se ha modificado main y no se ha fusionado ninguna rama.
