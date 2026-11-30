"""Backtest del radar de fases III: ¿qué pasó con el precio en lecturas pasadas (aciertos y fracasos)?

Para cada caso de config/fase3_casos.csv (ticker, fecha aproximada, resultado) baja los cierres diarios de Yahoo,
busca el día de la noticia (el mayor movimiento en ±6 sesiones de la fecha apuntada) y mide:
  · reacción del día · subida previa 20/60/120 sesiones · lo que hizo 20/60 sesiones después
  · 3 formas de jugarlo: aguantar desde 60 sesiones antes (todo o nada) · comprar 60 antes y vender la víspera
    (solo la «subida previa») · comprar el día siguiente a un éxito.
Con eso calcula el valor esperado de aguantar según la probabilidad de éxito. Sin IA; lo corre GitHub Actions.

⚠️ Sesgos (dichos también en el informe): los casos los eligió Claude de memoria (más éxitos famosos que fracasos)
y Yahoo no tiene muchas empresas que quebraron o fueron compradas. Los fracasos reales son más y peores.
"""
from __future__ import annotations

import csv
import json
import statistics
from datetime import date, timedelta
from pathlib import Path

from ..common.config import ruta

VENTANA = 6


def leer_casos(ruta_csv: Path | None = None) -> list[dict]:
    p = ruta_csv or Path(ruta("config", "fase3_casos.csv"))
    with open(p, encoding="utf-8") as fh:
        return [dict(r) for r in csv.DictReader(fh) if r.get("ticker")]


def _r(a, b):
    return None if a is None or b is None or b == 0 else round((a / b - 1) * 100, 1)


def medir(cierres: list[tuple[date, float]], fecha: date, resultado: str = "") -> dict | None:
    """cierres = [(día, cierre)] ordenados. Puro, para poder probarlo."""
    if len(cierres) < 10:
        return None
    dias = [d for d, _ in cierres]
    pos = next((i for i, d in enumerate(dias) if d >= fecha), None)
    if pos is None or pos == 0:
        return None
    lo, hi = max(1, pos - VENTANA), min(len(cierres) - 1, pos + VENTANA)
    i = max(range(lo, hi + 1), key=lambda k: abs(cierres[k][1] / cierres[k - 1][1] - 1))
    c = [x for _, x in cierres]

    def en(k):
        return c[k] if 0 <= k < len(c) else None
    dia = _r(c[i], c[i - 1])
    m = dict(dia_noticia=dias[i].isoformat(), desfase=(dias[i] - fecha).days, reaccion_pct=dia,
             previo_20_pct=_r(en(i - 1), en(i - 21)), previo_60_pct=_r(en(i - 1), en(i - 61)),
             previo_120_pct=_r(en(i - 1), en(i - 121)),
             despues_20_pct=_r(en(i + 20), c[i]), despues_60_pct=_r(en(i + 60), c[i]),
             aguantar_60_pct=_r(c[i], en(i - 61)), cierre_antes=round(c[i - 1], 2), cierre_dia=round(c[i], 2))
    m["contradice"] = bool(dia is not None and ((resultado == "positivo" and dia < 0) or (resultado == "negativo" and dia > 0)))
    return m


def _cierres_yahoo(ticker: str, fecha: date) -> list[tuple[date, float]]:
    import yfinance as yf
    df = yf.download(ticker, start=(fecha - timedelta(days=200)).isoformat(),
                     end=(fecha + timedelta(days=100)).isoformat(), auto_adjust=True, progress=False)
    if df is None or df.empty:
        return []
    col = df["Close"]
    if hasattr(col, "columns"):   # yfinance nuevo devuelve columnas con dos niveles
        col = col.iloc[:, 0]
    return [(ix.date(), float(v)) for ix, v in col.dropna().items()]


def _med(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), 1) if xs else None


def _media(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 1) if xs else None


def resumir(filas: list[dict]) -> dict:
    ok = [f for f in filas if f.get("reaccion_pct") is not None]
    g = {k: [f for f in ok if f["resultado"] == k] for k in ("positivo", "negativo")}
    est = {}
    for k, fs in g.items():
        est[k] = dict(n=len(fs), reaccion_mediana=_med(f["reaccion_pct"] for f in fs),
                      reaccion_media=_media(f["reaccion_pct"] for f in fs),
                      previo_60_mediana=_med(f["previo_60_pct"] for f in fs),
                      previo_20_mediana=_med(f["previo_20_pct"] for f in fs),
                      con_subida_previa_pct=round(100 * sum(1 for f in fs if (f["previo_60_pct"] or 0) > 0) / len(fs)) if fs else None,
                      aguantar_60_mediana=_med(f["aguantar_60_pct"] for f in fs),
                      despues_20_mediana=_med(f["despues_20_pct"] for f in fs),
                      despues_60_mediana=_med(f["despues_60_pct"] for f in fs))
    gana, pierde = (est["positivo"]["aguantar_60_mediana"], est["negativo"]["aguantar_60_mediana"])
    ev = {}
    equilibrio = None
    if gana is not None and pierde is not None:
        for p in (0.4, 0.5, 0.6, 0.7):
            ev[str(p)] = round(p * gana + (1 - p) * pierde, 1)
        equilibrio = round(-pierde / (gana - pierde), 2) if gana != pierde else None
    previa = _med(f["previo_60_pct"] for f in ok)
    return dict(casos=len(filas), medidos=len(ok), por_resultado=est, valor_esperado_aguantar=ev,
                prob_equilibrio=equilibrio, subida_previa_todos_mediana=previa,
                subida_previa_positivos_pct=round(100 * sum(1 for f in ok if (f["previo_60_pct"] or 0) > 0) / len(ok)) if ok else None)


