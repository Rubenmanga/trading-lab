# Backtest de lecturas de fase 3 · 2026-11-30

**Resumen en 5 líneas**
1. 26 de 28 casos con precios: 19 éxitos y 7 fracasos.
2. Día de la noticia: éxito +118,5 % (mediana), fracaso -72,0 %.
3. Subida previa (60 sesiones antes): éxitos +3,5 %, fracasos -16,2 %. Comprar meses antes y vender la víspera no da una ganancia clara en esta muestra.
4. Aguantar desde 60 sesiones antes: con 50 % de acierto, valor esperado +29,9 %; con 60 %, +49,8 %. Hace falta acertar más del 35 % para no perder.
5. ⚠️ Muestra pequeña y elegida de memoria (más éxitos famosos que fracasos; Yahoo no tiene las que quebraron): la realidad es peor.

## Cada caso

| ticker | fecha | resultado | día | 60 ses. antes | aguantar 60→día | 20 ses. después | fármaco / ensayo |
|---|---|---|---|---|---|---|---|
| SMMT | 2026-11-30 | positivo | +84,8 % | -27,2 % | +34,5 % | — | ivonescimab / fase 3 pulmón |
| SLS | 2026-11-17 | positivo | +156,4 % | -51,7 % | +23,9 % | — | galinpepimut-S / REGAL |
| CGON | 2026-11-06 | positivo | +17,3 % | -15,8 % | -1,3 % | — | cretostimogene / BOND-003 |
| PRAX | 2025-10-16 | positivo | +183,7 % | +3,5 % | +193,6 % | +9,4 % | ulixacaltamide / Essential3 |
| CELC | 2025-07-28 | positivo | +167,2 % | +22,7 % | +227,9 % | +33,9 % | gedatolisib / VIKTORIA-1 |
| CMPS | 2025-06-23 | positivo ⚠️ | -49,2 % | +50,8 % | -23,5 % | +88,1 % | COMP360 / COMP005 |
| SPRO | 2025-05-28 | positivo | +244,6 % | -12,1 % | +202,8 % | +23,4 % | tebipenem / PIVOT-PO |
| PRTA | 2025-05-27 | negativo | -30,4 % | -56,5 % | -69,7 % | +30,8 % | birtamimab / AFFIRM-AL |
| NMRA | 2025-01-02 | negativo | -81,4 % | -28,2 % | -86,7 % | -5,6 % | navacaprant / KOASTAL-1 |
| SAVA | 2024-11-25 | negativo | sin precios en Yahoo | | | | simufilam / RETHINK-ALZ |
| SRRK | 2024-10-07 | positivo | +362,0 % | -16,9 % | +283,9 % | -19,3 % | apitegromab / SAPPHIRE |
| FULC | 2024-09-12 | negativo | -61,1 % | +18,8 % | -53,8 % | -4,9 % | losmapimod / REACH |
| VRDN | 2024-09-10 | positivo | +32,1 % | +12,1 % | +48,1 % | +24,8 % | veligrotug / THRIVE |
| ATHA | 2024-09-03 | negativo | sin precios en Yahoo | | | | fosgonimeton / LIFT-AD |
| INSM | 2024-05-28 | positivo | +118,5 % | -20,6 % | +73,4 % | +43,5 % | brensocatib / ASPEN |
| CYTK | 2023-12-27 | positivo | +82,5 % | +55,2 % | +183,2 % | -0,8 % | aficamten / SEQUOIA-HCM |
| BBIO | 2023-07-17 | positivo | +75,9 % | +20,3 % | +111,5 % | -1,5 % | acoramidis / ATTRibute-CM (final) |
| GERN | 2023-01-04 | positivo | +32,9 % | +6,2 % | +41,2 % | +4,7 % | imetelstat / IMerge |
| MDGL | 2022-12-19 | positivo | +268,1 % | +2,1 % | +275,8 % | +27,5 % | resmetirom / MAESTRO-NASH |
| NKTR | 2022-03-14 | negativo | -60,9 % | -16,2 % | -67,2 % | +34,6 % | bempegaldesleukina / PIVOT IO-001 |
| BBIO | 2021-12-27 | negativo | -72,0 % | -14,7 % | -76,1 % | -9,9 % | acoramidis / ATTRibute-CM (12 meses) |
| KRYS | 2021-11-29 | positivo | +121,7 % | -35,2 % | +43,6 % | -20,9 % | B-VEC / GEM-3 |
| CRBP | 2020-09-08 | negativo | -75,9 % | +38,1 % | -66,7 % | -45,7 % | lenabasum / RESOLVE-1 |
| MCRB | 2020-08-10 | positivo | +389,2 % | -1,5 % | +382,0 % | +3,1 % | SER-109 / ECOSPOR III |
| AXSM | 2019-12-16 | positivo | +70,5 % | +71,0 % | +191,6 % | +13,6 % | AXS-05 / GEMINI |
| AUPH | 2019-12-05 | positivo | +78,8 % | +28,3 % | +129,4 % | +37,9 % | voclosporina / AURORA |
| AMRN | 2018-09-24 | positivo | +314,7 % | +8,7 % | +350,9 % | +59,6 % | icosapent etilo / REDUCE-IT |
| VTVT | 2018-04-10 | negativo | -78,1 % | -41,7 % | -87,2 % | +142,3 % | azeliragon / STEADFAST |

⚠️ = el precio se movió al revés de lo esperado (p. ej. datos «positivos» que decepcionaron).

## Fuentes

- Precios: cierres diarios ajustados de Yahoo Finance (descargados por GitHub Actions).
- Fechas y resultados: notas de prensa de cada empresa; la fecha apuntada es aproximada y el programa toma el mayor movimiento en ±6 sesiones (columna «fecha»).
