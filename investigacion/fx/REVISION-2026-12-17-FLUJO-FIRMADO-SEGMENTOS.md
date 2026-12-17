# Revisión 2026-12-17 — auditoría BID/ASK y flujo firmado condicionado

## Alcance
Revisión crítica de la rama `feature/agente-c-forex-eurusd-demo-20261117` y del informe `INFORME-2026-11-17-6-ANOS.md`. No se repiten las 12 hipótesis M5 ni las 96 políticas de salida. Investigación exclusivamente; no se generan órdenes.

## Hallazgo reproducible en el motor actual

Archivo: `src/tradinglab/fx/research2.py`, función `simulate`.

El parámetro `cost_multiplier` **no multiplica el spread BID/ASK utilizado en los precios de ejecución**:
- Entrada: `spread[start]/2` permanece sin multiplicar.
- Valoración intrabar: `spread[k]*PIP/2` permanece sin multiplicar.
- Salida temporal/gap: `spread[k]/2` permanece sin multiplicar.
- El filtro `spread[i+1] > 1.2` tampoco cambia entre escenarios.
- Sí se multiplican el slippage de 0,15 pip y la comisión de 0,25 pip.

Por tanto, el actual escenario `cost_multiplier=2` no es un escenario de spread doble. La prueba `test_cost_sensitivity_always_no_better` no detecta el defecto: únicamente verifica nombres de estrategias y que no se lance una excepción; no compara fills, costes ni PnL.

Esto invalida cualquier afirmación basada en el motor actual de robustez a spread doble. No se ha modificado el código ni se afirma que exista una corrección ya ejecutada.

## Nueva línea no explorada en el informe: flujo firmado por segmento y régimen de liquidez

La literatura indica que el flujo de órdenes aporta información a frecuencias cortas, pero su impacto depende de la hora y de la liquidez. Una hipótesis distinta a indicadores OHLC, fixing, gaps o flujo CME agregado es separar el flujo firmado por segmento de cliente y estimar su impacto marginal condicionado por liquidez.

Fuentes:
- Berger et al., Federal Reserve IFDP 830, *Order Flow and Exchange Rate Dynamics in Electronic Brokerage System Data*: asociación entre flujo firmado y retornos EUR/USD a alta frecuencia; la relación intradía se debilita durante los períodos más activos. https://www.federalreserve.gov/econres/ifdp/order-flow-and-exchange-rate-dynamics-in-electronic-brokerage-system-data.htm
- Daníelsson, Luo y Payne (2012), *Exchange rate determination and inter-market order flow effects*: flujo intermercado y predicción a alta frecuencia, DOI https://doi.org/10.1080/1351847X.2011.601655
- Frömmel, Han y Van Gysegem, *News, Liquidity Dynamics and Intraday Jumps*: los shocks no se explican simplemente por baja liquidez; la demanda unilateral de inmediatez es relevante. https://wps-feb.ugent.be/Papers/wp_13_848.pdf
- Reddit, r/algotrading, 6 Nov 2026: un autor informa que congeló reglas, utilizó BID/ASK y flip/random controls; su propio ejemplo de ORB dio +12R en una semana pese a un backtest histórico negativo, ilustrando el riesgo de sobreinterpretar muestras cortas. https://www.reddit.com/r/algotrading/comments/1xprhrh/update_after_60_backtested_strategies_6_are_now/
- Reddit, r/Daytrading, 22 Jun 2026: discusión sobre la falta de representatividad del flujo spot OTC de un único proveedor y la imperfecta sincronía con futuros CME. https://www.reddit.com/r/Daytrading/comments/1ucdifb/orderflow_on_eurusd/

### Regla experimental congelada (no backtesteada)
Datos necesarios: transacciones EUR/USD con timestamp, precio, tamaño y lado agresor; etiqueta de segmento de cliente; cotizaciones BID/ASK sincronizadas. No sustituir por tick volume ni por DOM de un único broker.

1. Agregar cada 5 minutos el flujo firmado por segmento: financiero, corporativo y dealer/interdealer, solo si las etiquetas están disponibles y documentadas.
2. Calcular para cada segmento un z-score robusto del flujo sobre las 60 sesiones anteriores, por franja de 30 minutos; usar únicamente ventanas finalizadas.
3. Estimar con las 60 sesiones previas el impacto marginal del flujo en el retorno EUR/USD de los siguientes 5 minutos, condicionado por quintil de liquidez (realized Amihud basado en volumen negociado real, no tick count).
4. Entrada al siguiente timestamp ejecutable: largo si el flujo financiero tiene z >= 2 y su impacto condicional estimado es positivo; corto si z <= -2 y el impacto estimado es negativo. No operar si segmentos discrepan o si el intervalo de confianza del coeficiente incluye cero.
5. Stop fijo de 8 pips; cierre por stop o al cumplirse 15 minutos. Máximo una posición abierta. Sin martingala, piramidación ni dinero real.
6. Congelar el modelo y umbrales en entrenamiento; walk-forward mensual sin recalibrar usando el mes de prueba.

### Controles obligatorios
- Señal invertida.
- Aleatorización por bloques de 30 minutos preservando autocorrelación intradía.
- Permutación de etiquetas de segmento.
- Modelo sin segmentación y modelo sin estado de liquidez.
- Retraso de entrada de una barra (5 minutos).
- Costes normales y dobles, con universo de señales idéntico entre escenarios; solo deben cambiar fills/costes.
- Separación temporal purgada de al menos 15 minutos en fronteras.
- Informe anual y agregado OOS; no promoción por un único año.

## Disponibilidad de datos y ejecución
En esta revisión no se han obtenido datos transaccionales segmentados ni ticks BID/ASK sincronizados. No se ejecutó backtest nuevo, pytest ni walk-forward. No se han creado resultados numéricos ni se afirma rentabilidad. Los datos M5 existentes no permiten reconstruir lado agresor, segmento de cliente ni secuencia de fills.

## Umbrales de aprobación inalterados
Dos estrategias distintas, cada una con >=200 operaciones OOS, esperanza neta >= +0,10R, PF >=1,20, consistencia interanual y supervivencia a costes dobles. Replicación independiente requerida. Máxima duración 120 minutos. Ninguna estrategia aprobada: 0/2.

## Seguridad operativa
Sin órdenes, sin dinero real, sin merge a main y sin cambios a la rama del PR.