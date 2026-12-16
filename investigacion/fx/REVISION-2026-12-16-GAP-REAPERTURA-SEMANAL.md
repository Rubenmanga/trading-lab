# EUR/USD — revisión 2026-12-16: hipótesis de reversión del gap de reapertura semanal

**Estado: hipótesis preregistrada, NO validada. Cero resultados de backtest nuevos.** Solo investigación/paper; no órdenes, no DEMO/LIVE.

## 1. Auditoría del estado real del repositorio

Se volvió a leer `investigacion/fx/INFORME-2026-11-17-6-ANOS.md` en la rama `feature/agente-c-forex-eurusd-demo-20261117`. El informe confirma que las 12 hipótesis M5 tuvieron esperanza negativa en cada año completo 2021–2026; las 96 variantes de salida no superaron los criterios conjuntos. El candidato fixing BCE fue solo +0,056R en 2023–24 y no mantuvo ventaja consistente.

Se inspeccionó también `src/tradinglab/fx/research2.py` y `tests/test_fx_research2.py` en la rama del PR y en las ramas de auditoría de costes del 14 y 15 de diciembre.

**Defecto aún presente en la rama `research/fx-quote-recovery-vpin-audit-20261215`:** `spread=f.spread_pips*cost_multiplier` se usa antes de los filtros `spread[i+1] > 1.2` y `stop_pips < 4*spread[i+1]`. Por tanto, duplicar costes altera elegibilidad y número de operaciones. El test añadido solo fuerza una operación con spread 0,5 y comprueba menor P&L; no prueba invariancia de selección cerca del umbral. La afirmación previa de que la selección permanecía idéntica no queda respaldada por el código inspeccionado.

No se modificó ninguna de esas ramas. Este documento queda en una rama nueva basada directamente en la rama solicitada del PR.

## 2. Nueva hipótesis: fade del gap de reapertura semanal

Esta hipótesis no aparece entre las 12 estrategias ni las 96 políticas de salida del informe. Su mecanismo propuesto es específico: durante el cierre de fin de semana no hay negociación spot continua; al reabrir el domingo, el primer precio puede incorporar una discontinuidad de liquidez/inventario. Se prueba si parte del gap se revierte durante la primera hora, no si los gaps horarios ordinarios son reversibles.

### Evidencia y calidad

- Tolusic, *The First Hour: How Foreign Exchange Absorbs Its Daily Gap* (SSRN, publicado 31-07-2026; manuscrito no peer-reviewed según la página consultada). Reporta una reversión del gap de reapertura en varios pares USD y años, con resultados que el autor declara netos de spreads. Es una pista de investigación, no evidencia independiente ni validación EUR/USD minorista: https://papers.ssrn.com/sol3/Delivery.cfm/7135159.pdf?abstractid=7135159
- El trabajo de Krohn, Mueller y Whelan sobre fixings documenta que la microestructura intradía institucional puede generar patrones ligados a ventanas concretas, pero no estudia esta regla de reapertura semanal: https://www.bankofcanada.ca/2021/10/staff-working-paper-2021-48/
- Berger et al. (Federal Reserve IFDP 2005, revisado 2006) documentan que la relación flujo-retorno EUR/USD depende de la hora y es más débil en los períodos de mayor actividad. Es contexto de microestructura, no prueba de gap fade: https://www.federalreserve.gov/econres/ifdp/order-flow-and-exchange-rate-dynamics-in-electronic-brokerage-system-data.htm

Un debate reciente en Reddit destaca que los spreads se agrupan en torno al rollover/reapertura y que un filtro de spread puede cambiar qué señales llegan a operar. Se usa solo como advertencia operativa, no como prueba de edge: https://www.reddit.com/r/Forex/comments/1y98nns/honest_eurusd_m15_liquidity_sweep_back_test_in/

## 3. Regla congelada para un primer experimento

Instrumento: EUR/USD spot, largos y cortos. Un trade máximo por reapertura semanal.

