# KURA · tesis

- Grupo: cartera. Línea de tiempo con fuentes en `eventos.csv` (se actualiza sola cada día de bolsa).

## Por qué interesa
_(pendiente)_

## Qué la rompería
_(pendiente)_

## Escenarios y precio de entrada
_Escenarios copiados de `investigacion/analisis/KURA-2026-11-30.md` (cámbialos aquí si hay hechos nuevos)._

| escenario | probabilidad | precio en 12 meses | qué tiene que pasar |
|---|---|---|---|
| malo | 20 % | 5,00 $ | Ventas se estancan; más dilución |
| normal | 45 % | 9,00 $ | Crecimiento más lento por la competencia |
| bueno | 35 % | 14,00 $ | Ventas siguen +30-50 % por trimestre y buenos datos en ASH |

Tipo: normal _(pon «binaria» si todo depende de un solo hecho, p. ej. una decisión de la FDA)_

<!-- entrada:inicio -->
**Resultado de la calculadora** (`lab medio entrada`, mismo método siempre; escenarios: copiados de `investigacion/analisis/KURA-2026-11-30.md`)

1. **Valor esperado** (la media pesada por probabilidad): 20 % × 5,00 + 45 % × 9,00 + 35 % × 14,00 = **9,95 $**
2. **Regla 3 a 1** (si sale normal ganas 3 veces lo que pierdes si sale malo): (9,00 + 3 × 5,00) / 4 = 6,00 $
3. **Regla del margen** (15 % por debajo del valor esperado): 9,95 × 0,85 = 8,46 $

**Precio de entrada: ≤ 6,00 $** (el más bajo de los dos; manda la regla 3 a 1).
<!-- entrada:fin -->
