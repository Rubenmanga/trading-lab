# Consumo, finanzas y resto de sectores: las mejores a 12 meses (30-nov-2026)

**Resumen en 5 líneas**
1. Miré las 944 small caps del ranking diario y me quedé con las ~70 de consumo, finanzas, inmobiliario, utilities y comunicación; leí los resultados del último trimestre de 11 finalistas.
2. Con tipos subiendo y el crédito de riesgo encareciéndose, elegí empresas **con beneficios y más caja que deuda**, y descarté prestamistas y bancos con crédito flojo.
3. Las 6 elegidas, por orden: **PRDO** (universidades online), **HRTG** (seguros de hogar), **EZPW** (casas de empeño), **QNST** (anuncios de seguros), **JAKK** (juguetes) e **TILE** (moquetas de oficina).
4. Todas cotizan entre 6 y 14 veces beneficios y los analistas les ven +32 % a +69 %. Mi precio de entrada sale un 11-19 % por debajo del actual: **esperar con orden limitada**, no comprar ya.
5. Ninguna es «todo o nada». El riesgo común: que la economía de EE. UU. se enfríe más en 2027.

_Precios: cierre del viernes 27-nov-2026 (`investigacion/ranking.json`, Yahoo, actualizado 30-nov 03:27 UTC). Entrada calculada con el método fijo del repo (`medio_plazo/entrada.py`: el más bajo entre «regla 3 a 1» y «valor esperado −15 %»). Stop = entrada −13 %. No es una recomendación: es la lista para decidir tú._

**Palabras**: *PER* = cuántos años de beneficio pagas por la acción (menos = más barata). *Caja neta* = dinero en el banco menos deudas. *Stop* = precio al que vendes para cortar la pérdida. *Catalizador* = hecho con fecha que puede mover el precio.

| ticker | empresa | precio | fecha_precio | entrada_max | stop | objetivo_12m | escenario_malo | escenario_bueno | potencial_analistas_pct | n_analistas | caja_deuda | deuda_flotante | crec_ventas_pct | margen_o_fcf | valoracion | catalizador_1 (fecha) | catalizador_2 (fecha) | riesgo_principal | binaria(si/no) | conviccion(1-5) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PRDO | Perdoceo Education | 28.17 | 2026-11-27 | 25.00 | 21.75 | 34 | 22 | 40 | 56 | 1 | caja+inversiones 777 M$ / deuda ~57 M$ (alquiler-recompra) | no | 1.9 | FCF 14.7 % | PER fut. 8.5; ~45 % de la capitalización es caja | Resultados 4T-2026 (feb-2027, aprox.) | Cierre compra South University (desde abr-2027) | Regulación de ayudas federales al estudiante (fin de Grad PLUS, FTC) | no | 3 |
| HRTG | Heritage Insurance | 31.36 | 2026-11-27 | 27.50 | 23.93 | 38 | 24 | 46 | 35 | 2 | caja 532 M$ / deuda 70 M$ | no consta | 3.2 | FCF 19.9 %; ROE 35 % | PER fut. 6.1; 1.55 veces su valor en libros (20.22 $) | Resultados 4T-2026 (finales feb-2027, aprox.) | Recompras nuevas 50 M$ (desde 1-ene-2027) | Huracanes 2027 (1-jun a 30-nov) y precios de seguros bajando en Florida | no | 3 |
| EZPW | EZCORP | 24.85 | 2026-11-27 | 21.50 | 18.70 | 29 | 19 | 36 | 69 | 4 | caja 295 M$ / deuda 520 M$ | no consta en el comunicado | 33 | FCF 9.2 % | PER fut. 10.0; 1.3 veces valor en libros (~19.4 $) | Resultados 1T fiscal 2027 (2-feb-2027) | Compras de tiendas en Latinoamérica (sin fecha) | Caída del oro (margen de chatarra bajó de 29 % a 19 %) | no | 3 |
| QNST | QuinStreet | 19.05 | 2026-11-27 | 15.50 | 13.48 | 23 | 13 | 29 | 32 | 6 | caja 141.5 M$ / deuda 70 M$ | no consta | 46 | FCF 11.2 % | PER fut. 9.9 | Resultados 2T fiscal 2027 (3-feb-2027) | Resultados 3T fiscal (may-2027, aprox.) | Ciclo de anuncios de seguros de coche y la IA saltándose a los intermediarios | no | 3 |
| JAKK | JAKKS Pacific | 33.14 | 2026-11-27 | 28.00 | 24.36 | 40 | 24 | 48 | 46 | 2 | caja 45 M$ / sin deuda financiera | no hay deuda | 20 | FCF 9.4 % | PER fut. 8.8 | Resultados 4T-2026 tras la Navidad (18-feb-2027) | Películas 2027 con licencia (Sonic 4, Frozen 3) | Aranceles a juguetes de China; parte de las ventas de Navidad se adelantaron al 3T | no | 2 |
| TILE | Interface | 32.75 | 2026-11-27 | 28.25 | 24.58 | 38 | 25 | 44 | 34 | 4 | caja 81 M$ / deuda 130 M$ (0.2 veces EBITDA) | no consta | 0.6 | FCF 7.1 % | PER fut. 14.3 | Resultados 4T-2026 (finales feb-2027, aprox.) | Reorganización de ventas en Europa (2027) | Pedidos frenándose en Europa; bajó su previsión de ventas | no | 2 |

