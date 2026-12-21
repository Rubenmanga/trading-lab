# Revisión 2026-12-21 · Segunda fase de reacción a sorpresas macro

**Estado: investigación exploratoria; cero estrategias aprobadas.** Esta revisión no ejecuta backtests nuevos ni cambia el motor de ejecución. La rama parte de `feature/agente-c-forex-eurusd-demo-20261117`.

## 1. Auditoría directa del estado del PR #71

PR #71 sigue abierto, en draft y sin merge. HEAD de la rama objetivo: `8c6037dd0023b9699075d033ffe3912b7e21dab6`.

Se han vuelto a descargar desde esa rama:
- `investigacion/fx/INFORME-2026-11-17-6-ANOS.md`
- `src/tradinglab/fx/research2.py`
- `tests/test_fx_research2.py`

El informe confirma 12 hipótesis M5 sin esperanza positiva en ningún año completo de 2021–2026; 96 variantes de salida sin cumplir los umbrales conjuntos; y el candidato más cercano con +0,056R en 2023–2024, insuficiente y no estable en los demás años.

### Defecto reproducido por inspección estática

En `simulate()`, el parámetro `cost_multiplier` afecta a los términos de slippage y comisión, pero no al spread de ejecución:
- Entrada: `spread[start]/2 + 0.15*cost_multiplier`
- Salida temporal/gap: `spread[k]/2 + 0.15*cost_multiplier`
- Stop/target: usa `spread[k]/2` y slippage multiplicado
- Comisión: `0.25*cost_multiplier`

Por tanto, el escenario `cost_multiplier=2` **no duplica el spread BID/ASK**. El test `test_cost_sensitivity_always_no_better` tampoco lo detecta: solo comprueba nombres y longitudes no negativas. La anterior afirmación de que el spread ya estaba corregido no queda respaldada por el código de la rama objetivo.

No se ha aplicado una corrección en esta revisión: debe implementarse con pruebas de identidad de operaciones y de precios de ejecución, no mediante una edición superficial.

## 2. Nueva hipótesis: reacción de segunda fase tras sorpresa macro

No se vuelve a probar una regla genérica de “operar noticias” ni el tono de comunicados del BCE. La hipótesis concreta es distinta: **la sorpresa macro define el signo inicial, pero la entrada solo se permite después de observar la segunda fase de actividad y confirmar que el spread vuelve a condiciones ejecutables**.

### Evidencia

