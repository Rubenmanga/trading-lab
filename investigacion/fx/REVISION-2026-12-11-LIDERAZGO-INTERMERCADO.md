# 2026-12-11 — Revisión crítica CME 6E: liderazgo de precios condicionado y límites de transferencia

Estado: investigación; 0/2 estrategias aprobadas. Sin backtest nuevo, sin órdenes y sin cambios en main.

## 1. Qué se comprobó en GitHub

Se leyó en la rama `feature/agente-c-forex-eurusd-demo-20261117`:
- `investigacion/fx/INFORME-2026-11-17-6-ANOS.md` (blob `c622a9197d84437e7adbd72323438450f1ea4a62`).
- `src/tradinglab/fx/research2.py` (blob `163c6dcdf6de1121e6a4ff23853e5ccaba24a06e`).

También se verificó la rama `research/fx-cme-orderflow-audit-20261210`: contiene la revisión del 10 de diciembre y está exactamente un commit por delante de la rama del PR #71, con el mismo punto de partida. No se encontró el histórico tick CME 6E ni un dataset spot institucional BID/ASK sincronizado en los archivos revisados.

El defecto de costes descrito el 10 de diciembre sigue siendo material: `cost_multiplier` no escala `spread_pips`. El spread aparece sin multiplicar en entrada, chequeo de stops/targets y salidas temporales; solo se multiplican slippage fijo y comisión. No usar la sensibilidad actual para certificar robustez a costes dobles.

## 2. Evidencia académica nueva y contradictoria

La hipótesis simple «CME 6E siempre lidera EUR/USD spot» no está justificada:

- Chen y Gau (2022), *The information effect of order flows in foreign currency futures and spot markets*, Journal of Futures Markets 42(8), 1549–1572. Con datos intradía EUR/USD y JPY/USD de futuros electrónicos y spot, encuentran que futuros dominan la formación de precios al incorporar flujos de ambos mercados; también encuentran que sorpresas de PIB, solicitudes de desempleo y NFP afectan flujos y tipos. Datos restringidos EBS/Tick Data. DOI: https://doi.org/10.1002/fut.22345
- Cabrera, Wang y Yang (2009), *Do futures lead price discovery in electronic foreign exchange markets?*, Journal of Futures Markets 29(2), 137–156. En su muestra, el spot EBS lidera de forma consistente y los futuros E-mini no aportan más que los futuros electrónicos regulares. DOI: https://doi.org/10.1002/fut.20352
- Rosenberg y Traub (2006, revisado 2008), Federal Reserve Bank of New York Staff Report 262. Encuentran que futuros y spot aportan información única, pero el mercado dominante cambia entre muestras; con datos de 2006 el spot tiene la mayor cuota de información. https://www.newyorkfed.org/research/staff_reports/sr262.html
- Li, Chen y Nguyen (2022), *Which market dominates the price discovery in currency futures?* Global Finance Journal 52. Encuentran predominio del CME frente al ICE en futuros de divisas. Esto compara dos mercados de futuros, no demuestra que CME adelante a spot minorista. DOI: https://doi.org/10.1016/j.gfj.2020.100593
- Breedon y Ranaldo (2013), *Intraday Patterns in FX Returns and Order Flow*, Journal of Money, Credit and Banking 45(5), 953–965. Documentan estacionalidad intradía y flujo asociado; no prueba que una regla contemporánea con 6E sea rentable tras costes minoristas. DOI: https://doi.org/10.1111/jmcb.12032

La lectura conjunta sugiere que el liderazgo es dependiente de la muestra, la infraestructura y el régimen. La evidencia de cuota de información no equivale a una señal ejecutable ni a una ventaja neta después de BID/ASK.

## 3. Nueva hipótesis distinta: liderazgo intermercado condicionado (LCC)

En lugar de asumir que 6E siempre anticipa spot, probar si existe una relación predictiva temporal estable en cada régimen de liquidez. Es una hipótesis de selección de mercado líder, no una repetición de indicadores M5 univariantes ni de las 96 salidas históricas.

### Datos imprescindibles
- CME 6E: trades con timestamp de exchange, precio, tamaño y agresor comprador/vendedor verificado por feed; bid/ask y profundidad opcional.
- Spot EUR/USD institucional (ideal EBS): bid/ask y trades/quotes con timestamp sincronizado. Dukascopy M5 u OHLC no bastan para identificar liderazgo a segundos.
- Normalizar contrato 6E a cotización EUR/USD, ajustar rollovers de futuros y conservar timestamps originales. Latencia y desfase de reloj medidos, no corregidos a ojo.

Si no hay ambas cintas con calidad y sincronización demostrables, no ejecutar la hipótesis ni sustituir spot institucional por tick volume.