1. Definir cierre de referencia como última cotización BID/ASK válida del viernes antes del cierre semanal del proveedor; definir apertura como primera cotización BID/ASK válida tras reapertura del domingo. Usar timestamps UTC y calendario del feed, no asumir horas fijas en semanas de cambio horario.
2. Gap firmado = midpoint de apertura menos midpoint de cierre viernes. No operar si |gap| < 1,0 pip.
3. Solo considerar entrada cuando haya transcurrido una barra M5 completa desde la primera cotización válida, y el spread de entrada sea <= percentil 75 del spread de las primeras 30 min de reapertura calculado exclusivamente con las 52 reaperturas previas disponibles. Si no hay 52 observaciones previas, no hay señal.
4. Si gap > 0, entrar corto; si gap < 0, entrar largo. Ejecución realista: bid para vender, ask para comprar; salida ask para cerrar cortos y bid para cerrar largos.
5. Objetivo: midpoint de cierre del viernes, pero la orden se ejecuta en el lado BID/ASK correspondiente. Stop: extensión adversa adicional igual al tamaño absoluto del gap desde el midpoint de entrada. Cierre temporal obligatorio a los 60 minutos desde la entrada.
6. No abrir si el spread excede el umbral; no mover stop, no añadir posiciones, no martingala. Sin señal si faltan cotizaciones, hay timestamp dudoso o el mercado no ha reabierto de forma verificable.
7. Si stop y objetivo aparecen dentro del mismo intervalo agregado, resolver con ticks; si solo hay M5, aplicar stop primero y etiquetar resultado como conservador, no reconstrucción exacta.

## 4. Protocolo estadístico obligatorio

- Datos: ticks BID y ASK con timestamps de proveedor, de al menos dos fuentes independientes si es posible. M5 solo sirve para cribado, no para certificación.
- Separación temporal: desarrollo 2014–2020; validación walk-forward 2021–2023; test final intacto 2024–2026. Si esta muestra se usa para cualquier cambio, queda consumida y se necesita un período futuro nuevo.
- Congelar la regla antes de mirar resultados. No ajustar el umbral de gap, percentil, stop ni duración tras observar OOS.
- Costes: spread histórico observado + slippage y comisión explícitos; segundo escenario duplica spread, slippage y comisión sin cambiar señales ni elegibilidad. Reportar además el caso de spread extremo como exclusión definida ex ante, idéntica en ambos escenarios.
- Controles: dirección invertida; entradas aleatorias en las mismas reaperturas elegibles; permutación de signos de gap por semana; placebo aplicando la regla a gaps de horas ordinarias.
- Dependencia: una observación por semana, bootstrap por bloques semanales y ajuste por selección múltiple si se prueban variantes.
- Reportar operaciones, expectancy neta R, PF, drawdown, años, meses, porcentaje de gaps con cotización válida y sensibilidad por proveedor. La hipótesis se descarta si no alcanza umbrales o no dispone de al menos 200 trades OOS.
- Criterio de aceptación del proyecto sigue intacto: >=200 operaciones OOS, expectancy neta >=+0,10R, PF >=1,20, consistencia interanual y supervivencia a costes dobles. Esta candidata por sí sola no cuenta como estrategia aprobada.

## 5. Datos que faltan / decisión

No se descargaron ticks nuevos ni se ejecutó backtest en esta revisión. La investigación SSRN no incluye aquí un dataset independiente verificable; el histórico M5 del proyecto no permite resolver secuencia intrabar ni calidad de primera cotización. No se afirma rentabilidad ni se promueve la hipótesis.

Siguiente tarea técnica antes de cualquier backtest: corregir el motor para separar explícitamente **filtro de elegibilidad con spread base** y **precio de ejecución con coste escalado**, y escribir una prueba sintética en la que el spread base quede a ambos lados del umbral (por ejemplo 0,7 pips frente a límite 1,0) para demostrar que el conjunto de señales/operaciones es idéntico bajo multiplicador 1 y 2, mientras que P&L neto empeora. Hasta que esa prueba y CI pasen, no usar las comparaciones de coste doble para certificar candidatos.

**Estado global: 0/2 estrategias aprobadas.** No se ha tocado `main`, no se ha modificado la rama del PR, no se ha fusionado nada y no se han enviado órdenes.
