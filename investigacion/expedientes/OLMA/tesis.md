# OLMA · tesis

- Grupo: cartera. Línea de tiempo con fuentes en `eventos.csv` (se actualiza sola cada día de bolsa).

## Por qué interesa
_(pendiente)_

## Qué la rompería
_(pendiente)_

## Escenarios y precio de entrada
_Escenarios copiados de `investigacion/analisis/OLMA-2026-11-30.md` (cámbialos aquí si hay hechos nuevos)._

| escenario | probabilidad | precio en 12 meses | qué tiene que pasar |
|---|---|---|---|
| malo | 35 % | 3,00 $ | OPERA-01 falla |
| normal | 20 % | 8,00 $ | Resultado positivo pero justo frente a la competencia |
| bueno | 45 % | 15,00 $ | OPERA-01 positivo y claro |

Tipo: normal _(pon «binaria» si todo depende de un solo hecho, p. ej. una decisión de la FDA)_

<!-- entrada:inicio -->
**Resultado de la calculadora** (`lab medio entrada`, mismo método siempre; escenarios: copiados de `investigacion/analisis/OLMA-2026-11-30.md`)

1. **Valor esperado** (la media pesada por probabilidad): 35 % × 3,00 + 20 % × 8,00 + 45 % × 15,00 = **9,40 $**
2. **Regla 3 a 1** (si sale normal ganas 3 veces lo que pierdes si sale malo): (8,00 + 3 × 3,00) / 4 = 4,25 $
3. **Regla del margen** (15 % por debajo del valor esperado): 9,40 × 0,85 = 7,99 $

**Precio de entrada: ≤ 4,25 $** (el más bajo de los dos; manda la regla 3 a 1).
<!-- entrada:fin -->
