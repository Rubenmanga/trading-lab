# Revisión 2026-12-29 — auditoría de costes y límites de replicación

## Alcance
Investigación offline. No órdenes ni dinero real. No se modifica `main` ni la rama del PR #71. Esta revisión vuelve a leer los archivos de la rama original y de esta rama de auditoría.

## Evidencia del repositorio
Rama original: `feature/agente-c-forex-eurusd-demo-20261117`.
PR #71: https://github.com/Rubenmanga/trading-lab/pull/71 (abierto, Draft; última actualización visible 2026-12-03).
Informe original: `investigacion/fx/INFORME-2026-11-17-6-ANOS.md`.

El informe comunica 12 hipótesis M5 sin esperanza positiva en ningún año de 2021–2026, seis variantes M15/M5 sin consistencia y 96 políticas de salida sin cumplir conjuntamente expectativa y estabilidad. El candidato más cercano, posterior al fixing BCE, promedió +0,056R en 2023–2024 y fue negativo o casi plano en otros años; no satisface el umbral.

## Auditoría y corrección del motor
En la rama original, `simulate()` aplicaba `cost_multiplier` a slippage y comisión, pero no al spread de entrada, salida por gap, salida temporal, ni al spread utilizado para evaluar stops/objetivos. El test `test_cost_sensitivity_always_no_better` solo comprobaba `len(normal[name]) >= 0`, por lo que era tautológico.

La rama independiente `research/fx-execution-costs-verified-20261223` ya multiplicaba el spread en entrada, gap e intrabar, pero dejaba sin multiplicar la salida temporal de 120 minutos. Esta revisión corrigió esa ruta:
`spread[k]*cost_multiplier/2`.

También se normalizó la aserción multilínea de identidad de operaciones para que sea sintaxis Python válida. El test sintético espera una diferencia de 1,05 pips al pasar de 1x a 2x en una salida temporal con spread 0,5 pip: 0,25 pip adicional por spread de entrada + 0,25 por spread de salida + 0,30 de slippage + 0,25 de comisión.

**No se ha ejecutado pytest ni CI en esta revisión.** La corrección está registrada, no certificada. La prueba sintética no sustituye un test de todas las rutas de salida ni una validación con datos históricos.

## Nueva investigación examinada: shocks de demanda y regímenes de volatilidad
Bargigli y Cifarelli (2024), *Endogenous Volatility in the Foreign Exchange Market*, Journal of Financial Econometrics 22(4), 773–807, usa transacciones interdealer EUR/USD de 2016 y un modelo Markov-switching SVAR/GARCH-DCC. Identifica tres regímenes de volatilidad y encuentra que la transmisión de información se canaliza principalmente mediante shocks de demanda. DOI: https://doi.org/10.1093/jjfinec/nbad008

Khetan y Sinagl (revisión 2023; manuscrito SSRN, no artículo revisado por pares), *Uninformed yet Consequential: Liquidity Shocks in FX Markets*, estima que shocks de volumen minorista afectan volatilidad y volumen interdealer. El instrumento empírico usa pausas de liquidación de fin de mes. https://ssrn.com/abstract=4090782

La señal económica no es “volatilidad alta = comprar/vender”: el mecanismo es demanda unilateral/flujo y restricciones de inventario. Los datos M5 BID/ASK del proyecto no contienen lado agresor, volumen minorista agregado ni profundidad del libro. Por tanto, no es posible replicar honestamente el mecanismo con tick volume o rango de vela. **No se registra una estrategia nueva de trading con reglas inventadas**; se registra esta línea como no identificable con los datos actuales.

## Datos públicos y acceso
CME anunció FX Tape+ en diciembre de 2026: agrega datos bid, offer, trade y mid de cuatro CLOB, con órdenes firmes. Es una fuente potencial para una investigación futura, pero no se ha verificado acceso/licencia ni descargado una muestra sincronizada con spot. https://www.cmegroup.com/articles/2026/unifying-fx-markets-with-fx-tape-plus.html

La afirmación de liderazgo CME frente a ICE no demuestra liderazgo CME frente a spot. Chen y Gau (2022) encuentran contribución informativa de flujos de futuros y spot; Cabrera, Wang y Yang (2009) aporta contraevidencia histórica en la que spot lidera. La hipótesis CME-spot permanece no probada.

## Reddit: contexto, no evidencia
- r/Daytrading, 6 junio 2026: autor informa que scalping intradía se deteriora con spreads, y que mean reversion/trend following no dieron ventaja en su prueba. Experiencia anecdótica: https://www.reddit.com/r/Daytrading/comments/1tyje9z
- r/algotrading, 16 julio 2026: debate sobre ejecución a ASK/BID frente a midpoint y riesgo de no ser llenado. https://www.reddit.com/r/algotrading/comments/1uyekbl

## Estado de ejecución
- Código de costes: corrección registrada en rama independiente.
- Tests: modificados, pero no ejecutados.
- Backtests nuevos BID/ASK: ninguno.
- Walk-forward nuevo: ninguno.
- Control aleatorio nuevo: ninguno.
- Resultados OOS: ninguno.

No se atribuyen resultados de rentabilidad a esta revisión. Para la siguiente fase se necesita ejecutar pytest/CI y obtener datos de order flow/quotes sincronizados si se quiere investigar shocks de demanda. No se debe sustituirlos por proxies no equivalentes.

## Decisión
Estado 0/2. Ninguna estrategia cumple evidencia independiente de >=200 operaciones OOS, expectancy neta >=+0,10R, PF >=1,20, consistencia interanual y costes dobles. Mantener solo investigación. No merge, no DEMO/LIVE y no órdenes.
