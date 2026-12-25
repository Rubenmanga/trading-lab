# Revisión EUR/USD — 25-12-2026
## Auditoría del estrés de spread y nueva hipótesis de apertura de sesiones locales

Base exacta: `feature/agente-c-forex-eurusd-demo-20261117`.
Esta rama es investigación aislada. No modifica PR #71 ni `main`.

## 1. Auditoría del código actual

Archivos leídos directamente en GitHub:
- `src/tradinglab/fx/research2.py`
- `tests/test_fx_research2.py`
- `investigacion/fx/INFORME-2026-11-17-6-ANOS.md`

El informe de 17-11-2026 ya contiene 12 hipótesis negativas, seis variantes M15 y 96 variantes de salida. No se repiten aquí.

### Defecto reproducible en la rama original

En `simulate()`:
- La entrada usa `spread[start]/2` sin `cost_multiplier`.
- El cierre por gap usa `spread[k]/2` sin `cost_multiplier`.
- El cierre temporal `k == start+24` usa `spread[k]/2` sin `cost_multiplier`.
- El chequeo intrabar de stop/target usa `half=spread[k]*PIP/2` sin multiplicador.
- Slippage y comisión sí se multiplican.
- Los filtros de elegibilidad usan el spread de referencia y deben permanecer invariantes en estrés de costes.

### La corrección del 23-12-2026 sigue incompleta

La rama `research/fx-execution-costs-verified-20261223` corrige entrada, gap e intrabar, pero deja sin corregir la salida temporal de 120 minutos. El test añadido `test_cost_multiplier_doubles_spread_and_preserves_trade_identity` fuerza precisamente una salida temporal y espera una diferencia de 1,05 pips.

Con spread 0,5 pip y multiplicador 1→2, la diferencia real del camino temporal implementado es:
- spread adicional de entrada: 0,25 pip;
- spread adicional de salida temporal: 0,00 pip (defecto);
- slippage adicional total: 0,30 pip;
- comisión adicional: 0,25 pip;
- total actual: 0,80 pips, no 1,05.

Por tanto, el test debería fallar si se ejecuta. No se afirma que pytest haya sido ejecutado. Además, el test heredado `test_cost_sensitivity_always_no_better` sigue siendo vacuo: `len(...) >= 0` no verifica sensibilidad, identidad ni empeoramiento.

No se modificó el motor en esta revisión; se registra el defecto para evitar otra afirmación de corrección no demostrada.

## 2. Nueva hipótesis: sesgo de retorno en las primeras dos horas de la sesión local

### Base académica

Breedon y Ranaldo, *Intraday Patterns in FX Returns and Order Flow*, Swiss National Bank Working Paper 2011-04 (publicado 23-03-2011):
https://www.snb.ch/en/publications/research/working-papers/2011/working_paper_2011_04

El estudio usa datos EBS de 1997–2007. Encuentra que las divisas tienden a depreciarse durante sus propias horas de negociación y apreciarse fuera de ellas. Para EUR/USD comunica Sharpe 1,3 en la sesión europea corta y 0,9 en la sesión USD larga, con cotizaciones firmes bid/ask de EBS y costes incluidos. Es evidencia institucional histórica, no prueba de persistencia en Dukascopy 2021–2026.

El paper define la sesión europea aproximadamente 07:00–15:00 local y la estadounidense 08:00–16:00 Nueva York. La regla publicada completa excede el límite de 120 minutos; por eso NO se copia como estrategia admisible.

### Regla nueva preregistrada (adaptación no publicada, sin resultados)

Dos subestrategias separadas, cada una con una sola entrada diaria como máximo:
1. **EUR-session-open:** vender EUR/USD al primer open M5 no anterior a 07:00 Europe/London; cerrar exactamente tras 24 barras M5 (120 minutos). Solo días laborables.
2. **USD-session-open:** comprar EUR/USD al primer open M5 no anterior a 08:00 America/New_York; cerrar exactamente tras 24 barras M5 (120 minutos). Solo días laborables.

