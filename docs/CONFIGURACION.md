# Configuración en 10 minutos (desde el móvil)

**Resumen**
1. Las claves van como **secretos de GitHub**, nunca en archivos del repo (es público).
2. Todo opera en **demo**: eToro demo (corto del hueco) y Alpaca paper (laboratorio).
3. Los **topes de pérdida** están en `config/riesgo.yaml` y los aplica el código, sin IA.
4. El panel `#/riesgo` enseña dinero en juego, resultados y si alguna estrategia está lista para real.
5. Dinero real: el código **nunca** lo toca. Si una estrategia pasa el listón, tú metes las órdenes a mano con la calculadora.

## 1. Claves (secretos de GitHub)
GitHub → repo → *Settings* → *Secrets and variables* → *Actions* → *New repository secret*:

| Secreto | De dónde sale | Para qué |
|---|---|---|
| `ETORO_API_KEY` | eToro → Ajustes → API (clave pública, permisos **solo demo**) | bot del corto del hueco |
| `ETORO_USER_KEY` | misma pantalla (clave privada) | bot del corto del hueco |
| `ALPACA_API_KEY` / `ALPACA_SECRET_KEY` | alpaca.markets → cuenta **Paper** → API keys | datos y laboratorio |
| `FINNHUB_API_KEY` | finnhub.io (plan gratis) | noticias y calendario |
| `SEC_USER_AGENT` | un texto tipo «trading-lab tu-correo» | descargar datos de la SEC |

Nunca pegues una clave en un archivo, un issue o un chat. Si pasa, bórrala en la web del bróker y crea otra.

## 2. Topes de riesgo (`config/riesgo.yaml`)
Se editan desde el móvil en GitHub (lápiz ✏️ → *Commit*). Los de ahora:

| Tope | Valor | Qué pasa si se toca |
|---|---|---|
| Riesgo por operación | 1 % | lo máximo que pierdes si salta un stop (1 R) |
| Pérdida del día | 3 % | no abre nada más hasta mañana |
| Pérdida de la semana | 6 % | parado hasta el lunes |
| Caída desde el máximo | 10 % | **parada total** hasta que pongas la fecha de revisión en `reanudar_desde` |
| Pérdidas seguidas | 5 | pausa de un día |
| Dinero en juego a la vez | 3 % | no abre más hasta que cierre alguna |

Las operaciones abiertas siguen con su stop; el tope solo impide abrir nuevas.

## 3. Listón para dinero real
Una estrategia solo sale como «lista» en `#/riesgo` si cumple **todo**:
- backtest positivo incluso en el peor caso (margen del 95 %),
- 40 operaciones o más en demo,
- media en demo de +0,1 R o más,
- sin parada total activa.

Hoy (30-nov-2026) ninguna lo cumple: el corto del hueco tiene buen backtest (+0,19 R en el peor caso) pero aún no tiene operaciones cerradas en demo. La decisión del bot es el 15-feb-2027.

## 4. El interruptor demo → real
En `config/riesgo.yaml`, bloque `paso_a_real`:
```yaml
paso_a_real:
  activar: true          # lo pones tú, a conciencia
  capital_real_eur: 500  # solo dinero que puedas perder
```
Qué hace: el panel lo marca como activo (solo si alguna estrategia pasa el listón) y la calculadora sale ya con tu capital.
Qué **no** hace: no conecta ninguna cuenta real ni manda órdenes. Las metes tú en tu bróker.

## 5. Cada día
- El bot y `lab corto riesgo` corren solos (workflow `corto-hueco.yml`) y dejan `investigacion/riesgo/estado.json`.
- Mira `#/riesgo` en el panel: verde = puede abrir; rojo = parado, con el motivo.
- Si te salta la parada total: lee el diario del bot, decide, y pon la fecha de hoy en `reanudar_desde`.
