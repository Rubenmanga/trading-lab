"""Control de riesgo de la cuenta (agente A). Código fijo, SIN IA: siempre manda.

Mide en R (1 R = lo que se pierde si salta el stop = riesgo_pct del capital) lo que llevan las cuentas DEMO,
decide si el bot puede abrir hoy (topes de pérdida diaria, semanal, total y racha) y dice qué estrategias
pasan el listón para dinero real. No opera nada: el dinero real, si llega, lo mete Ruben a mano.
"""
from __future__ import annotations

import csv
import json
from datetime import date, timedelta
from pathlib import Path

import yaml

from ..common import config

LIMITES = {"riesgo_por_operacion_pct": 1.0, "tope_perdida_dia_pct": 3.0, "tope_perdida_semana_pct": 6.0,
           "tope_caida_total_pct": 10.0, "racha_perdidas_pausa": 5, "max_riesgo_abierto_pct": 3.0}
LISTON = {"backtest_ic95_min": 0.0, "ops_demo_min": 40, "R_demo_min": 0.1}


def cargar_cfg() -> dict:
    try:
        cfg = yaml.safe_load(config.ruta("config", "riesgo.yaml").read_text(encoding="utf-8")) or {}
    except OSError:
        cfg = {}
    config.exigir_demo({"modo_cuenta": cfg.get("modo_cuenta", "demo")})
    cfg["limites"] = {**LIMITES, **(cfg.get("limites") or {})}
    cfg["liston_real"] = {**LISTON, **(cfg.get("liston_real") or {})}
    cfg["paso_a_real"] = {"activar": False, "capital_real_eur": 0, **(cfg.get("paso_a_real") or {})}
    return cfg


def _csv(ruta: Path) -> list[dict]:
    try:
        with open(ruta, encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))
    except OSError:
        return []


def evaluar(ops: list[dict], hoy: date, riesgo_pct: float, lim: dict, abiertas: int = 0,
            reanudar_desde: str | None = None) -> dict:
    """ops: operaciones con {dia, R} (R None = abierta). Devuelve el estado de la cuenta y si puede abrir."""
    if reanudar_desde:
        ops = [o for o in ops if o["dia"] >= str(reanudar_desde)]
    cerradas = sorted((o for o in ops if o.get("R") is not None), key=lambda o: o["dia"])
    a_pct = lambda rs: round(sum(rs) * riesgo_pct, 2)
    lunes = (hoy - timedelta(days=hoy.weekday())).isoformat()
    dia_pct = a_pct([o["R"] for o in cerradas if o["dia"] == hoy.isoformat()])
    sem_pct = a_pct([o["R"] for o in cerradas if o["dia"] >= lunes])
    total_pct = a_pct([o["R"] for o in cerradas])
    acum = pico = caida = 0.0
    for o in cerradas:                                    # caída desde el máximo (en % del capital)
        acum += o["R"] * riesgo_pct
        pico = max(pico, acum)
        caida = max(caida, pico - acum)
    racha = 0
    for o in reversed(cerradas):
        if o["R"] >= 0:
            break
        racha += 1
    ultimo = cerradas[-1]["dia"] if cerradas else None
    motivos = []
    if caida >= lim["tope_caida_total_pct"]:
        motivos.append(f"PARADA TOTAL: la cuenta ha caído un {caida:.1f} % desde su máximo (tope {lim['tope_caida_total_pct']} %). "
                       "Sigue parada hasta que Ruben lo revise y ponga la fecha en reanudar_desde (config/riesgo.yaml).")
    if -dia_pct >= lim["tope_perdida_dia_pct"]:
        motivos.append(f"Hoy se pierde un {-dia_pct:.1f} % (tope {lim['tope_perdida_dia_pct']} %): no se abre nada más hasta mañana.")
    if -sem_pct >= lim["tope_perdida_semana_pct"]:
        motivos.append(f"Esta semana se pierde un {-sem_pct:.1f} % (tope {lim['tope_perdida_semana_pct']} %): parado hasta el lunes.")
    if racha >= lim["racha_perdidas_pausa"] and ultimo and (hoy - date.fromisoformat(ultimo)).days <= 1:
        motivos.append(f"{racha} pérdidas seguidas (tope {lim['racha_perdidas_pausa']}): pausa de un día para revisar.")
    en_juego = round(abiertas * riesgo_pct, 2)
    if en_juego >= lim["max_riesgo_abierto_pct"]:
        motivos.append(f"Ya hay un {en_juego:.1f} % del capital en juego en operaciones abiertas (tope {lim['max_riesgo_abierto_pct']} %).")
    return {"puede_abrir": not motivos, "motivos": motivos, "riesgo_pct": riesgo_pct,
            "resultado_dia_pct": dia_pct, "resultado_semana_pct": sem_pct, "resultado_total_pct": total_pct,
            "caida_desde_maximo_pct": round(caida, 2), "racha_perdidas": racha, "abiertas": abiertas,
            "en_juego_pct": en_juego, "operaciones_cerradas": len(cerradas),
            "R_medio": round(sum(o["R"] for o in cerradas) / len(cerradas), 3) if cerradas else None}