### Regla congelada para experimento, no recomendación
1. Construir retornos mid de 1 segundo y delta agresor CME en ventanas de 60 segundos, usando solo eventos ya recibidos.
2. Al inicio de cada sesión, estimar sobre las 20 sesiones completas previas un modelo lineal regularizado de retorno spot futuro a 1–5 minutos con: delta CME rezagado, retorno 6E rezagado, retorno spot rezagado y volatilidad/spread observados. Estandarización solo con esas sesiones; no actualizar dentro de la sesión.
3. Calcular también el modelo espejo (spot → 6E). Habilitar señal únicamente si el coeficiente incremental CME→spot es positivo, el modelo mejora el error predictivo frente al modelo spot-only en validación cronológica interna y el espejo no muestra liderazgo spot→CME mayor. Si no se cumplen las tres condiciones, no operar.
4. Entrada spot solo cuando la predicción neta estimada supere 1,5 veces el coste round-trip observado en ese instante. Largo compra ASK y sale BID; corto vende BID y recompra ASK. Retraso de entrada fijo de 1 segundo tras completar la ventana; si el feed llega tarde, cancelar.
5. Stop fijo 8 pips; cierre temporal a 10 minutos; sin take-profit, sin trailing, una posición a la vez y máximo 3 operaciones por sesión. Riesgo fijo por operación, sin martingala ni escalado.
6. No se optimizan hiperparámetros en el período OOS. Si se necesita seleccionar regularización, se fija antes mediante un conjunto de desarrollo distinto y queda congelada. Ventanas de 20 sesiones no cruzan los límites de train/test; purga mínima de 120 minutos en particiones.

### Falsación y criterios
- Ablación: sin delta agresor; sin retorno 6E; solo spot; solo CME.
- Controles: señal invertida; permutación por bloques de sesión del delta; entradas aleatorias emparejadas por hora y volatilidad. Semillas y método de permutación publicados antes de abrir OOS.
- Evaluar con fills BID/ASK realmente disponibles y costes desglosados. Escenario doble multiplica spread observado, comisión y slippage por separado; no alterar los precios históricos de forma que se duplique el spread solo en el informe.
- Reportar operaciones completas, hashes de datos, reloj/latencia, esperanza neta R, PF, drawdown, IC bootstrap por semana, resultados anuales y por régimen.
- Ningún resultado de 2021–2026 de desarrollo puede contarse como confirmación independiente si se usa para escoger la hipótesis. Requerir >=200 trades OOS prospectivos por estrategia, esperanza >=+0,10R, PF >=1,20, consistencia interanual y supervivencia a costes dobles. No cambiar reglas tras mirar el OOS.

## 4. Reddit: advertencias prácticas, no evidencia de edge

- En r/OrderFlow_Trading, una discusión sobre 6E/6B describe que el footprint de futuros puede ser más limpio que el de spot, pero también que el flujo de 6E es menos profundo y que la diferencia entre futuro y spot puede volver incómoda la transferencia de niveles: https://www.reddit.com/r/OrderFlow_Trading/comments/1hckjnd/orderflow_and_future_currencies/
- En r/Daytrading se recuerda que el DOM spot suele ser la liquidez de un proveedor, no un libro consolidado; se menciona CME como alternativa centralizada y se advierte que su profundidad es menor que el mercado OTC: https://www.reddit.com/r/Daytrading/comments/1xyy1ic/where_can_you_see_the_orderbook_for_forex_trading/
- En r/OrderFlow_Trading se debate que los futuros FX representan solo una fracción del mercado global y pueden actuar más como cobertura que como líder universal: https://www.reddit.com/r/OrderFlow_Trading/comments/1mdxpjk/6e_or_m6e_on_dom_anyone/

Son testimonios anecdóticos, no resultados auditados. Refuerzan la necesidad de comprobar liderazgo por régimen y de no tratar 6E como cinta consolidada del spot.

## 5. Resultado de esta revisión

- Backtests nuevos: no ejecutados; faltan las cintas históricas sincronizadas requeridas.
- Datos BID/ASK tick verificables: no localizados en los archivos de la rama examinada.
- Costes dobles: bloqueados para certificación hasta corregir y probar el multiplicador del spread.
- Código nuevo: no añadido; no sería responsable escribir un backtester sin disponer de un esquema de datos real y verificable.
- Estrategias aprobadas: 0/2.
- Órdenes reales/demo: ninguna.
- `main`: sin cambios; no se ha fusionado ninguna rama.

La siguiente tarea de ingeniería no es buscar un parámetro más atractivo: es conseguir los dos datasets compatibles, auditar sus relojes y corregir el modelo de costes con pruebas unitarias que demuestren que cada componente se duplica exactamente una vez.
