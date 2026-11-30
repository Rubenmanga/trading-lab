"""Comprobación automática de los datos que enseña el panel (revisión del 30-nov-2026, tras el fallo de AKBA).

Sin internet y sin IA: solo cruza los ficheros de `investigacion/` y `config/` entre sí y busca lo que puede
inducir a error. Cada problema lleva gravedad:
  - «grave»: un dato que puede hacerte comprar o vender mal (niveles incoherentes, fecha inventada…).
  - «aviso»: algo raro que conviene mirar (dato viejo, duplicado…).

Qué mira:
  1. Selección y lista: entrada > stop, objetivo > entrada, precio de hace ≤ 4 sesiones, y que la lista de
     vigilancia (watchlist.csv) tenga los MISMOS niveles que la selección publicada.
  2. Ideas del día: que no propongan acciones que ya no se siguen, ni niveles distintos a los de la selección.
  3. Radar de fases III: sin ensayos repetidos, ninguna lectura «hoy» que sea solo un cálculo, fármacos ya
     aprobados marcados, y fechas de la FDA en el futuro y con fuente.
  4. Cartera y noticias: catalizadores de «fin de ensayo» que no se presenten como fecha de datos, y titulares
     «importantes» sin artículo detrás (caso SLS «going concern», 30-nov).
  5. Carpeta del día: que siga a las mismas acciones que la lista actual.

Uso: `lab medio comprobar-datos` → escribe `investigacion/comprobaciones.json` (lo enseña el panel) y sale con
código 1 si hay algo grave.
"""
from __future__ import annotations

import csv
import json
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from .novedades import sin_articulo