def ejecutar(base: Path | None = None) -> Path:
    filas = []
    for c in leer_casos():
        fecha = date.fromisoformat(c["fecha"])
        try:
            m = medir(_cierres_yahoo(c["ticker"], fecha), fecha, c["resultado"])
        except Exception:  # noqa: BLE001
            m = None
        filas.append(dict(c, **(m or {"sin_precios": True})))
    out = base or Path(ruta("investigacion", "fase3"))
    out.mkdir(parents=True, exist_ok=True)
    datos = dict(actualizado=date.today().isoformat(), resumen=resumir(filas), filas=filas)
    (out / "backtest.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "backtest.md").write_text(informe(datos), encoding="utf-8")
    return out / "backtest.json"


def _p(x):
    return "—" if x is None else f"{x:+.1f} %".replace(".", ",")


def informe(d: dict) -> str:
    r, P, N = d["resumen"], d["resumen"]["por_resultado"]["positivo"], d["resumen"]["por_resultado"]["negativo"]
    ev = r["valor_esperado_aguantar"]
    lin = [f"# Backtest de lecturas de fase 3 · {d['actualizado']}", "", "**Resumen en 5 líneas**",
           f"1. {r['medidos']} de {r['casos']} casos con precios: {P['n']} éxitos y {N['n']} fracasos.",
           f"2. Día de la noticia: éxito {_p(P['reaccion_mediana'])} (mediana), fracaso {_p(N['reaccion_mediana'])}.",
           f"3. Subida previa (60 sesiones antes): éxitos {_p(P['previo_60_mediana'])}, fracasos {_p(N['previo_60_mediana'])}. "
           + ("Las dos suben antes: la subida previa no dice cómo saldrá, pero se puede cobrar vendiendo la víspera."
              if (P['previo_60_mediana'] or 0) > 0 and (N['previo_60_mediana'] or 0) > 0 else
              "Comprar meses antes y vender la víspera no da una ganancia clara en esta muestra."),
           f"4. Aguantar desde 60 sesiones antes: con 50 % de acierto, valor esperado {_p(ev.get('0.5'))}; con 60 %, {_p(ev.get('0.6'))}. "
           f"Hace falta acertar más del {round((r['prob_equilibrio'] or 0) * 100)} % para no perder.",
           "5. ⚠️ Muestra pequeña y elegida de memoria (más éxitos famosos que fracasos; Yahoo no tiene las que quebraron): la realidad es peor.",
           "", "## Cada caso", "",
           "| ticker | fecha | resultado | día | 60 ses. antes | aguantar 60→día | 20 ses. después | fármaco / ensayo |",
           "|---|---|---|---|---|---|---|---|"]
    for f in sorted(d["filas"], key=lambda x: x["fecha"], reverse=True):
        if f.get("sin_precios"):
            lin.append(f"| {f['ticker']} | {f['fecha']} | {f['resultado']} | sin precios en Yahoo | | | | {f['farmaco']} / {f['ensayo']} |")
            continue
        aviso = " ⚠️" if f.get("contradice") else ""
        lin.append(f"| {f['ticker']} | {f['dia_noticia']} | {f['resultado']}{aviso} | {_p(f['reaccion_pct'])} | {_p(f['previo_60_pct'])} | "
                   f"{_p(f['aguantar_60_pct'])} | {_p(f['despues_20_pct'])} | {f['farmaco']} / {f['ensayo']} |")
    lin += ["", "⚠️ = el precio se movió al revés de lo esperado (p. ej. datos «positivos» que decepcionaron).", "",
            "## Fuentes", "", "- Precios: cierres diarios ajustados de Yahoo Finance (descargados por GitHub Actions).",
            "- Fechas y resultados: notas de prensa de cada empresa; la fecha apuntada es aproximada y el programa toma el "
            "mayor movimiento en ±6 sesiones (columna «fecha»).", ""]
    return "\n".join(lin)
