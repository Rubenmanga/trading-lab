# 2026-12-10 — Auditoría de costes y nueva hipótesis CME 6E → EUR/USD

Estado: investigación sin backtest; 0/2 estrategias aprobadas. Solo paper/research. Ninguna orden.

## 1. Auditoría directa del código de la rama del PR #71

Archivos revisados:
- `src/tradinglab/fx/research2.py`, blob `163c6dcdf6de1121e6a4ff23853e5ccaba24a06e`.
- `tests/test_fx_research2.py`, blob `af26dc8e0765e09e121795976c5a0eb80acb7c85`.
- `investigacion/fx/INFORME-2026-11-17-6-ANOS.md`, blob `c622a9197d84437e7adbd72323438450f1ea4a62`.

**Defecto confirmado:** `simulate(..., cost_multiplier=2)` no duplica el spread. El código utiliza `spread[k]/2` sin multiplicar en entrada, evaluación de stop/objetivo y salida temporal. El multiplicador solo escala el slippage fijo (0,15 pip por lado) y la comisión (0,25 pip). Por tanto, la prueba etiquetada `test_cost_sensitivity_always_no_better` no comprueba sensibilidad de rentabilidad: únicamente comprueba que las claves existen y que no se produce una excepción. No es una prueba de coste doble.

Consecuencia: cualquier afirmación previa de robustez a costes dobles producida por este motor sería inválida. El informe histórico describe BID/ASK M5 aproximado y costes, pero no convierte este multiplicador defectuoso en una prueba de estrés válida. Además, OHLC M5 no permite reconstruir el orden intrabar de ejecuciones ni ticks reales.

**No he corregido el motor ni he alterado los resultados anteriores.** Esta rama contiene una auditoría separada, no un parche de ejecución.

## 2. Nueva hipótesis: flujo agresor de futuros CME 6E como señal externa

No repite las 12 señales univariantes M5, ni las pruebas de salida. La variable explicativa sería el flujo de operaciones ejecutadas en el futuro Euro FX de CME (6E), no el volumen tick de Dukascopy ni un supuesto volumen spot consolidado.

Motivación y límites de la evidencia:
- Berger et al., Federal Reserve IFDP 830 (2005/2006), documentan relación entre order flow interdealer y retornos EUR/USD a 1 y 5 minutos, con menor asociación en horizontes largos: https://www.federalreserve.gov/econres/ifdp/order-flow-and-exchange-rate-dynamics-in-electronic-brokerage-system-data.htm
- Ito y Hashimoto, NBER WP 12682 (2006), encuentran poder predictivo de deal/order flow en ventanas cortas, pero no evidencia comparable a 15–30 minutos: https://www.nber.org/papers/w12682
- Breedon y Ranaldo (2013) documentan patrones intradía de retornos y flujo, ligados a horarios locales: https://doi.org/10.1111/jmcb.12032
- Ranaldo y Santucci de Magistris (2022) muestran que la liquidez y el impacto de precio varían con costes, estrés e incertidumbre: https://doi.org/10.1016/j.jfineco.2022.09.004

La evidencia académica usa datos institucionales/interdealer. No demuestra que el flujo público de CME 6E prediga una ejecución spot minorista rentable. La transferencia de señal entre mercados es precisamente lo que debe falsarse.

### Regla candidata congelada (propuesta, no validada)

