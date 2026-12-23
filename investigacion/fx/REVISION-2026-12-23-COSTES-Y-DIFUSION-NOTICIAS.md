# Revisión EUR/USD — 23-12-2026
## Auditoría reproducible de costes de ejecución

Base: `feature/agente-c-forex-eurusd-demo-20261117`.
Esta rama de investigación no modifica la rama del PR ni main.

### Hallazgo confirmado
En `src/tradinglab/fx/research2.py`, `simulate()` aplicaba el multiplicador a slippage y comisión, pero no al spread efectivo de entrada, salida por gap ni a la mitad de spread usada en la evaluación intrabar de stops/objetivos. El filtro de elegibilidad `spread[i+1] > 1.2` y la restricción `stop_pips < 4*spread[i+1]` permanecen basados en el spread de referencia, de modo que el conjunto de señales/operaciones elegibles no se redefine por el estrés de costes.

### Corrección
- Entrada: spread de ejecución = spread observado × multiplicador.
- Salida por gap/tiempo: mismo tratamiento.
- Evaluación intrabar BID/ASK de stop/objetivo: mismo tratamiento.
- Slippage y comisión: mantienen el multiplicador existente.
- Filtros de elegibilidad: no se multiplican.

### Test añadido
`test_cost_multiplier_doubles_spread_and_preserves_trade_identity` fuerza una operación sintética de salida temporal y comprueba identidad de la operación en 1x/2x. Con spread 0,5 pip, el incremento de costes 1x→2x esperado es 1,05 pips: 0,5 spread + 0,30 slippage + 0,25 comisión. Es un test de software con datos sintéticos, no evidencia de rentabilidad.

### Hipótesis nueva para evaluación futura: difusión lenta de noticias europeas no programadas
Kebe y Uhl (Journal of Behavioral Finance, 2024) analizan más de 100 millones de artículos con precisión de milisegundos y describen relación predictiva, no contemporánea, entre noticias euro-específicas novedosas y retornos EUR/USD: https://www.tandfonline.com/doi/full/10.1080/15427560.2022.2100386

Regla experimental propuesta, aún no implementada ni probada:
1. Universo de noticias euro-específicas no programadas, timestamp de primera disponibilidad y deduplicación por historia.
2. Novedad/sentimiento estandarizado usando exclusivamente artículos anteriores; señal cuando |z|≥2.
3. Dirección según signo del sentimiento, solo si el artículo altera la distribución de sentimiento de la ventana móvil y no coincide con anuncios macro programados ±30 min.
4. Entrada al primer cierre M1 completo posterior a disponibilidad; ejecución BID/ASK.
5. Stop fijo 0,75 ATR(M1) calculado antes de la noticia; salida por stop o a los 30 minutos.
6. Máximo una posición por evento y una por par; sin martingala.
7. Placebos: timestamp desplazado, signo invertido, permutación de sentimiento dentro del mismo bloque horario y noticias duplicadas/no novedosas.
8. Split cronológico por fecha de primera disponibilidad; purga de ventanas solapadas; walk-forward y réplica en segundo proveedor. No retocar reglas tras abrir validación.

El artículo no prueba que esta regla concreta sea rentable. Reddit también refleja que los costes y el tipo de venue pueden borrar señales intradía: https://www.reddit.com/r/Daytrading/comments/1tyje9z/tested_10_systematic_fx_strategies_with_proper/ y https://www.reddit.com/r/quant/comments/1l1al9t/exploring_eurusd_strategy_using_level_ii_data_is/

### Limitaciones / estado
- No se ejecutó pytest en esta revisión: no hay runner local conectado a esta rama ni se disparó GitHub Actions.
- No se ejecutó backtest nuevo: el repositorio disponible contiene M5 BID/ASK; la hipótesis de noticias exige archivo de noticias con primera disponibilidad, sentimiento y deduplicación temporal. No se fabricaron proxies.
- No hay nuevas métricas OOS ni evidencia de dos estrategias aprobadas.
- No se enviaron órdenes ni se habilitó ejecución real.

Estado de aceptación: 0/2.