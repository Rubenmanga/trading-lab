# Revisión FX 2026-12-18: auditoría de spread y periodicidad intraminuto

## Estado

Solo investigación. 0/2 estrategias aprobadas. No se envían órdenes ni se habilita dinero real.

## Auditoría directa de la rama del PR #71

Archivos leídos en `feature/agente-c-forex-eurusd-demo-20261117`:
- `investigacion/fx/INFORME-2026-11-17-6-ANOS.md`
- `src/tradinglab/fx/research2.py`
- `tests/test_fx_research2.py`

El informe confirma 12 hipótesis M5 con esperanza negativa en cada año 2021–2026; 6 variantes M15/M5 sin robustez; y 96 combinaciones de salida sin superar simultáneamente +0,10R y estabilidad anual. El candidato fixing BCE obtuvo +0,056R agregado en 2023–2024 y fue explícitamente no aprobado.

En `simulate()`, el parámetro `cost_multiplier` multiplicaba slippage y comisión, pero no el spread usado para formar los precios de entrada, salida por gap, evaluación intrabar, stop y target. Por tanto, las salidas coste1/coste2 del informe no prueban spread doble.

### Corrección aislada en esta rama

Se conserva `spread` como spread base para los filtros de elegibilidad (`spread[i+1] > 1.2` y `stop_pips < 4*spread[i+1]`). Se introduce `execution_spread = spread * cost_multiplier` exclusivamente para los precios de ejecución y evaluación BID/ASK. Así, la condición de elegibilidad no cambia al estresar costes, mientras que el coste efectivo sí.

Se reemplazó el test débil por una prueba sintética que fuerza una operación, comprueba idénticos timestamps/dirección y exige una reducción de PnL de 0,5 pip al pasar de spread 0,5 a 1,0 pip, manteniendo las hipótesis de slippage/comisión tal como están modeladas.

**Limitación de verificación:** no se ejecutó pytest ni CI. El workflow existente solo se activa con push a la rama original del PR o manualmente; no se ha disparado para esta rama independiente. La prueba es un test de software, no un backtest ni evidencia de rentabilidad.

## Hipótesis nueva para investigación: impacto de concentración de operaciones al inicio del minuto

Chen, Chan y Chang (2022), *Periodicity of trading activity in foreign exchange markets*, documentan en 25 pares FX un aumento de actividad al inicio del minuto, acompañado de menor liquidez; los trades agrupados por reloj muestran impacto permanente y contribuyen al price discovery. DOI: https://doi.org/10.1111/jfir.12280

Esto no demuestra una estrategia EUR/USD rentable. Propone una pregunta comprobable con datos subminuto: ¿el desequilibrio firmado de operaciones en los primeros 1–2 segundos de cada minuto predice continuación neta después de que se normalice la liquidez?

### Reglas preregistradas para una primera prueba, no aprobada

- Universo: EUR/USD, operaciones ejecutadas y mejores BID/ASK con timestamps subsegundo; un único proveedor para la muestra primaria y otro independiente para réplica.
- Unidad de evento: cada minuto UTC de lunes a viernes, excluyendo publicaciones macroeconómicas de alto impacto en una ventana fijada antes del test.
- Señal: imbalance firmado por volumen/agresor durante los primeros 2 segundos del minuto, normalizado por volumen total de los 60 minutos anteriores; solo señal si |z| >= 2 usando distribución rolling de 60 sesiones ya cerradas.
- Entrada: primera cotización ejecutable tras el segundo 5, solo si spread vuelve por debajo del percentil 75 de la misma franja horaria, calculado con sesiones previas.
- Dirección: misma dirección que el imbalance (continuación), largo o corto.
- Stop: 6 pips; take profit: 6 pips; cierre temporal obligatorio a los 120 segundos.
- Máximo una operación por minuto y una posición abierta; sin martingala, sin piramidación.
- Si no hay datos reales de operaciones clasificadas por agresor, la hipótesis se declara no testeable; no sustituir por tick volume ni por midpoint.

### Controles y protocolo

1. Baseline aleatorio condicionado a la misma hora, spread y volatilidad; 1.000 semillas.
2. Señal invertida.
3. Permutar imbalance entre minutos del mismo día/estrato horario.
4. Placebo con imbalance de los segundos 10–12.
5. Costes BID/ASK normales y dobles, con idéntico universo de eventos elegibles y mismas entradas; duplicar spread, slippage y comisión según sus componentes, sin cambiar filtros.
6. Desarrollo 2021–2023; validación congelada 2024–2025; evaluación prospectiva/paper 2026 en adelante. Walk-forward expansivo sin reajustar umbrales sobre validación.
7. Réplica en segundo proveedor antes de cualquier promoción.

## Contraste académico y comunitario

- Chen, Chan & Chang (2022): https://doi.org/10.1111/jfir.12280
- Chaboud, Hjalmarsson & Zikes (2020), price discovery electrónico EUR/USD: https://doi.org/10.17016/FEDS.2020.051
- Chen & Gau (2022), order flow futuros/spot EUR-USD: https://doi.org/10.1002/fut.22345
- Reddit, discusión de EUR/USD con spread/slippage y necesidad de walk-forward: https://www.reddit.com/r/algotrading/comments/1n9bi1u
- Reddit, ejemplo de divergencia entre backtest y ejecución real por costes: https://www.reddit.com/r/Forexstrategy/comments/1pcwmo9/been_backtesting_a_breakout_strategy_for_3_months/

Las discusiones Reddit son testimonios, no evidencia empírica.

## Datos faltantes

No se dispone en el repositorio de operaciones ejecutadas subsegundo con lado agresor ni de L1 BID/ASK histórico sincronizado a esa resolución. Los históricos M5 Dukascopy del informe no permiten reconstruir esta señal ni sus fills. Por ello no se ha ejecutado un backtest de esta hipótesis.

## Decisión

0/2 aprobadas. No cambiar parámetros tras observar validación. No fusionar a main ni al PR #71. No enviar órdenes. La corrección del multiplicador de spread queda pendiente de pytest/CI y de una nueva batería histórica antes de reutilizar resultados de coste doble.
