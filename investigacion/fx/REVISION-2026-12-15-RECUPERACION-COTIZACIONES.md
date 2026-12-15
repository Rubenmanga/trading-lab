# Revisión 2026-12-15 — recuperación de cotizaciones tras shocks de liquidez

## Estado ejecutivo

- Estrategias aprobadas: **0/2**.
- No se ejecutó ningún backtest nuevo: el histórico documentado para el agente es M5 OHLC BID/ASK con spread agregado; no basta para reconstruir secuencias de cotizaciones, profundidad ni agresor de operaciones.
- Auditoría adicional: la primera corrección del 14-12 aún permitía que el estrés de costes cambiase el universo de operaciones, porque el spread multiplicado se reutilizaba en los filtros de elegibilidad (spread máximo y relación stop/spread). En esta rama se separa el spread base del spread de ejecución: la elegibilidad queda fija y solo cambian los precios/costes. El test usa spread base de 0,8 pips para detectar que el escenario doble no descarte la operación. El test todavía no se ha ejecutado. No hay ejecuciones de Actions asociadas a la rama anterior (runs filtrados: 0).
- Esta revisión crea una rama documental independiente. No modifica PR #71, su rama, ni main; no envía órdenes.

## Hipótesis nueva: continuación después de recuperación de cotizaciones

Mecanismo a contrastar: un shock de liquidez ensancha temporalmente el spread; una vez que el spread se normaliza y la frecuencia de actualización de cotizaciones se recupera, el movimiento de precio asociado al shock podría continuar con menor fricción de ejecución. La señal no usa volumen de ticks como si fuera volumen negociado ni inventa un libro consolidado spot.

### Reglas congeladas para un estudio exploratorio (no optimizar sobre OOS)

1. Instrumento de señal: cotizaciones EUR/USD BID y ASK de un único proveedor identificado; conservar timestamps originales y secuencia de actualizaciones.
2. Mid = (bid + ask)/2; spread = ask - bid. Calcular en tiempo de evento, no interpolar cotizaciones ausentes.
3. Definir baseline causal por hora del día con las 20 sesiones completas anteriores. Umbral de shock: spread supera percentil 99 del baseline de esa hora.
4. Evento elegible cuando, dentro de los siguientes 5 minutos, spread vuelve por debajo del percentil 60 y el número de actualizaciones bid/ask por segundo vuelve al menos a la mediana del baseline. Una sola entrada por evento.
5. Dirección: signo del retorno mid de los 60 segundos anteriores al shock. Largo si positivo, corto si negativo. Si el retorno es cero, no operar.
6. Entrada: primera cotización ejecutable posterior a la confirmación; largo al ask y corto al bid. No usar midpoint como fill.
7. Salida: primer toque de stop fijo de 8 pips, objetivo fijo de 8 pips o cierre temporal a los 10 minutos; cierre ejecutable al lado opuesto del spread. Si stop y objetivo aparecen en el mismo intervalo sin ticks suficientes para ordenar el evento, aplicar stop primero.
8. Una operación abierta como máximo; no solapar eventos. No operar durante publicaciones macroeconómicas de alto impacto, con calendario archivado tal como se conocía en el momento, ni durante rollover. Las exclusiones se fijan antes de OOS.
9. Sin martingala, sin piramidación, sin dinero real.

### Controles y falsación

- Baseline sin filtro de recuperación, misma dirección y misma salida.
- Señal invertida en los mismos eventos.
- Entradas aleatorias emparejadas por hora, percentil de spread y volatilidad, con al menos 1.000 semillas.
- Placebo: desplazar los timestamps de confirmación +/− 5 minutos sin alterar el conjunto de eventos.
- Separación cronológica: desarrollo 2021–2023; validación walk-forward 2024–2025; test final intacto 2026. Si los datos tick completos no cubren todos esos años, no se sustituuyen por M5 ni se declara validación equivalente.
- Congelar reglas antes de abrir cada segmento. No retocar parámetros para rescatar el test final.
- Calcular resultados netos en R, PF, drawdown, número de operaciones, exposición y bootstrap por bloques de sesión/día.
- Ejecutar costes normales y dobles multiplicando por dos spread efectivo, comisión y slippage. Publicar también distribución de spread y slippage; no suponer que un único spread fijo representa el evento.
- Requisito para consideración: >=200 operaciones OOS, esperanza neta >=+0,10R, PF >=1,20, consistencia interanual y supervivencia a costes dobles. La hipótesis solo podrá ser una de dos estrategias distintas y debe replicarse con un segundo proveedor independiente.