1. Fuente de señal: transacciones históricas CME 6E con timestamp, precio, cantidad y lado agresor fiable (exchange aggressor flag si el proveedor lo ofrece; no inferirlo a partir de barras). Si no hay lado agresor verificable, no se ejecuta esta hipótesis.
2. Agregar ventanas consecutivas de 1 minuto. Calcular `delta = volumen comprador agresor - volumen vendedor agresor` y `imbalance = delta / volumen total` en los últimos 5 minutos.
3. Normalizar el delta de 5 minutos mediante mediana y MAD de ventanas no solapadas de la misma franja horaria durante las 20 sesiones completas anteriores. No incluir la ventana actual en el estimador.
4. Señal larga si z robusta del delta >= +2, retorno mid 6E de los últimos 5 minutos > 0 y retorno spot EUR/USD de los últimos 5 minutos no es positivo (posible retraso relativo). Señal corta simétrica. Si falta una de las series o hay timestamp con antigüedad >1 segundo, no operar.
5. Entrada spot en primera cotización ejecutable BID/ASK al menos 1 segundo después de cerrar la señal, máximo 3 segundos después. Largo compra ASK y cierra BID; corto vende BID y recompra ASK. Spread máximo 1.5 pips en entrada.
6. Stop fijo de 10 pips desde precio ejecutado, sin take profit, cierre temporal a 15 minutos. Máximo una operación simultánea y tres entradas por sesión UTC (08:00–16:00). Sin martingala, sin escalado, sin órdenes reales.
7. R = 10 pips. PnL neto calcula fills BID/ASK observados, comisión por lado y slippage adverso. Los stops deben ejecutarse al primer precio disponible después de activación, no al nivel teórico si hay salto. Si falta cotización para ejecutar, la operación se marca como dato incompleto y no se elimina silenciosamente.
8. Estrés: duplicar spread efectivo observado y slippage + comisión por separado; repetir con señales y timestamps idénticos. Reportar adicionalmente escenario base con spread real. No retocar umbrales después de observar validación.

### Falsación y validación

- Control A: señal invertida.
- Control B: permutación por bloques de sesión de los deltas 6E, 1.000 semillas, preservando autocorrelación intrasesión.
- Control C: entradas aleatorias emparejadas por sesión, lado y distribución de volatilidad anterior; misma gestión de riesgo y costes.
- Ablación: delta 6E sin filtro de retorno spot y retorno 6E sin delta. Sirve para comprobar si ambas piezas aportan algo.
- Métricas: número de trades, esperanza neta R, PF, drawdown, IC bootstrap por semana, resultados por año y por franja horaria; publicar también todos los trades y hashes de datos/código.
- Prohibido ajustar umbrales, stop, ventana o horario al observar OOS. Walk-forward cronológico con entrenamiento solo para estimar normalización; embargo de 120 minutos en límites de bloques.
- Los años 2021–2026 del EUR/USD ya fueron explorados en el informe. Cualquier resultado en esos años es exploratorio, no una prueba independiente intacta. La prueba confirmatoria debe ser prospectiva después de congelar esta regla y reunir >=200 operaciones OOS; esto puede tardar meses. No sustituirlo por dividir retrospectivamente el mismo conjunto ya observado.

## 3. Acceso y resultado de esta revisión

Se pudo leer el informe y el motor de GitHub, pero no hay en el repositorio un histórico CME 6E de operaciones con lado agresor ni cotizaciones spot BID/ASK tick sincronizadas que permitan ejecutar esta prueba. No se han ejecutado backtests nuevos, no hay resultados cuantitativos y no se afirma ventaja.

El Reddit consultado aporta advertencias metodológicas, no evidencia de rentabilidad:
- Discusión sobre datos de order flow FX y ausencia de cinta centralizada spot; recomienda no confundir tick volume con volumen negociado: https://www.reddit.com/r/Forex/comments/1gs7vwk
- Debate sobre usar futuros 6E para order flow y las limitaciones de inferir el flujo spot: https://www.reddit.com/r/OrderFlow_Trading/comments/1hckjnd
- Discusión sobre fills midpoint frente a BID/ASK: https://www.reddit.com/r/algotrading/comments/1tnl249

## Decisión

0/2 estrategias aprobadas. La hipótesis CME 6E queda como candidata experimental, no como estrategia. El defecto del multiplicador de spread bloquea cualquier certificación del motor actual. Sin merge a main, sin órdenes y sin dinero real.