**Nota 0-100 con el criterio común** (potencial 30, solidez 25, valoración 20, catalizadores 15, riesgo 10): PRDO 70 · HRTG 68 · EZPW 66 · QNST 64 · JAKK 60 · TILE 57. Todas pasan el filtro ganar/perder ≥ 2 (entre 2.7 y 3.7).

## 1. PRDO · Perdoceo Education (universidades online: CTU, AIU, USAHS)
Gana mucho dinero y lo guarda: tiene 777 M$ en caja e inversiones para una empresa que vale 1.745 M$, casi sin deuda, y recompra acciones. Subió su previsión de beneficio de 2026 (BPA ajustado 3,15-3,19 $, +21 % sobre 2025), pero cayó un 11 % el 5-nov porque su universidad grande (CTU) dejó de crecer. A 8-9 veces beneficio y con media empresa en efectivo, el miedo a la regulación parece ya en el precio. Escenarios: malo 22 $ (Washington recorta ayudas al estudiante), normal 34 $, bueno 40 $. Ojo: solo 1 analista la sigue.

## 2. HRTG · Heritage Insurance (seguros de casa en Florida y otros estados)
Muy rentable (35 % de rentabilidad sobre su capital en el 3T) y su valor en libros subió un 43 % en un año, hasta 20,22 $. Tiene 532 M$ de caja frente a 70 M$ de deuda y aprobó 50 M$ más de recompras para 2027. Cotiza a ~6 veces beneficio porque se espera que los precios de los seguros bajen y que el beneficio caiga ~16 % en 2027. La temporada de huracanes de 2026 acaba hoy sin golpe grande; el gran riesgo es la de 2027 (junio-noviembre), dentro de los 12 meses.

## 3. EZPW · EZCORP (casas de empeño en EE. UU. y Latinoamérica)
Negocio que va **mejor cuando la gente lo pasa peor**: con el crédito más caro, más clientes empeñan objetos. Ventas +33 % y beneficio por acción +43 % en su año fiscal 2026; abrió o compró 230 tiendas netas. Cayó un 34 % desde máximos porque el oro bajó y eso recorta el margen de vender chatarra de oro, y tiene muchas posiciones cortas (29 %: inversores apostando a la baja). Deuda 520 M$ frente a 295 M$ de caja, el comunicado no dice si es a tipo fijo o variable (pendiente de comprobar en el 10-K).

## 4. QNST · QuinStreet (anuncios online que llevan clientes a aseguradoras y reformas)
Crece muchísimo: ventas +46 % y subió su previsión del año fiscal 2027 a 1.500-1.600 M$. Tiene más caja que deuda. Cotiza a ~10 veces beneficio del año que viene. Riesgos: depende de que las aseguradoras de coches sigan gastando en publicidad (va por ciclos) y de que la IA no se salte a los intermediarios como ella. Precio de entrada exigente (15,5 $) porque el escenario malo cae mucho.

## 5. JAKK · JAKKS Pacific (juguetes y disfraces con licencias: Disney, Nintendo, Sonic)
Ventas +20 % y beneficio por acción ajustado +49 % en el 3T, sin deuda y con dividendo (0,25 $ al trimestre). Barata a ~9 veces beneficio. Pero parte del beneficio vino de pagar menos impuestos, la directora financiera reconoció que algunas ventas de Navidad se adelantaron, y aún no sabe cuánto le costarán los aranceles. 2027 trae películas grandes con sus licencias.

## 6. TILE · Interface (moquetas y suelos para oficinas)
Empresa de calidad (F-score 8 de 9, deuda casi pagada) que cayó un 19 % el 6-nov al rebajar su previsión de ventas por Europa, aunque mantuvo la de beneficio. Si los pedidos en EE. UU. (+6 %) compensan a Europa, el castigo fue excesivo. Es la menos barata del grupo (PER 14) y su crecimiento está parado: convicción baja.