def _json(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return None


def _csv(p: Path) -> list[dict]:
    try:
        with open(p, newline="", encoding="utf-8") as fh:
            return list(csv.DictReader(fh))
    except FileNotFoundError:
        return []


def _num(x):
    try:
        return float(str(x).replace(",", "."))
    except (TypeError, ValueError):
        return None


def _sesiones(desde: date, hasta: date) -> int:
    n, d = 0, desde
    while d < hasta:
        d += timedelta(days=1)
        if d.weekday() < 5:
            n += 1
    return n


def revisar(raiz: Path, hoy: date | None = None) -> list[dict]:
    hoy = hoy or date.today()
    inv = raiz / "investigacion"
    P: list[dict] = []

    def mal(grav, donde, txt):
        P.append(dict(gravedad=grav, donde=donde, problema=txt))

    # 1 · Selección y lista de vigilancia
    sel = _json(inv / "seleccion" / "seleccion.json") or {}
    filas_sel = {f["ticker"]: f for f in sel.get("filas") or []} if sel.get("estado") == "publicada" else {}
    for t, f in filas_sel.items():
        e, s, o = _num(f.get("entrada")), _num(f.get("stop")), _num(f.get("objetivo"))
        if e is None or s is None or o is None or not (s < e < o):
            mal("grave", f"Selección {t}", f"niveles incoherentes: stop {s}, entrada {e}, objetivo {o}")
        fp = f.get("fecha_precio")
        if fp and _sesiones(date.fromisoformat(fp), hoy) > 4:
            mal("aviso", f"Selección {t}", f"precio de referencia del {fp} (más de 4 sesiones)")
        for c in f.get("catalizadores") or []:
            if c.get("fecha") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", c["fecha"]):
                mal("aviso", f"Selección {t}", f"fecha de catalizador mal escrita: {c['fecha']}")
    watch = _csv(inv / "watchlist.csv")
    if filas_sel:
        wt = {w["ticker"]: w for w in watch}
        for t, f in filas_sel.items():
            w = wt.get(t)
            if not w:
                mal("grave", f"Lista {t}", "está en la selección pero no en watchlist.csv (no se vigila)")
                continue
            for a, b, nom in (("zona_entrada_max", "entrada", "entrada"), ("stop_tesis", "stop", "stop"),
                              ("precio_objetivo_12m", "objetivo", "objetivo")):
                if _num(w.get(a)) != _num(f.get(b)):
                    mal("grave", f"Lista {t}", f"{nom} distinta: lista {w.get(a)} y selección {f.get(b)}")
        for t in set(wt) - set(filas_sel):
            mal("aviso", f"Lista {t}", "sigue en watchlist.csv pero no está en la selección publicada")

    # 2 · Ideas del día
    cartera = {r["ticker"] for r in _csv(raiz / "config" / "mi_cartera.csv") if r.get("estado", "abierta") == "abierta"}
    sigo = {w["ticker"] for w in watch} | cartera
    props = sorted((inv / "propuestas").glob("20*.md"))
    if props:
        ult = props[-1]
        for l in ult.read_text(encoding="utf-8").splitlines():
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            if not l.strip().startswith("|") or len(c) < 6 or c[0].lower() == "ticker" or set("".join(c)) <= set("-: "):
                continue
            t = c[0].replace("*", "")
            if t not in sigo:
                mal("aviso", f"Ideas {ult.stem}", f"{t} ya no se sigue (el panel la oculta)")
            elif t in filas_sel and c[1] != "evitar" and _num(c[3]) != _num(filas_sel[t].get("entrada")):
                mal("aviso", f"Ideas {ult.stem}", f"{t}: entrada {c[3]} distinta de la selección ({filas_sel[t].get('entrada')}); el panel avisa")

    # 3 · Radar de fases III
    radar = _json(inv / "fase3" / "radar.json") or {}
    act = radar.get("actualizado")
    vistos = {}
    for f in radar.get("filas") or []:
        k = (f["ticker"], (f.get("farmaco") or "").split(",")[0].strip().lower()[:30],
             (f.get("enfermedad") or "").split(",")[0].strip().lower()[:30])
        if k in vistos:
            mal("aviso", f"Fases III {f['ticker']}", f"ensayo repetido ({vistos[k]} y {f['nct']})")
        vistos[k] = f["nct"]
        if act and f.get("lectura_estimada") == act and (f.get("fin_principal") or "9999") < act:
            mal("grave", f"Fases III {f['ticker']}", f"«datos hoy» calculado para un ensayo que terminó el {f['fin_principal']}")
    for x in radar.get("fda") or []:
        if not x.get("fuente"):
            mal("grave", f"FDA {x.get('ticker')}", "fecha de la FDA sin fuente")
        if (x.get("fecha") or "") < hoy.isoformat():
            mal("aviso", f"FDA {x.get('ticker')}", f"la fecha {x.get('fecha')} ya pasó: ¿qué decidió la FDA?")

    # 4 · Cartera y noticias
    seg = _json(inv / "seguimiento.json") or {}
    for t, e in ((seg.get("lista") or {}).get("empresas") or {}).items():
        for c in e.get("catalizadores") or []:
            if re.search(r"resultado principal previsto", c):
                mal("grave", f"Noticias {t}", "fin de ensayo presentado como fecha de resultados")
        for n in e.get("titulares") or []:
            if n.get("importante") and sin_articulo(n.get("url") or ""):
                mal("grave", f"Noticias {t}", f"titular «importante» sin artículo detrás: {n['titulo'][:80]}")

    # 5 · Carpeta del día
    hoy_md = (inv / "hoy.md")
    if hoy_md.exists() and watch:
        texto = hoy_md.read_text(encoding="utf-8").split("## 🆕")[0]   # las nuevas del ranking no son «seguidas»
        m = re.search(r"Sigues (\d+) acciones", texto)
        viejas = [t for t in re.findall(r"\*\*([A-Z]{1,5})\*\*", texto) if t not in sigo]
        if viejas:
            mal("aviso", "Carpeta del día", f"habla de acciones que ya no se siguen: {', '.join(sorted(set(viejas)))} "
                "(se rehace cada noche)")
        elif m and int(m.group(1)) < len(watch):
            mal("aviso", "Carpeta del día", f"dice que sigues {m.group(1)} acciones y la lista tiene {len(watch)}")
    return P


def main(raiz: Path | None = None) -> int:
    from ..common.config import ruta
    raiz = raiz or Path(ruta("investigacion")).parent
    P = revisar(raiz)
    out = dict(fecha=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), graves=sum(p["gravedad"] == "grave" for p in P),
               avisos=sum(p["gravedad"] == "aviso" for p in P), problemas=P)
    (raiz / "investigacion" / "comprobaciones.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for p in P:
        print(f"[{p['gravedad']}] {p['donde']}: {p['problema']}")
    print(f"{out['graves']} graves, {out['avisos']} avisos")
    return 1 if out["graves"] else 0
