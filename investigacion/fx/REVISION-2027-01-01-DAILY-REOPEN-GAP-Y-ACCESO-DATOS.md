# EUR/USD · Revisión 2027-01-01 · Daily reopen gap

**Estado: 0/2 estrategias aprobadas.** Solo investigación; no órdenes ni dinero real. Esta revisión no ejecuta backtests nuevos porque aún no hay una descarga BID/ASK reproducible confirmada en el entorno de CI.

## Estado de GitHub verificado

PR #71: abierto, Draft, no fusionado. HEAD: `8c6037dd0023b9699075d033ffe3912b7e21dab6`, rama `feature/agente-c-forex-eurusd-demo-20261117`, base `main`.

El workflow `.github/workflows/fx-investigacion-plurianual.yml` usa `dukascopy-node@1.51.1` para descargar BID y ASK M5. El motor de la rama original sigue siendo un simulador OHLC aproximado; el informe histórico reconoce que las lagunas pueden retrasar cierres más allá de 120 minutos. No se debe trasladar a la rama del PR la corrección que existe en ramas experimentales.

## Nueva hipótesis examinada: reversión del gap de reapertura diaria

Tolusic (2026), “The First Hour: How Foreign Exchange Absorbs Its Daily Gap”, SSRN 7135159, publicado el 31-07-2026. El resumen comunica que el primer bar horario tras la reapertura diaria abre en promedio 4,8 pips respecto al cierre anterior; el 74% de los gaps supera 1 pip. La regla publicada desvanece gaps de al menos 1 pip y cierra una hora después. En seis pares USD y 2014–2026 comunica PF neto 2,63 y ningún año perdedor en 2019–2026; para gaps de 5 pips, PF 4,69. El efecto se concentra en la reapertura y no aparece al aplicar el mismo fade a microgaps de las horas restantes.

Fuente: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7135159

### Por qué merece una replicación EUR/USD

- Es una hipótesis de microestructura/auction de reapertura, no una variación de las 12 señales M5 ni de las 96 salidas del informe.
- Su horizonte publicado de una hora cumple el límite de 120 minutos.
- La regla direccional es simétrica: vender gaps positivos y comprar gaps negativos.
- El resumen afirma descontar spreads por par, pero no basta para confirmar slippage, comisión, ejecución real BID/ASK ni resultados específicos EUR/USD.

### Protocolo de réplica congelado para la primera prueba

1. Definir la reapertura diaria con el timestamp y calendario exactos del feed elegido; no inferirla de una vela de broker con zona horaria ambigua.
2. Gap = primer precio ejecutable BID/ASK de la reapertura menos último precio ejecutable previo al cierre diario, expresado en pips.
3. Señal: gap absoluto ≥1,0 pip; gap positivo → corto; gap negativo → largo.
4. Una entrada por reapertura; entrada al primer precio ejecutable posterior a la detección, lado ASK para largos y BID para cortos.
5. Cierre obligatorio a los 60 minutos; límite duro de 120 minutos. Si falta cotización ejecutable al límite, registrar incumplimiento y excluir la operación de aprobación, sin fingir que se cerró.
6. Sin martingala, sin escalado, sin filtro optimizado. No probar umbrales alternativos en validación.
7. Costes: spread BID/ASK real, comisión explícita del proveedor de ejecución y slippage base; repetir con spread, comisión y slippage duplicados.
8. Comparadores: dirección invertida; días/hora de reapertura emparejados aleatoriamente; placebo con microgaps de horas no-reapertura.
9. Separación cronológica: 2014–2020 desarrollo/diagnóstico; 2021–2023 validación walk-forward; 2024–2026 holdout final intacto. Reportar cada año y número de operaciones EUR/USD por separado. No aprobar si EUR/USD no alcanza ≥200 operaciones OOS.
10. No cambiar parámetros tras abrir la validación. Si falla cualquier umbral, registrar el fracaso.

