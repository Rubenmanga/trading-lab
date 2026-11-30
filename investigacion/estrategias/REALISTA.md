# ¿Qué da dinero de verdad? · 2026-11-30

**Resumen**

1. **Corto del hueco en papel**: +0,23 R por operación, +25,8 % al año arriesgando 0,5 % por operación. Con el coste real del diferencial: +0,22 R. La ventaja existe y aguanta fuera de muestra (2022-hoy: +0,21 R).
2. **Pero casi toda esa ganancia está en acciones que un minorista no puede vender en corto.** Solo las fáciles de pedir prestadas: +0,07 R (stop 15 %), unas 48 al año → +1,7 % al año.
3. **Mejora probada: stop del 10 %** en vez del 15 %: en las que sí se pueden cortar sube a +0,18 R (dentro +0,22 R, fuera +0,16 R) → +4,3 % al año. Margen de error amplio: aún sin seguridad.
4. **El bot real**: 5 días, 7 candidatas, 3 descartadas porque eToro no deja corto, 0 operaciones. Confirma el punto 2.
5. **Lo más sólido para ganar dinero es lo aburrido**: cartera de small caps baratas (agente B, «solo valoración») +13,9 % al año frente a +8,6 % del índice IWM, cambiando 20 empresas cada trimestre. Está inflado por las empresas que quebraron y no salen en los datos.

## Corto del hueco: del papel a la realidad

| | Escenario | Ops | Al año | R medio | Margen 95 % | 2016-21 | 2022-hoy | % al año* | Peor caída* |
|---|---|---|---|---|---|---|---|---|---|
| 🟢 | Como el bot, costes del estudio | 2176 | 201 | +0,23 R | +0,17 R a +0,29 R | +0,24 R | +0,23 R | +25,8 % | -11,3 % |
| 🟢 | Como el bot, con el coste real del diferencial | 2176 | 201 | +0,22 R | +0,16 R a +0,28 R | +0,22 R | +0,21 R | +23,7 % | -11,5 % |
| 🟡 | Solo las que se pueden vender en corto (stop 15 %) | 518 | 48 | +0,07 R | -0,03 R a +0,18 R | +0,09 R | +0,07 R | +1,7 % | -10,1 % |
| 🟡 | Solo las que se pueden vender en corto, stop 10 % | 518 | 48 | +0,18 R | +0,05 R a +0,32 R | +0,22 R | +0,16 R | +4,3 % | -10,6 % |
| 🟢 | Solo las difíciles de pedir prestadas (stop 15 %) | 1730 | 160 | +0,25 R | +0,18 R a +0,32 R | +0,28 R | +0,23 R | +21,5 % | -9,8 % |
| 🟢 | Difíciles pagando un localizador del 2 % | 1730 | 160 | +0,12 R | +0,05 R a +0,18 R | +0,15 R | +0,10 R | +9,2 % | -11,4 % |
| 🔴 | Difíciles pagando un localizador del 4 % | 1730 | 160 | -0,02 R | -0,09 R a +0,05 R | +0,02 R | -0,03 R | -1,8 % | -32,4 % |
| 🟢 | Mejora: precio ≥ 5 $, stop 10 % | 1631 | 151 | +0,32 R | +0,23 R a +0,41 R | +0,33 R | +0,32 R | +26,6 % | -9,3 % |
| 🟡 | Mejora + solo las que se pueden vender en corto | 358 | 33 | +0,21 R | +0,04 R a +0,38 R | +0,22 R | +0,19 R | +3,4 % | -8,2 % |
| 🟢 | Reglas actuales del bot (stop 10 %) | 2176 | 201 | +0,26 R | +0,18 R a +0,34 R | +0,28 R | +0,24 R | +28,4 % | -15,0 % |

\* Arriesgando el 0,5 % de la cuenta en cada operación (si salta el stop se pierde ese 0,5 %), interés compuesto.

**Por qué las difíciles no sirven**: para vender en corto hay que pedir prestada la acción. En las que acaban de subir un 50-100 % casi nadie las presta; los brókers que lo consiguen cobran un «localizador» que suele ser del 1 al 5 % del importe *por día*. Con un 4 % la ventaja desaparece (ver la tabla).

## Agente B: carteras de 20 small caps (cambio cada trimestre, 0,5 % de coste por operación)

| Estrategia | Al año | Peor caída | Universo | IWM | Trimestres que gana al universo |
|---|---|---|---|---|---|
| Solo valoración (empresas baratas) | +13,9 % | -38,7 % | +9,7 % | +8,6 % | 56 % |
| Nota completa del ranking | +10,2 % | -36,7 % | +9,7 % | +8,6 % | 54 % |
| Solo solidez (balance) | +7,3 % | -24,3 % | +9,7 % | +8,6 % | 48 % |
| Solo calidad | +5,3 % | -51,4 % | +9,7 % | +8,6 % | 48 % |
| Solo momentum | -1,0 % | -79,6 % | +9,7 % | +8,6 % | 38 % |

Ojo: cada año desaparece de media el 9 % de las empresas de este tamaño (compras y quiebras) y no están en estos datos. Las baratas quiebran más, así que «solo valoración» sale algo mejor de lo que fue.

## Límites (léelos)

- «Se puede vender en corto» usa la lista de Alpaca de **hoy**, no la de cada día del pasado. Las acciones que dejaron la bolsa cuentan como difíciles.
- El coste del diferencial es un supuesto prudente por tramos de precio, no un dato medido orden a orden.
- Velas de 1 minuto: dentro del minuto se supone lo peor. El estudio cerraba a las 15:55; el bot cierra a las 15:45.
- Pasado ≠ futuro. Todo esto es para la **cuenta demo**.

_Generado el 2026-11-30 con `lab laboratorio realista`. Datos: 2016-01-19 a 2026-11-13._