1. Bauwens, Ben Omrane y Giot (2005), *News announcements, market activity and volatility in the euro/dollar foreign exchange market*: la volatilidad EUR/USD aumenta antes y alrededor de anuncios y depende de la actividad. [Artículo](https://ideas.repec.org/a/eee/jimfin/v24y2005i7p1108-1125.html).
2. Federal Reserve, *Trading Activity and Exchange Rates in High-Frequency EBS Data*: después de anuncios de EE. UU. el volumen suele aumentar incluso si el dato coincide con expectativas; en un evento estudiado aparece una reacción en dos fases, con salto de precio inmediato y aumento de volumen/volatilidad unos 15 segundos después. Esto impide tratar el aumento de actividad por sí solo como señal direccional. [Estudio](https://www.federalreserve.gov/econres/ifdp/trading-activity-and-exchange-rates-in-high-frequency-ebs-data.htm).
3. Evans y Speight (2011), *Intraday euro exchange rates and international macroeconomic announcements*: las sorpresas de indicadores adelantados de EE. UU. producen algunas de las reacciones más pronunciadas en retornos euro. [DOI](https://doi.org/10.1080/13518470903448457).
4. Dewachter et al. (2014), *The intra-day impact of communication on euro-dollar volatility and jumps*: la comunicación puede generar saltos y volatilidad elevada durante la hora posterior, pero no prueba una deriva negociable después de costes. [Referencia](https://ideas.repec.org/a/eee/jimfin/v43y2014icp131-154.html).
5. Fanta (2026), *ECB Monetary Policy Communication*: no encuentra deriva direccional sistemática tras declaraciones inter-reunión del BCE en su muestra 2008–2016; se excluye ese tipo de comunicación como señal direccional por defecto. [DOI](https://doi.org/10.32065/CJEF.2026.02.03).

### Regla preregistrada para investigar, no resultado

- Universo de eventos: publicaciones programadas de EE. UU. y zona euro con consenso y dato real archivados con timestamp de publicación verificable. Excluir discursos no programados y eventos solapados.
- Sorpresa: (z=(real-consenso)/sigma_{surprise}), con escala calculada solo con eventos anteriores de la misma serie; umbral absoluto (z ≥ 1). El signo se transforma previamente para que positivo signifique sorpresa favorable a EUR.
- No entrar en el primer salto. Esperar 15–30 segundos desde el timestamp oficial.
- Confirmación: retorno mid-price de 15–30 s posterior al anuncio en el mismo sentido que la sorpresa y actividad de ticks por segundo superior al percentil 75 de la misma franja horaria, calculado con sesiones previas.
- Ejecutar solo cuando el spread BID/ASK observado haya vuelto por debajo del percentil 75 de esa franja. Entrada en el lado ejecutable (ask para largo, bid para corto).
- Salida: stop fijo de 1,0 × ATR M1 previo al anuncio; objetivo 1,25R; cierre forzoso a los 30 minutos. Máximo una operación por evento; no piramidar ni martingala.
- Si no se dispone de consenso histórico timestamped o BID/ASK tick, el evento se descarta; no se sustituye por datos retrospectivos ni midpoint.

La regla es falsable, pero el umbral y las salidas son parámetros experimentales congelados antes de mirar OOS, no parámetros demostrados por los artículos.

## 3. Pruebas que se exigirán

- Separación cronológica por evento: desarrollo 2010–2018, validación 2019–2022, OOS intacto 2023–2026. No mezclar releases de un mismo evento entre conjuntos.
- Walk-forward anual con ventana expansiva, sin retocar parámetros.
- Costes normales y dobles, duplicando efectivamente spread, comisión y slippage; idéntico universo de señales y mismas operaciones elegibles.
- Placebos: signo de sorpresa permutado dentro de la misma serie y año; timestamp desplazado a ventanas no-evento emparejadas por hora/día; entradas aleatorias condicionadas por evento, spread y volatilidad.
- Ablaciones: sin sorpresa; sin confirmación de actividad; sin filtro de normalización del spread.
- Reportar por tipo de publicación, año, lado, proveedor y régimen. No agrupar para ocultar subgrupos negativos.
- Para aprobación: al menos 200 operaciones OOS, esperanza neta >= +0,10R, PF >= 1,20, consistencia interanual y todos los umbrales también con costes dobles. Replicación en un segundo proveedor independiente.

## 4. Reddit: advertencias útiles, no evidencia de alpha

- Debate del 20 de diciembre de 2026 sobre un backtest EUR/USD de 30 días: participantes cuestionan tamaño muestral, spreads/slippage mayores durante noticias y Londres, y errores de normalización de R. [Hilo](https://www.reddit.com/r/algotrading/comments/1yoyjgm/first_test_results_of_liquidity_sweep_strategy_on/).
- Debate sobre qué hacer ante noticias con una posición abierta: respuestas anecdóticas y contradictorias, útil solo para identificar riesgo de ejecución y gap. [Hilo](https://www.reddit.com/r/Forex/comments/1ghc5du).

No se usan testimonios de Reddit como validación de rentabilidad.

## 5. Datos que faltan y decisión

El histórico M5 del proyecto no puede reconstruir el retardo de 15–30 segundos ni el ensanchamiento y normalización del spread alrededor del anuncio. Los ticks BID/ASK de Dukascopy podrían aportar cotizaciones, pero no aportan por sí solos un consenso macro histórico fiable ni volumen negociado/agresor. El tick count se etiqueta solo como intensidad de actualizaciones, nunca como volumen transado.

No se ejecutó un nuevo backtest porque faltan el archivo de consenso histórico point-in-time y ticks BID/ASK auditables para el periodo completo. No se generaron resultados sintéticos como sustituto.

**Estado: 0/2 estrategias aprobadas.** No enviar órdenes, no habilitar dinero real, no fusionar PR #71 ni main.
