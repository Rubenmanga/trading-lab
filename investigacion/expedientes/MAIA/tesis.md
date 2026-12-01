# MAIA · tesis

- Grupo: cartera. Línea de tiempo con fuentes en `eventos.csv` (se actualiza sola cada día de bolsa).

## Por qué interesa
_(pendiente)_

## Qué la rompería
_(pendiente)_

## Escenarios y precio de entrada
_Escenarios copiados de `investigacion/analisis/MAIA-2026-11-30.md` (cámbialos aquí si hay hechos nuevos)._

| escenario | probabilidad | precio en 12 meses | qué tiene que pasar |
|---|---|---|---|
| malo | 35 % | 0,40 $ | Ampliación muy barata o datos flojos |
| normal | 45 % | 1,00 $ | Amplía capital y sigue esperando |
| bueno | 20 % | 3,00 $ | Buen análisis intermedio de supervivencia en 2027 |

Tipo: normal _(pon «binaria» si todo depende de un solo hecho, p. ej. una decisión de la FDA)_

<!-- entrada:inicio -->
**Resultado de la calculadora** (`lab medio entrada`, mismo método siempre; escenarios: copiados de `investigacion/analisis/MAIA-2026-11-30.md`)

1. **Valor esperado** (la media pesada por probabilidad): 35 % × 0,40 + 45 % × 1,00 + 20 % × 3,00 = **1,19 $**
2. **Regla 3 a 1** (si sale normal ganas 3 veces lo que pierdes si sale malo): (1,00 + 3 × 0,40) / 4 = 0,55 $
3. **Regla del margen** (15 % por debajo del valor esperado): 1,19 × 0,85 = 1,01 $

**Precio de entrada: ≤ 0,55 $** (el más bajo de los dos; manda la regla 3 a 1).
<!-- entrada:fin -->