def liston(nombre: str, ic95: list | None, n_demo: int, R_demo: float | None, cuenta: dict, cfg: dict) -> dict:
    """¿Esta estrategia podría pasar a dinero real? Solo informa; el código nunca opera real."""
    L = cfg["liston_real"]
    pruebas = [
        ("Backtest positivo incluso en el peor caso (margen 95 %)", bool(ic95) and ic95[0] > L["backtest_ic95_min"],
         f"peor caso {ic95[0]:+.3f} R" if ic95 else "sin backtest"),
        (f"Al menos {L['ops_demo_min']} operaciones en demo", n_demo >= L["ops_demo_min"], f"lleva {n_demo}"),
        (f"Media en demo de al menos {L['R_demo_min']:+.1f} R", R_demo is not None and R_demo >= L["R_demo_min"],
         "sin datos" if R_demo is None else f"{R_demo:+.3f} R"),
        ("Sin parada total activa", not any(m.startswith("PARADA TOTAL") for m in cuenta["motivos"]),
         "parada" if any(m.startswith("PARADA TOTAL") for m in cuenta["motivos"]) else "bien"),
    ]
    ok = all(p[1] for p in pruebas)
    return {"estrategia": nombre, "lista": ok, "pruebas": [{"que": q, "ok": o, "dato": d} for q, o, d in pruebas],
            "texto": ("Pasa el listón. Si quieres, puedes activar el paso a real en config/riesgo.yaml y meter tú las órdenes."
                      if ok else "Aún no: sigue en demo hasta que cumpla todo.")}


