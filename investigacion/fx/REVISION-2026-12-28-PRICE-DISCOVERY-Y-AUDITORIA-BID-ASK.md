# Revisión 2026-12-28 — auditoría BID/ASK y price discovery spot/futuros

## Alcance
Investigación exclusivamente offline. No órdenes, no dinero real, no merge. Se parte directamente de `feature/agente-c-forex-eurusd-demo-20261117`. No se modifica el código productivo ni la rama del PR #71.

## Auditoría reproducible de `src/tradinglab/fx/research2.py`
Lectura directa del archivo en la rama base, SHA blob `163c6dcdf6de1121e6a4ff23853e5ccaba24a06e`.

El parámetro `cost_multiplier` NO duplica el spread en ninguna de las rutas observadas:
- Entrada: `spread[start]/2` (sin multiplicador).
- Salida por gap: `spread[k]/2` (sin multiplicador).
- Salida temporal 120m: `spread[k]/2` (sin multiplicador).
- Evaluación intrabar: `half=spread[k]*PIP/2` (sin multiplicador).
- Precio stop: utiliza `half` sin multiplicador.
- Precio target: utiliza `half` sin multiplicador.
- Slippage `0.15 * cost_multiplier`: sí se multiplica.
- Comisión `0.25 * cost_multiplier`: sí se multiplica.

Por tanto, las revisiones anteriores que afirmaban que entrada, gap e intrabar estaban corregidos eran incorrectas. El test `test_cost_sensitivity_always_no_better` no comprueba el resultado: solo afirma `len(normal[name]) >= 0`, que es tautológico. No hay aserción sobre R, pips, identidad de operaciones o costes. No se afirma que pytest haya sido ejecutado.

Consecuencia: los resultados etiquetados como 2x con este motor no representan spreads BID/ASK duplicados y no pueden acreditar robustez a costes dobles. No se deben comparar con candidatos ni promocionar estrategias hasta corregirlo y obtener CI verificable.

## Nueva línea investigada: liderazgo de precio entre futuros CME EUR/USD y spot
No es otra estrategia de sesión ni fixing. La hipótesis es que un movimiento de precio/flujo del futuro Euro FX de CME puede preceder a una actualización en spot EUR/USD, y que una reacción retardada spot podría ser explotable durante menos de 120 minutos.

### Evidencia académica y contraevidencia
- Li, Chen y Nguyen (2022), *Which market dominates the price discovery in currency futures?* estima que CME explica 66,4%, 92,7% y 97,3% de la contribución a price discovery frente a ICE según tres métricas. El resultado apoya CME frente a ICE, no prueba que CME lidere el spot ni que exista PnL neto minorista. DOI: 10.1016/j.gfj.2020.100593.
- Chen y Gau (2022), *The information effect of order flows in foreign currency futures and spot markets*, encuentra que, controlando flujos de órdenes, futuros aportan más a price discovery que spot y que sorpresas macro afectan a ambos. Los datos se obtuvieron bajo licencia de EBS/Tick Data; no son libremente replicables desde velas M5. DOI: 10.1002/fut.22345.
- Malhotra y Corelli (2021) encuentran que el futuro regular CME aporta aproximadamente 66,5% a la price discovery frente al E-mini dentro del mercado de futuros. No es evidencia de una señal de entrada spot.
- Contraevidencia importante: Cabrera, Wang y Yang (2009) encuentran que spot lidera consistentemente la price discovery frente a CME GLOBEX y E-mini en su muestra histórica. El liderazgo no es una ley estable y depende del periodo/mercado.

### Hipótesis preregistrable, aún no probada
- Datos necesarios: trades/quotes CME M6E o 6E con timestamps sincronizados y cotizaciones spot BID/ASK de proveedor independiente; contrato continuo ajustado sin lookahead; calendario de rollover.
- Señal exploratoria: retorno CME de 1 minuto estandarizado por volatilidad intradía, umbral absoluto >= 2 desviaciones robustas; spot no debe haber realizado todavía más del 50% del movimiento equivalente.
- Entrada spot: primera cotización ejecutable posterior a la señal y a un retardo operacional fijado antes del test.
- Dirección: signo del impulso CME.
- Salida: stop 1 ATR M1; objetivo 1R; cierre forzoso a 30 minutos; nunca >120 minutos.
- Una posición simultánea; sin martingala.
- No se fija umbral definitivo ni se presenta como estrategia validada hasta preregistrar el feed, sincronización, contrato y reglas exactas.

### Controles obligatorios
- Señal spot liderando futuro como placebo/inversión causal.
- Permutación temporal de señales CME dentro del mismo bloque horario.
- Entradas aleatorias emparejadas por sesión y volatilidad.
- Umbrales de 1.5, 2.0 y 2.5 SD solo en desarrollo; congelar uno antes del test final, sin selección por validación.
- Bid/ask real de ambos instrumentos, comisión, slippage y latencia; coste normal y doble.
- Split cronológico: desarrollo 2021–2023; validación bloqueada 2024–2025; 2026 solo diagnóstico. Walk-forward por año con parámetros congelados.
- Réplica independiente con otro proveedor.
- Mínimo 200 operaciones OOS, expectancy neta >= +0.10R, PF >=1.20, consistencia interanual y costes dobles. Si la frecuencia no da 200 operaciones, se rechaza por insuficiencia de muestra.

## Reddit y advertencia de datos
- Discusión de mayo 2026 sobre diferencias M6E de Rithmic/NinjaTrader frente a EUR/USD OANDA: son instrumentos y feeds distintos, no se deben mezclar como si fueran el mismo precio. https://www.reddit.com/r/FuturesTrading/comments/1tkiv2h
- Discusión sobre backtesting EUR/USD y spread/slippage: https://www.reddit.com/r/algotrading/comments/1uyekbl
Los comentarios son experiencias anecdóticas, no evidencia de rentabilidad.

## Acceso y decisión
El repo contiene histórico M5 BID/ASK descrito en el informe original, pero no se ha localizado ni descargado en esta revisión una serie sincronizada de trades/quotes CME y spot a frecuencia suficiente. No se ejecutó backtest nuevo, pytest ni walk-forward. No se fabrican métricas.

Estado: 0/2. Esta hipótesis solo pasa a implementación cuando exista una fuente verificable de CME y spot con sincronización temporal y costes ejecutables. Ninguna estrategia aprobada.