## Descartadas y por qué
- **OPRT, ATLC** (préstamos a clientes con poco historial): baratas (PER 5-6) pero viven de pedir prestado (deuda 6-7 veces su capital) y sus impagos son altos (11 % y pérdidas duplicadas). Con tipos y diferenciales del crédito subiendo, es lo primero que sufre.
- **CASH** (Pathward, banco): préstamos morosos 5,6 % (2 % hace un año), concentrados en un promotor de renovables.
- **AGM** (Farmer Mac): beneficio «núcleo» bajó un 11 % frente al trimestre anterior y nuevas provisiones; la acción cayó un 9 % el 6-nov.
- **Otras aseguradoras** (KINS, HIPO, AII, UVE): mismo riesgo de huracán que HRTG; me quedo con una para no concentrar.
- **Bancos regionales** (DCOM, PFBC, CASH, QCRH…): baratos (PER ~9) pero ninguno destaca y el crédito empeora.
- **MOV, LUXE, CEPU, TIGR**: pocos analistas, pérdidas o riesgo país (Argentina, China).
- **PGY**: fintech que el ranking clasifica en tecnología; la deja para ese informe.

_Límite: solo miré las del ranking (small caps hasta ~3.000 M$). Datos del 3T leídos de comunicados de prensa de cada empresa; donde la fuente es un resumen (finviz/Earnings Whispers) se dice en la tabla._

## Tabla de fuentes
| dato | valor | fuente | fecha |
|---|---|---|---|
| Precios, PER futuro, objetivo y nº de analistas, FCF | ver tabla | `investigacion/ranking.json` (Yahoo, nivel 2) | 2026-11-27 (cierre) |
| PRDO ventas 3T, BPA, previsión 2026, caja, recompras | 215,9 M$ (+1,9 %); BPA aj. 0,77 $; 2026 aj. 3,15-3,19 $; 776,9 M$ | Comunicado de Perdoceo (vía finviz.com/news/417621) | 2026-11-05 |
| PRDO caída −11 % y motivo (CTU) | −11,47 % | finviz.com/news/418143 (Earnings Whispers, intermediaria) | 2026-11-05 |
| PRDO compra South University | 130-150 M$ al cierre, desde abr-2027 | finviz.com/news/418143 (intermediaria) | 2026-11-05 |
| HRTG beneficio 3T, valor en libros, caja, deuda, recompras | 51,1 M$; 20,22 $/acc.; 532,1 M$; 70,4 M$; 50 M$ 2027 | Comunicado de Heritage (vía finviz.com/news/410656) | 2026-10-28 |
| EZPW ventas y BPA año fiscal 2026, caja, deuda | 1.694,7 M$ (+33 %); BPA aj. 2,02 $ (+43 %); 295,1 M$; 520,0 M$ | SEC 8-K EZCORP (sec.gov/Archives/edgar/data/876523/000087652326000074) | 2026-11-11 |
| EZPW margen de chatarra 19 % (antes 29 %) | 19 % | finviz.com/news/421942 (intermediaria) | 2026-11-12 |
| QNST ventas 1T fiscal 2027, previsión, caja, deuda | 416,7 M$ (+46 %); 1.500-1.600 M$; 141,5 M$; 70 M$ | Comunicado QuinStreet (Business Wire vía morningstar.com) | 2026-11-04 |
| JAKK ventas 3T, BPA, caja, dividendo | 254,2 M$ (+20 %); BPA aj. 2,68 $; 45,1 M$; 0,25 $ | Comunicado de JAKKS (vía finviz.com/news/406783) | 2026-10-22 |
| JAKK ventas adelantadas, impuestos, aranceles | — | finviz.com/news/407084 (intermediaria) | 2026-10-22 |
| TILE ventas 3T, previsión, caja, deuda | 366,7 M$ (+0,6 %); 1.440-1.455 M$; 81,1 M$; 130,2 M$ | Comunicado de Interface (vía finviz.com/news/418205) | 2026-11-06 |
| TILE caída −18,7 % | −18,72 % | finviz.com/news/418429 (intermediaria) | 2026-11-06 |
| OPRT impagos y deuda | 10,6 % anualizado; deuda/capital 6,2 | SEC 8-K Oportun (sec.gov/Archives/edgar/data/1538716/000153871626000116) | 2026-11-03 |
| ATLC pérdidas por impago | 303,5 M$ (+98 %) | Comunicado de Atlanticus (vía finviz.com/news/417876) | 2026-11-05 |
| CASH morosidad | 5,61 % | SEC 8-K Pathward (sec.gov/Archives/edgar/data/907471/000090747126000042) | 2026-10-21 |
| AGM BPA núcleo | 4,82 $ (5,40 $ en 2T) | Comunicado de Farmer Mac (vía finviz.com/news/417665) | 2026-11-05 |
| Entrada y stop | método fijo | `src/tradinglab/medio_plazo/entrada.py` | 2026-11-30 |