def calcular(hoy: date | None = None, base: Path | None = None) -> dict:
    from .corto_hueco import marcador
    hoy = hoy or date.today()
    inv = base or config.ruta("investigacion")
    cfg = cargar_cfg()
    lim = cfg["limites"]
    try:
        corto_cfg = yaml.safe_load(config.ruta("config", "corto_hueco.yaml").read_text(encoding="utf-8")) or {}
    except OSError:
        corto_cfg = {}
    stop = float(corto_cfg.get("stop_pct", 15))
    ops = marcador.operaciones_bot(_csv(inv / "corto-hueco" / "registro.csv"), stop)
    try:
        est = json.loads((inv / "corto-hueco" / "estado.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        est = {}
    rp = float(corto_cfg.get("riesgo_pct", lim["riesgo_por_operacion_pct"]))
    cuenta = evaluar(ops, hoy, rp, lim, abiertas=sum(o["R"] is None for o in ops if o["dia"] == hoy.isoformat()),
                     reanudar_desde=cfg.get("reanudar_desde"))
    cap = est.get("capital_inicial")
    cuenta.update(nombre="eToro demo · corto del hueco", capital_usd=cap,
                  en_juego_usd=round(cap * cuenta["en_juego_pct"] / 100, 2) if cap else None,
                  resultado_total_usd=round(cap * cuenta["resultado_total_pct"] / 100, 2) if cap else None)
    try:
        lab = json.loads((inv / "laboratorio" / "resumen.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        lab = {}
    pb = ((lab.get("estrategias") or {}).get("corto_hueco") or {}).get("pasado_como_bot") or \
         ((lab.get("estrategias") or {}).get("corto_hueco") or {}).get("pasado") or {}
    listones = [liston("Corto del hueco", pb.get("ic95"), cuenta["operaciones_cerradas"], cuenta["R_medio"], cuenta, cfg)]
    # Las demás estrategias del laboratorio: sin backtest positivo no pueden ni optar.
    for k, e in sorted((lab.get("estrategias") or {}).items()):
        if k in ("corto_hueco", "azar"):
            continue
        p = e.get("pasado") or {}
        listones.append(liston(e.get("nombre", k), p.get("ic95"), 0, None, cuenta, cfg))
    real = cfg["paso_a_real"]
    activo = bool(real.get("activar")) and any(x["lista"] for x in listones)
    return {"actualizado": hoy.isoformat(), "limites": lim, "cuentas": [cuenta], "liston_real": listones,
            "paso_a_real": {"pedido": bool(real.get("activar")), "activo": activo,
                            "capital_real_eur": float(real.get("capital_real_eur") or 0),
                            "texto": ("Paso a real ACTIVO: el panel calcula tus órdenes manuales. El bot sigue en demo."
                                      if activo else "Pedido, pero ninguna estrategia pasa el listón: sigue todo en demo."
                                      if real.get("activar") else "Apagado: todo en demo.")},
            "reanudar_desde": cfg.get("reanudar_desde")}


def puede_abrir(registro: Path, stop_pct: float, riesgo_pct: float, hoy: date) -> tuple[bool, list[str]]:
    """Lo usa el bot antes de abrir. Si algo falla al calcular, se frena (el riesgo manda)."""
    from .corto_hueco import marcador
    try:
        cfg = cargar_cfg()
        ops = marcador.operaciones_bot(_csv(registro), stop_pct)
        r = evaluar(ops, hoy, riesgo_pct, cfg["limites"], reanudar_desde=cfg.get("reanudar_desde"))
        return r["puede_abrir"], r["motivos"]
    except Exception as e:  # noqa: BLE001
        return False, [f"no se pudo comprobar el riesgo ({e}): hoy no se abre nada"]


def guardar(r: dict, base: Path | None = None) -> Path:
    d = (base or config.ruta("investigacion")) / "riesgo"
    d.mkdir(parents=True, exist_ok=True)
    (d / "estado.json").write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding="utf-8")
    (d / "RIESGO.md").write_text(texto(r), encoding="utf-8")
    return d / "estado.json"


def texto(r: dict) -> str:
    c = r["cuentas"][0]
    lineas = [f"# Control de riesgo · {r['actualizado']}", "",
              f"- **¿Puede abrir hoy?** {'Sí' if c['puede_abrir'] else 'NO'}",
              f"- Hoy {c['resultado_dia_pct']:+.2f} % · semana {c['resultado_semana_pct']:+.2f} % · total {c['resultado_total_pct']:+.2f} %",
              f"- Caída desde el máximo {c['caida_desde_maximo_pct']:.2f} % (tope {r['limites']['tope_caida_total_pct']} %)",
              f"- En juego ahora: {c['en_juego_pct']:.1f} % del capital ({c['abiertas']} abiertas)",
              f"- Paso a real: {r['paso_a_real']['texto']}", ""]
    lineas += [f"- {m}" for m in c["motivos"]]
    lineas += ["", "## ¿Lista para dinero real?", ""]
    for x in r["liston_real"]:
        lineas.append(f"- **{x['estrategia']}**: {'✅' if x['lista'] else '❌'} {x['texto']} "
                      + "; ".join(f"{'✓' if p['ok'] else '✗'} {p['que']} ({p['dato']})" for p in x["pruebas"]))
    return "\n".join(lineas) + "\n"