Esta es una candidata de investigación, no una estrategia rentable demostrada. El resumen del paper no permite afirmar que EUR/USD por sí solo tenga 200 operaciones OOS ni que alcance +0,10R y PF ≥1,20 a costes dobles.

## Contraevidencia y segunda hipótesis no promovida

Larkin & Larkin (2026), “When, Not Which Way”, SSRN 6919443, estudia EUR/USD tick. Reporta AUC 0,846 para predecir la ocurrencia de movimientos ≥5 pips en 120 s, pero la dirección queda cerca del azar (máximo 0,53 AUC) y los straddles pierden aproximadamente 0,35 pips por operación tras spread. Por ello, no se propone como segunda estrategia: predecir volatilidad sin dirección no constituye una ventaja direccional monetizable.

Fuentes:
- https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6919443
- Código reproducible publicado por los autores: https://github.com/Larkin-Research/fx-move-occurrence

Petrova, Vilhelmsson y Nordén (2026), *International Journal of Forecasting*, 42(3), 937–953, también encuentra predictibilidad direccional generalmente baja; el flujo de órdenes aporta señales transitorias, pero las variables cross-currency añaden poco. DOI: https://doi.org/10.1016/j.ijforecast.2025.12.007

Lim (2026), “Testing Common Forex Trading Strategies: A Null Result”, SSRN 6871118, comunica que la predicción de retornos M5 no supera un baseline ingenuo después de costes y corrección por pruebas múltiples. Es una nota de investigación, no un paper revisado por pares: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6871118

## Acceso a datos: hallazgo nuevo, no solución confirmada

El issue #264 de dukascopy-node documenta bloqueos HTTP 403 del endpoint JETTA desde octubre de 2026. El mantenedor indicó el 27-11-2026 que el acceso público a los artefactos se había deshabilitado. En otro cliente Python, un usuario informó el 02-12-2026 que añadir `Origin: https://chart.dukascopy.com` y `Referer: https://chart.dukascopy.com` por petición resolvió un 403 del endpoint v2 de ticks/M1; esto no demuestra que arregle el endpoint ni la versión usada por el workflow del repositorio.

Fuentes:
- https://github.com/Leo4815162342/dukascopy-node/issues/264
- https://github.com/Eghosa-Osayande/dukascopy/issues/17
- https://wiki.dukascopy.com/en/development/data-export

No se ha aplicado evasión de controles de acceso ni se han añadido headers no verificados al workflow. La alternativa debe ser una vía oficialmente permitida/licenciada y reproducible. CME FX Tape+ no cubre seis años: el catálogo consultado empieza el 30-03-2026, por lo que tampoco satisface por sí solo consistencia interanual.

## Reddit / experiencia comunitaria

- Debate de datos FX: https://www.reddit.com/r/algotrading/comments/1xe28cv/where_do_you_get_data/ — participantes advierten que los feeds spot son específicos del proveedor y que los spreads pueden diferir; útil como cautela, no como evidencia de alfa.
- EUR/USD con alto número de operaciones: https://www.reddit.com/r/Daytrading/comments/1vukn36 — el autor teme que los costes consuman un PF bruto cercano a 1,2. Testimonio no verificado, pero consistente con exigir costes ejecutables.

## Estado de ejecución

- No se ejecutó pytest en esta revisión.
- No se descargaron históricos nuevos.
- No se ejecutaron backtests, controles aleatorios ni walk-forward nuevos.
- No se generaron resultados sintéticos como sustituto de mercado.
- No se modificó código de ejecución ni el PR #71.
- No se fusionó nada en main ni se enviaron órdenes.

## Criterios de aprobación

Se mantienen sin cambios: dos estrategias distintas, ≥200 operaciones OOS por estrategia, esperanza neta ≥+0,10R, PF ≥1,20, consistencia interanual y robustez a costes dobles. La candidata gap-fade queda en estado **pendiente de réplica**, y no cuenta como aprobada. Estado global: **0/2**.
