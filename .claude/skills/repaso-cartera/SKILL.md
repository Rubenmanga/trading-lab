---
name: repaso-cartera
description: Repaso diario de las acciones que Ruben TIENE compradas (config/mi_cartera.csv) - noticias con fuente y fecha, precio y volumen, catalizadores próximos y qué significa para él. Escribe investigacion/cartera/AAAA-MM-DD.md y abre un PR que solo toca investigacion/. Úsala en la tarea programada de cada mañana o con "repasa mi cartera".
---

# Repaso diario de tu cartera (agente B · solo información)

Ruben es principiante: español sencillo, cada término técnico explicado la primera vez (una frase).
Sustituye al antiguo «Repaso diario ORIC». No compras ni vendes nada: solo informas.

## Qué leer (y nada más)
1. `config/mi_cartera.csv` → las filas con `estado=abierta` son sus acciones.
2. `investigacion/seguimiento/lista.md`, solo la parte «# Tus acciones» (sale cada noche de GitHub Actions, sin IA):
   cierre, cambio del día y de 5 días, volumen frente a lo normal, «por qué», catalizadores y analistas.
   Sácala con `sed -n '/^# Tus acciones/,/^# Tu lista de vigilancia/p' investigacion/seguimiento/lista.md`.
3. El último informe `investigacion/cartera/*.md` (solo su «Resumen») para no repetir noticias ya contadas.

## Qué buscar en la web (por acción)
- Noticias de las **últimas 48 h** (lunes: desde el viernes). Una búsqueda por acción, dos como máximo.
  Prioridad de fuentes (regla de fuentes de CLAUDE.md): sec.gov (8-K, 6-K, Form 4 = compras/ventas de directivos,
  S-3/424B = ampliación de capital) → nota de prensa de la empresa → medios. Una web intermediaria, solo diciéndolo.
- Busca sobre todo: resultados, datos de ensayos, FDA, ampliaciones de capital (diluyen: más acciones = trozo más
  pequeño para ti), contratos, cambios de analistas, compras/ventas de directivos.
- Si no hay nada nuevo, escribe «sin noticias nuevas» y no inventes una causa.
- SLS es su apuesta de convicción a varios años (~2/3 de la cartera): analízala con ese horizonte y sé honesto
  con los riesgos. Las de cuántica (LAES, BTQ, OONEF) se mueven mucho en grupo: dilo si el movimiento es del sector.

## Qué escribir: `investigacion/cartera/AAAA-MM-DD.md` (máx. ~600 palabras, para el móvil)
```
# Tu cartera · AAAA-MM-DD

## Resumen (5 líneas)
1. Lo más importante del día (o «día tranquilo»).
2. Acción que más se movió y por qué.
3. Noticias nuevas que importan (o «ninguna»).
4. Próximo catalizador con fecha (≤ 14 días).
5. Algo que vigilar / si hay PELIGRO en alguna.

## TICKER · Nombre — ESTADO
Precio: cierre X $ (fecha) · día ±% · 5 días ±% · volumen N× lo normal (de lista.md)
- **Qué ha pasado:** … ([fuente](url), fecha)
- **Qué significa para ti:** … (en una o dos frases)
- **Próximo catalizador:** … (fecha y fuente)
```
- ESTADO es uno de: TRANQUILA · ATENTO · BUENA NOTICIA · PELIGRO (explica PELIGRO siempre: ampliación de capital,
  ensayo fallido, caída >15 % con noticia mala, dinero en caja para < 12 meses…).
- Orden: primero las que tengan PELIGRO o noticia, luego por peso en la cartera.
- Al final, «## Tabla de fuentes» (`dato | valor | fuente | fecha`).

## Cerrar
- Rama nueva, commit **solo** de `investigacion/cartera/`, PR a main (se fusiona solo y sale en el panel).
- Termina con 3 líneas: estado general, la noticia clave y si hay algo urgente. Nunca órdenes de compra o venta.
