# SLS · tesis

- Grupo: cartera. Línea de tiempo con fuentes en `eventos.csv` (se actualiza sola cada día de bolsa).

## Por qué interesa
_(pendiente)_

## Qué la rompería
_(pendiente)_

## Escenarios y precio de entrada
_Escenarios copiados de `investigacion/analisis/SLS-2026-11-30.md` (cámbialos aquí si hay hechos nuevos)._

| escenario | probabilidad | precio en 12 meses | qué tiene que pasar |
|---|---|---|---|
| malo | 25 % | 5,00 $ | FDA pide otro ensayo o rechaza; vuelve a ampliar capital barato |
| normal | 45 % | 17,00 $ | Aprobación con retraso o ventas lentas; el precio sube poco desde hoy |
| bueno | 30 % | 30,00 $ | FDA aprueba en 2028, buen arranque de ventas o compra por una farmacéutica |

Tipo: normal _(pon «binaria» si todo depende de un solo hecho, p. ej. una decisión de la FDA)_

<!-- entrada:inicio -->
**Resultado de la calculadora** (`lab medio entrada`, mismo método siempre; escenarios: copiados de `investigacion/analisis/SLS-2026-11-30.md`)

1. **Valor esperado** (la media pesada por probabilidad): 25 % × 5,00 + 45 % × 17,00 + 30 % × 30,00 = **17,90 $**
2. **Regla 3 a 1** (si sale normal ganas 3 veces lo que pierdes si sale malo): (17,00 + 3 × 5,00) / 4 = 8,00 $
3. **Regla del margen** (15 % por debajo del valor esperado): 17,90 × 0,85 = 15,21 $

**Precio de entrada: ≤ 8,00 $** (el más bajo de los dos; manda la regla 3 a 1).
<!-- entrada:fin -->
