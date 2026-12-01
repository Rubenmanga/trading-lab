# Revisión de los datos de la web · 30/11/2026

**Resumen (5 líneas)**
1. Revisé las 5 secciones contra fuentes primarias (SEC, notas de las empresas, FDA). Encontré **6 tipos de error** que afectaban a **unas 25 líneas** de la web.
2. **Graves (4):** el radar daba «datos hoy» a 8 ensayos que acabaron en agosto (no solo AKBA); presentaba 6 fármacos **ya aprobados** como apuestas de todo o nada; SLS mostraba un aviso de «going concern» (riesgo de quiebra) **falso**; y «Ideas del día» seguía proponiendo PGY, AMPX y TE, ya retiradas, con niveles de REPX distintos a los de la Selección.
3. **Menores (2):** ensayos repetidos en el radar (8), y fechas que parecían firmes sin serlo (fin de ensayo como «catalizador», resultados estimados, «cierre» con la bolsa abierta, dividendo de GSL que ya no se cobra).
4. **Correcto:** cifras de caja y pérdidas de tu cartera, fechas de la Selección (BLBD 2-dic, PLAB 9-dic, GSL 3-dic, ANIP 18-dic) y fechas FDA de MLYS, DYN y QURE.
5. Todo arreglado en el dato **y en el código**, con una comprobación automática cada noche que avisa en la portada si algo no cuadra.

## Errores encontrados

| # | Dónde | Error | Gravedad | Arreglo |
|---|---|---|---|---|
| 1 | Candidatas → Fases III | 8 ensayos (AKBA, ARDX, IVVD, CLDX, SLGL, DFTX, VNDA, RCUS) salían con «datos hacia hoy» aunque terminaron en agosto | Grave | Lo arregla el cambio del radar del 30-nov; ahora dicen «ensayo terminado, sin fecha anunciada» |
| 2 | Candidatas → Fases III | 6 fármacos ya aprobados salían como «todo o nada»: AKBA (Vafseo), ARDX (Ibsrela), OGN (Vtama), PHAT (Voquezna), VRCA (Ycanth), LXRX (Inpefa) | Grave | Marcados «ya aprobado», −15 puntos y palanca 0. AKBA baja de 84 a 59. Cada noche se consulta openFDA por si falta alguno |
| 3 | Mi cartera / Noticias → SLS | Titular «8-K Disclosing Going Concern Uncertainty» marcado como importante. El enlace no lleva a ninguna noticia y ningún 8-K de SELLAS lo dice | Grave | Quitado el aviso. El programa ya no da por importante un titular sin artículo detrás |
| 4 | Candidatas → Ideas del día | Ideas escritas por la mañana con la lista vieja: PGY, AMPX, TE; REPX con entrada 39,75 frente a 41 de la Selección | Grave | El panel oculta las que ya no se siguen y avisa si los niveles no coinciden con la Selección. Mañana se escriben con la lista nueva |
| 5 | Candidatas → Fases III | 8 ensayos repetidos (CLDX, VKTX, IMUX, EYPT, XENE, VIR, BHVN y KOD salían dos veces) | Menor | Se juntan en una línea |
| 6 | Mi cartera | El calendario ponía como catalizador de SLS el fin de un ensayo (30-dic) y no enseñaba lo importante: FDA de SVRA sin fecha nueva, OPERA-01 de OLMA (1.er trimestre 2027), ASH de SLS (12-15 dic). «Cierre del 30-nov» con la bolsa abierta. Dividendo de GSL «3-dic» que solo cobra quien la tenía el 20-nov | Menor | Catalizadores comprobados a mano con fuente; fechas estimadas dicen «estimada»; precio con hora si la bolsa está abierta |

## Lo comprobado y correcto
- **SLS:** fase 3 REGAL (riesgo de muerte −41 %, p = 0,035), ampliación 13,27 M de acciones a 13 $ (172,5 M$ brutos, opción ejercida entera), caja 134,7 M$ a 30-sep. Caja ~290 M$ tras la ampliación: cálculo correcto.
- **SVRA:** la FDA no decidió el 22-nov y no hay fecha nueva (nota de Savara, 20-nov).
- **ALT:** 480 M$ de caja, pérdida 31,6 M$, reunión FDA de alcoholismo en diciembre, datos de hígado 2.º semestre 2027, fase 3 de MASH en 2029.
- **OLMA:** caja 413,8 M$, pérdida 73,6 M$, OPERA-01 en el 1.er trimestre de 2027. ⚠️ La frase «le llega hasta mediados de 2028» no aparece en su nota de resultados.
- **KURA y MAIA:** ventas de KOMZIFTI ~14 M$ (+53 %) y caja de MAIA ~21 M$ coinciden con lo publicado (fuentes secundarias).
- **Selección:** BLBD resultados 2-dic, PLAB 9-dic, GSL dividendo (pago 3-dic), ANIP oferta por Egetis hasta ~18-dic.
- **FDA con fecha:** MLYS 22-dic-2026, DYN 21-ene-2027, QURE 1-may-2027.

## Lo que no pude verificar
- **APMD 28-feb-2027:** la FDA aceptó la solicitud en julio, pero no encontré la fecha exacta en una fuente oficial.
- **Precios del día:** desde la nube no llego a Yahoo; los precios son los que guarda GitHub Actions.
- **Ranking (150 empresas) y fichas de 120 ensayos del radar:** salen de programas automáticos; revisé el método y los de arriba, no fila a fila.
- **SLS «petición a la FDA en el 1.er semestre de 2027»:** no aparece en la SEC; solo en prensa.

## Cómo no se repite
`lab medio comprobar-datos` corre cada noche y escribe `investigacion/comprobaciones.json`. Si algo no cuadra (lista y Selección con niveles distintos, «datos hoy» inventado, ensayos repetidos, fechas FDA pasadas o sin fuente, titular importante sin artículo, ideas de acciones retiradas), sale arriba en **Hoy**.

## Tabla de fuentes
| dato | valor | fuente | fecha |
|---|---|---|---|
| SLS ampliación | 13.269.231 acciones a 13 $ | https://www.sec.gov/Archives/edgar/data/1390478/000110465926130331/tm2630303d1_8k.htm | 2026-11-20 |
| SLS REGAL | HR 0,59, p = 0,035 | https://www.sec.gov/Archives/edgar/data/1390478/000110465926128825/tm2629947d1_8k.htm | 2026-11-17 |
| SLS caja | 134,7 M$ | nota de resultados 3T de SELLAS (GlobeNewswire) | 2026-11-12 |
| SVRA FDA | sin decisión, sin fecha nueva | https://investors.savarapharma.com | 2026-11-20 |
| OLMA OPERA-01 | 1.er trimestre 2027 | https://www.sec.gov/Archives/edgar/data/1750284/000119312526454403/olma-ex99_1.htm | 2026-11-10 |
| ALT caja y plazos | 480 M$ | https://ir.altimmune.com | 2026-11-12 |
| GSL dividendo | pago 3-dic, registro 20-nov | nota de resultados 3T de GSL | 2026-11-09 |
| ANIP / Egetis | aceptación hasta ~18-dic | https://www.sec.gov/Archives/edgar/data/0001023024/000110465926123446/tm2628706d1_ex99-2.htm | 2026-11-05 |
| BLBD resultados | 2-dic-2026 | nota de Blue Bird (Business Wire) | 2026-11-18 |
| PLAB resultados | 9-dic-2026 | nota de Photronics (GlobeNewswire) | 2026-11-17 |
| MLYS / DYN / QURE | 22-dic / 21-ene / 1-may | notas de Mineralys, Dyne y uniQure | 2026 |