No hay stop/TP optimizados: salida temporal fija de 120 minutos para aislar el efecto de sesión y evitar repetir las 96 variantes de salida. No se añade filtro por volatilidad, noticias, tendencia ni spread salvo límite operativo predefinido por disponibilidad de cotización. Una posición por ventana; sin solapamiento ni martingala.

**Advertencia de diseño:** la dirección se deriva del efecto de depreciación de la moneda local durante sus horas propias: short EUR durante sesión EUR; long EUR/USD durante sesión USD. Las dos ventanas se evalúan como estrategias distintas, no se combinan para inflar resultados.

### Plan de validación congelado

- Datos: BID y ASK M5 históricos de Dukascopy; no midpoint.
- Ejecución: comprar ASK/vender BID en entrada y salida; slippage 0,15 pip por lado y comisión 0,25 pip por operación, como baseline del informe existente; escenario 2x duplica spread, slippage y comisión.
- Desarrollo: 2021–2023. Validación intacta: 2024–2025. Diagnóstico posterior: 2026.
- Walk-forward: ventanas expansivas anuales, parámetros invariables; no se reajusta la dirección ni el horario.
- Controles: dirección invertida por cada ventana; entrada aleatoria emparejada por día y sesión; placebo a las 2 horas del inicio de cada sesión; permutación de etiquetas de sesión por día.
- Se conserva identidad de operaciones entre costes 1x/2x; solo cambia el precio ejecutado.
- Requisito mínimo: 200 operaciones OOS por estrategia, esperanza neta >=+0,10R, PF >=1,20, positividad por año y robustez a 2x. Si la frecuencia disponible no alcanza 200, no se rebaja el requisito.

### Viabilidad de muestra

Hay hasta aproximadamente 250 sesiones EUR y 250 sesiones USD por año, por lo que la frecuencia puede producir >200 operaciones OOS en un bloque de dos años. Esto es solo un máximo teórico de calendario, no un recuento de operaciones válidas ni un resultado.

## 3. Contraste comunitario

- Reddit, discusión sobre validación de una estrategia: https://www.reddit.com/r/algotrading/comments/1n9bi1u
  Comentarios recomiendan walk-forward, intervalos de confianza, controles aleatorios y spread variable comprando ask/vendiendo bid. Opiniones comunitarias, no evidencia de edge.
- Reddit, costes BID/ASK y slippage: https://www.reddit.com/r/algotrading/comments/zivzzd
  Los participantes destacan que la latencia y la falta de cotizaciones incrementales pueden invalidar fills optimistas.

## 4. Estado de ejecución

No se ejecutó pytest ni backtest en esta revisión. El workflow `.github/workflows/fx-investigacion-plurianual.yml` limita el trigger push a la rama original del Agente C y su matriz actual evalúa las 12 hipótesis existentes; no hay un runner conectado aquí para ejecutar localmente el proyecto ni se dispone de una acción de dispatch en esta sesión. El repositorio sí documenta descarga de BID/ASK vía Dukascopy en GitHub Actions, pero no se afirma que se haya descargado o procesado una nueva muestra.

No se fabricaron resultados, operaciones ni métricas. No se enviaron órdenes ni se habilitó DEMO/LIVE.

## 5. Decisión

Estado de aceptación: **0/2**.
- La hipótesis de sesión local es nueva respecto de las 12 hipótesis y 96 políticas descritas en el informe base.
- La adaptación a 120 minutos no está validada y puede no conservar el resultado del paper original.
- La rama de corrección del 23-12 no supera todavía su propia prueba de coste temporal por el defecto descrito.
- No hay evidencia OOS, PF, esperanza neta, consistencia anual ni robustez doble para ninguna de las dos ventanas.

No mergear. No operar. No promover por un único resultado positivo.
