# Revisión 2026-12-22: auditoría de costes y viabilidad de arbitraje triangular

**Rama base:** `feature/agente-c-forex-eurusd-demo-20261117`  
**Alcance:** investigación solamente. No órdenes, no dinero real, no cambios en main ni en PR #71.

## 1. Relectura directa de la evidencia original

Se volvió a descargar desde GitHub:
- `investigacion/fx/INFORME-2026-11-17-6-ANOS.md`
- `src/tradinglab/fx/research2.py`
- `tests/test_fx_research2.py`

El informe original documenta 12 hipótesis M5 sin esperanza positiva en ningún año completo de 2021–2026; seis variantes M15/M5 sin estabilidad; y 0/96 políticas de salida aprobadas. El candidato más cercano, retorno posterior al fixing BCE, obtuvo +0,056R agregado en 2023–2024, insuficiente y negativo o casi plano en otros años.

## 2. Defecto reproducible en el multiplicador de costes

En `simulate()`, el parámetro `cost_multiplier` se aplica al slippage y a la comisión, pero no al spread BID/ASK:
- Entrada: `spread[start]/2 + 0.15*cost_multiplier`.
- Salida por gap/timeout: `spread[k]/2 + 0.15*cost_multiplier`.
- Evaluación intrabar: `half=spread[k]*PIP/2`.
- Comisión: `0.25*cost_multiplier`.

Por tanto, el escenario 2x no duplica el spread de entrada, salida ni intrabar. La prueba `test_cost_sensitivity_always_no_better` solo comprueba nombres y longitudes no negativas; no compara PnL ni identidad de operaciones. Las pruebas históricas de resistencia a costes dobles no son válidas hasta corregir y verificar esto.

La corrección futura debe separar explícitamente:
1. **Elegibilidad congelada:** filtros calculados con datos/costes base, idénticos en 1x y 2x.
2. **Ejecución:** spread BID/ASK, comisión y slippage multiplicados.
3. **Auditoría:** mismo conjunto de señales/entradas y mismas reglas de stop/target en ambos escenarios; publicar conteo e IDs de operaciones y reconciliación de PnL por componente.

No se ha cambiado el motor ni se afirma que pytest haya pasado.

## 3. Línea nueva investigada: arbitraje triangular EUR/USD–GBP/USD–EUR/GBP

Se evaluó como posible fuente de señales intradía derivar EUR/USD sintético a partir de EUR/GBP y GBP/USD, usando cotizaciones ejecutables y no mid-prices.

Evidencia académica:
- Fenn et al. (2009), *The Mirage of Triangular Arbitrage in the Spot Foreign Exchange Market*, estudia precios ejecutables de alta frecuencia. Las oportunidades suelen ser pequeñas y muy breves; las simulaciones indican que se necesitaría capturar una proporción inverosímilmente alta para mantener rentabilidad: https://doi.org/10.1142/S0219024909005609
- Ito et al. (2020), NBER Working Paper 26706, *Execution Risk and Arbitrage Opportunities in the Foreign Exchange Markets*: las discrepancias negativas de bid-ask y las rutas triangulares aparecen y desaparecen en segundos; no hay garantía de que se ejecuten todas las patas: https://www.nber.org/papers/w26706
- Gradojevic, Erdemlioglu y Gençay (2020), *A new wavelet-based ultra-high-frequency analysis of triangular currency arbitrage*: estudia oportunidades de duración aproximada de 100–500 ms, no una ventaja direccional de minutos: https://doi.org/10.1016/j.econmod.2019.05.006

Contraste Reddit:
- Debate sobre posibilidad para minoristas, latencia y costes: https://www.reddit.com/r/algotrading/comments/1mco824/do_retails_have_a_chance_in_triangular_arbitrage/
- Debate sobre implementación en FX minorista y ejecución de tres patas: https://www.reddit.com/r/Forex/comments/lw30mk/is_triangular_arbitrage_possible_in_retail_forex/

### Decisión sobre esta hipótesis

**No se promociona como estrategia EUR/USD.** Las discrepancias estudiadas son de milisegundos/segundos, requieren cotizaciones sincronizadas de tres pares y ejecución coordinada de tres patas. El histórico M5 BID/ASK del proyecto no puede reconstruirlas; operar únicamente EUR/USD después de observar una discrepancia no equivale al arbitraje triangular y no está respaldado por estos estudios.

Se descarta por incompatibilidad de datos y ejecución, no por una prueba de rentabilidad propia. No se ejecutó backtest.

## 4. Próximo experimento admisible

Antes de cualquier nueva evaluación de estrategia:
- corregir el multiplicador del spread;
- añadir test de invariancia de IDs de operaciones entre 1x y 2x;
- verificar costes separados por entrada, salida, spread, comisión, slippage y gaps;
- ejecutar pytest/CI y guardar logs;
- mantener split temporal y walk-forward sin retocar parámetros en validación.

Datos mínimos para microestructura: ticks BID/ASK sincronizados, timestamps de alta resolución y, si se usa order flow, volumen ejecutado con lado agresor fiable. No sustituir por M5 ni tick volume.

## 5. Estado

**0/2 estrategias aprobadas.** No hay backtest nuevo, ni resultados OOS, ni PF/expectativa certificados. Ninguna orden enviada. Sin merge a main ni modificación del PR #71.