## Por qué no se implementa VPIN como señal

Easley, López de Prado y O'Hara (2012) definen VPIN a partir de desequilibrio de volumen y clasificación de compras/ventas. Esa información no existe en el feed M5 OHLC/spread del repositorio. Además, Andersen y Bondarenko (2015) cuestionan la capacidad de VPIN para identificar toxicidad y muestran que la clasificación de volumen puede generar una relación espuria con volatilidad. Por tanto, no se sustituye el volumen real por tick volume ni se presenta VPIN aproximado como dato observado.

## Evidencia consultada

1. Huang, O'Neill, Ranaldo y Yu, FCA Occasional Paper 63 (2023; actualizado 03-06-2026): HFT y dealers muestran resiliencia distinta ante shocks amplios y anuncios programados; datos de FX spot institucional, no una estrategia minorista transferible. https://www.fca.org.uk/publications/occasional-papers/op-63-hfts-dealer-banks-liquidity-fx-trading
2. Easley, López de Prado y O'Hara (2012), *Flow Toxicity and Liquidity in a High-frequency World*, Review of Financial Studies 25(5), 1457–1493. Requiere operaciones clasificadas por lado y volumen. https://doi.org/10.1093/rfs/hhs053
3. Andersen y Bondarenko (2015), *Assessing Measures of Order Flow Toxicity and Early Warning Signals for Market Turbulence*, Review of Finance 19(1), 1–54. Objeciones metodológicas a VPIN/BVC y errores de clasificación. https://doi.org/10.1093/rof/rfu041
4. Daníelsson y Payne (2012), *Liquidity determination in an order-driven market*, European Journal of Finance 18(9), 799–821. Usa información de libro de órdenes; no puede replicarse con OHLC. https://doi.org/10.1080/1351847X.2011.601654

## Contraste comunitario (Reddit, evidencia anecdótica)

- r/metatrader, 17–18 noviembre 2026: se recuerda que spot FX no tiene libro consolidado; DOM de bróker solo representa su pool, mientras CME 6E tiene cinta centralizada pero no cubre todo el spot. https://www.reddit.com/r/metatrader/comments/1xyy1w8/where_can_you_see_the_orderbook_for_forex_trading/
- r/Daytrading, 22 junio 2026: usuarios destacan que footprint spot depende del proveedor y que 6E no replica perfectamente todo el mercado spot. https://www.reddit.com/r/Daytrading/comments/1ucdifb/orderflow_on_eurusd/
- Estas opiniones solo ayudan a enumerar limitaciones de datos; no validan la regla ni prueban rentabilidad.

## Requisitos de datos para desbloquear la prueba

- Tick bid/ask con timestamps de alta resolución y actualizaciones de ambos lados, mínimo proveedor documentado y huecos auditados.
- Comisiones y slippage reales o estimados de forma conservadora por franja y régimen.
- Segundo proveedor independiente para réplica.
- Calendario macro histórico con vintages disponibles en tiempo real para excluir eventos sin look-ahead.

## Auditoría del repositorio y decisión

El informe `investigacion/fx/INFORME-2026-11-17-6-ANOS.md` permanece como referencia de las 12 hipótesis y 96 pruebas ya descartadas. No se repiten aquí. La rama `research/fx-cost-audit-liquidity-state-20261214` está tres commits por delante de la rama del PR #71. Esta rama actual añade el protocolo nuevo y corrige un segundo problema de comparabilidad: al duplicar costes, los filtros basados en spread no deben reducir la muestra. El test sintético ahora usa 0,8 pips y exige igual número de operaciones a coste normal y doble, además de PnL inferior en el escenario estresado. El código y el test están registrados, pero no se ha ejecutado pytest ni CI.

**Resultado: 0/2 aprobadas.** La nueva hipótesis queda en estado de diseño, no de backtest. No hay evidencia para avisar de éxito, habilitar demo/live ni promocionar estrategia alguna.


## Cambio adicional en esta rama (15-12)

- `simulate()` conserva `base_spread` para reglas de elegibilidad y usa `spread = base_spread * cost_multiplier` solo para la ejecución. También usa el spread base en el filtro de viabilidad stop/spread, de modo que el universo de señales y trades candidatos no cambia al comparar multiplicadores.
- `test_doubled_spread_is_applied_to_execution_costs` eleva el spread sintético base a 0,8 pips y comprueba que ambas simulaciones conservan la misma operación; el escenario doble debe producir menor PnL y menor R.
- Esto es una corrección de comparabilidad del test de costes, no una estrategia ni evidencia de edge. El test no se ha ejecutado en esta sesión.
