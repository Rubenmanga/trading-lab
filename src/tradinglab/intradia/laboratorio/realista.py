"""«¿Qué da dinero de verdad?»: prueba de realismo de las estrategias (sin IA, sin internet).

Reutiliza datos que ya están en el repo, no descarga nada:
- `investigacion/estrategias/backtest/datos/gainers-*.csv.gz`: cada acción con hueco al abrir 2016-hoy y el
  corto simulado minuto a minuto desde las 9:35 con stop del 10/15/25/35 % (columnas `cortoNN_ret_pct`,
  ya con 0,05 % de deslizamiento por lado y 0,0035 $/acción).
- `activos-cortables.csv.gz`: qué acciones deja vender en corto Alpaca HOY (`easy_to_borrow`).
- `investigacion/backtest-12m/resultados.json` (agente B) y `investigacion/laboratorio/resumen.json`.
- `investigacion/corto-hueco/registro.csv`: lo que ha hecho de verdad el bot de eToro demo.

Qué añade frente al backtest normal:
1. **Coste del diferencial (spread) según el precio**: en una acción de 1 $ que ha subido un 80 % al abrir,
   comprar y vender cuesta mucho más que el 0,1 % que suponía el estudio.
2. **¿Se puede vender en corto?** Separa las acciones fáciles de pedir prestadas (las que un minorista puede
   cortar) de las difíciles. Para las difíciles calcula cuánto quedaría si hay que pagar el «localizador».
3. **Fuera de muestra**: 2016-2021 (donde se eligieron las reglas) frente a 2022-hoy (que no se miró).
4. **Euros al año**: con 0,5 % de la cuenta arriesgado por operación, rentabilidad anual y peor caída.
"""
from __future__ import annotations

import csv
import glob
import json
import math
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

COLS = ["fecha", "simbolo", "cierre_ant", "hueco", "vol_medio14", "precio_0935",
        "corto10_ret_pct", "corto15_ret_pct", "corto25_ret_pct"]
CORTE_FUERA = 2022          # desde este año = fuera de muestra (no se usó para elegir reglas)
RIESGO = 0.005              # 0,5 % de la cuenta por operación para traducir R a % al año
COSTE_YA = 0.10             # el estudio ya cobra ~0,05 % por lado


def spread_ida_vuelta(precio: pd.Series) -> pd.Series:
    """Coste de entrar y salir (%) según el precio. Supuesto prudente para acciones con hueco grande."""
    p = precio.astype(float)
    return pd.Series(np.select([p < 1, p < 2, p < 5, p < 10, p < 20], [3.0, 2.0, 1.0, 0.5, 0.3], 0.15), index=p.index)


def cargar_gainers(carpeta: Path) -> pd.DataFrame:
    fs = sorted(glob.glob(str(carpeta / "gainers-*.csv.gz")))
    if not fs:
        return pd.DataFrame(columns=COLS + ["dol", "anio", "extra", "etb"])
    d = pd.concat([pd.read_csv(f, usecols=lambda c: c in COLS) for f in fs], ignore_index=True)
    d = d[d["corto15_ret_pct"].notna()].copy()
    d["dol"] = d["vol_medio14"] * d["cierre_ant"]
    d["anio"] = d["fecha"].astype(str).str[:4].astype(int)
    d["extra"] = spread_ida_vuelta(d["precio_0935"]) - COSTE_YA
    etb_f = carpeta / "activos-cortables.csv.gz"
    etb = set()
    if etb_f.exists():
        c = pd.read_csv(etb_f)
        etb = set(c.loc[c["easy_to_borrow"].astype(str).str.lower() == "true", "symbol"])
    d["etb"] = d["simbolo"].isin(etb)
    return d


def _stats(R: pd.Series) -> dict:
    n = int(len(R))
    if n == 0:
        return {"n": 0, "R_medio": None, "ic95": None}
    m = float(R.mean())
    e = float(R.std(ddof=1) / math.sqrt(n) * 1.96) if n > 1 else float("nan")
    return {"n": n, "R_medio": round(m, 3), "ic95": [round(m - e, 3), round(m + e, 3)]}


def escenario(d: pd.DataFrame, *, hueco_min=0.5, precio_min=1.0, dolares_min=2e5, top=3, stop=15,
              coste_real=True, solo="todas", localizador_pct=0.0) -> dict:
    """Corto a las 9:35 con las reglas dadas. Devuelve R medio, margen, dentro/fuera de muestra y € al año."""
    s = d[(d["hueco"] >= hueco_min) & (d["cierre_ant"] >= precio_min) & (d["dol"] >= dolares_min)]
    if solo == "faciles":
        s = s[s["etb"]]
    elif solo == "dificiles":
        s = s[~s["etb"]]
    s = s.sort_values("hueco", ascending=False).groupby("fecha", sort=False).head(top)
    if s.empty:
        return {"n": 0}
    ret = s[f"corto{stop}_ret_pct"] - (s["extra"] if coste_real else 0) - localizador_pct
    R = ret / stop
    out = _stats(R)
    anios = sorted(s["anio"].unique())
    por_anio = R.groupby(s["anio"]).mean()
    dia = (R * RIESGO).groupby(s["fecha"]).sum().sort_index()
    eq = (1 + dia).cumprod()
    t = max((pd.to_datetime(dia.index[-1]) - pd.to_datetime(dia.index[0])).days / 365.25, 0.5)
    out.update({
        "ret_pct_medio": round(float(ret.mean()), 2),
        "aciertos_pct": round(float((ret > 0).mean() * 100), 1),
        "ops_anio": round(len(s) / t, 0), "dias": int(s["fecha"].nunique()),
        "ops_dia": round(len(s) / max(1, s["fecha"].nunique()), 2),
        "anios_positivos": int((por_anio > 0).sum()), "anios": len(anios),
        "dentro": _stats(R[s["anio"] < CORTE_FUERA]), "fuera": _stats(R[s["anio"] >= CORTE_FUERA]),
        "anual_pct": round((float(eq.iloc[-1]) ** (1 / t) - 1) * 100, 1),
        "peor_caida_pct": round(float((eq / eq.cummax() - 1).min()) * 100, 1),
        "por_anio": {int(k): round(float(v), 3) for k, v in por_anio.items()},
    })
    return out


def semaforo(e: dict) -> str:
    """verde: ≥100 ops, margen > 0 y fuera de muestra > 0 · amarillo: positivo sin seguridad · rojo: pierde."""
    if not e.get("n"):
        return "gris"
    f = e.get("fuera") or {}
    if e["n"] >= 100 and e["ic95"][0] > 0 and (f.get("ic95") or [0])[0] > 0:
        return "verde"
    return "amarillo" if e["R_medio"] > 0 and (f.get("R_medio") or 0) > 0 else "rojo"


def bot_real(registro: Path) -> dict:
    filas = list(csv.DictReader(registro.open(encoding="utf-8"))) if registro.exists() else []
    dias = {f["fecha_hora_ny"][:10] for f in filas if f.get("fecha_hora_ny")}
    cand = [f for f in filas if f.get("accion") == "candidata"]
    desc = [f for f in filas if f.get("accion") == "descartada"]
    sin_corto = [f for f in desc if "no permite corto" in (f.get("motivo") or "")]
    abiertas = [f for f in filas if f.get("accion") in ("abierta", "abrir", "corto")]
    return {"dias": len(dias), "candidatas": len(cand), "descartadas": len(desc),
            "descartadas_sin_corto": len(sin_corto), "operaciones": len(abiertas),
            "ejemplos": [f"{f['simbolo']} ({f['fecha_hora_ny'][:10]})" for f in sin_corto][-5:]}


def agente_b(resultados: Path) -> list[dict]:
    if not resultados.exists():
        return []
    r = json.loads(resultados.read_text(encoding="utf-8"))
    nombres = {"valoracion": "Solo valoración (empresas baratas)", "nota": "Nota completa del ranking",
               "solidez": "Solo solidez (balance)", "calidad": "Solo calidad", "momentum": "Solo momentum"}
    out = []
    for k, nom in nombres.items():
        c = (r.get("cartera") or {}).get(k)
        if not c:
            continue
        out.append({"clave": k, "nombre": nom, "anual_pct": round(c["estrategia"]["anual_pct"], 1),
                    "peor_caida_pct": round(c["estrategia"]["max_caida_pct"], 1),
                    "universo_pct": round(c["universo"]["anual_pct"], 1), "iwm_pct": round(c["iwm"]["anual_pct"], 1),
                    "gana_universo_pct": c.get("pct_trimestres_gana_universo"), "anios": c.get("anios")})
    sup = (r.get("supervivencia") or {}).get("media_anual_pct")
    if sup is not None:
        for o in out:
            o["desaparecen_pct_anio"] = round(sup, 1)
    return out


def reglas_bot(raiz: Path) -> dict:
    """Las reglas del bot de eToro (config/corto_hueco.yaml) traducidas a `escenario`."""
    try:
        import yaml
        c = yaml.safe_load((raiz / "config" / "corto_hueco.yaml").read_text(encoding="utf-8")) or {}
    except (OSError, ImportError):
        return {}
    stop = int(float(c.get("stop_pct", 15)))
    if stop not in (10, 15, 25):  # solo hay simulación con esos stops
        return {}
    return dict(hueco_min=float(c.get("hueco_min", 0.5)), precio_min=float(c.get("precio_min", 1)),
                dolares_min=float(c.get("dolares_dia_min", 2e5)), top=int(c.get("max_operaciones_dia", 3)), stop=stop)


def calcular(raiz: Path, hoy: date | None = None) -> dict:
    inv = raiz / "investigacion"
    d = cargar_gainers(inv / "estrategias" / "backtest" / "datos")
    rb = reglas_bot(raiz)
    E = {
        "bot_papel": ("Como el bot, costes del estudio", dict(coste_real=False)),
        "bot_real": ("Como el bot, con el coste real del diferencial", {}),
        "faciles15": ("Solo las que se pueden vender en corto (stop 15 %)", dict(solo="faciles")),
        "faciles10": ("Solo las que se pueden vender en corto, stop 10 %", dict(solo="faciles", stop=10)),
        "dificiles15": ("Solo las difíciles de pedir prestadas (stop 15 %)", dict(solo="dificiles")),
        "dificiles15_loc2": ("Difíciles pagando un localizador del 2 %", dict(solo="dificiles", localizador_pct=2.0)),
        "dificiles15_loc4": ("Difíciles pagando un localizador del 4 %", dict(solo="dificiles", localizador_pct=4.0)),
        "precio5_10": ("Mejora: precio ≥ 5 $, stop 10 %", dict(precio_min=5, stop=10)),
        "precio5_10_faciles": ("Mejora + solo las que se pueden vender en corto", dict(precio_min=5, stop=10, solo="faciles")),
    }
    if rb:  # referencia del marcador del bot: sus reglas de hoy, con el coste real del diferencial
        E["bot_actual"] = (f"Reglas actuales del bot (stop {rb['stop']} %)", rb)
    # ¿Lo puede hacer Ruben? papel = solo existe en la simulación; demo = eToro/Alpaca demo lo permiten;
    # especial = hace falta un bróker que localice acciones difíciles (y cobra por ello).
    alcance = {"bot_papel": "papel", "bot_real": "papel", "dificiles15": "papel", "precio5_10": "papel",
               "dificiles15_loc2": "especial", "dificiles15_loc4": "especial", "bot_actual": "papel"}
    corto = {}
    for k, (nom, kw) in E.items():
        e = escenario(d, **kw)
        e.update(nombre=nom, semaforo=semaforo(e), reglas=kw, alcance=alcance.get(k, "demo"))
        corto[k] = e
    lab = {}
    lf = inv / "laboratorio" / "resumen.json"
    if lf.exists():
        L = json.loads(lf.read_text(encoding="utf-8"))
        for k, e in (L.get("estrategias") or {}).items():
            p = e.get("pasado") or {}
            lab[k] = {"nombre": e.get("nombre", k), "n": p.get("n"), "R_medio": p.get("R_medio"), "ic95": p.get("ic95"),
                      "semaforo": p.get("semaforo"), "anios_positivos": p.get("anios_positivos"), "anios": p.get("anios")}
    return {"actualizado": (hoy or date.today()).isoformat(),
            "periodo": [str(d["fecha"].min()), str(d["fecha"].max())] if len(d) else None,
            "supuestos": {"riesgo_por_operacion_pct": RIESGO * 100, "fuera_de_muestra_desde": CORTE_FUERA,
                          "spread_ida_vuelta_pct": {"<1 $": 3.0, "1-2 $": 2.0, "2-5 $": 1.0, "5-10 $": 0.5, "10-20 $": 0.3, "≥20 $": 0.15}},
            "corto_hueco": corto, "bot_real": bot_real(inv / "corto-hueco" / "registro.csv"),
            "agente_b": agente_b(inv / "backtest-12m" / "resultados.json"), "laboratorio": lab}


def _r(x) -> str:
    return "—" if x is None else f"{x:+.2f} R".replace(".", ",")


def _p(x) -> str:
    return "—" if x is None else f"{x:+.1f} %".replace(".", ",")


def informe_md(res: dict) -> str:
    C, B, A = res["corto_hueco"], res["bot_real"], res["agente_b"]
    fa, fa10, bp, br = C["faciles15"], C["faciles10"], C["bot_papel"], C["bot_real"]
    val = next((a for a in A if a["clave"] == "valoracion"), None)
    L = [f"# ¿Qué da dinero de verdad? · {res['actualizado']}", "", "**Resumen**", "",
         f"1. **Corto del hueco en papel**: {_r(bp.get('R_medio'))} por operación, {_p(bp.get('anual_pct'))} al año arriesgando 0,5 % por operación. "
         f"Con el coste real del diferencial: {_r(br.get('R_medio'))}. La ventaja existe y aguanta fuera de muestra (2022-hoy: {_r((br.get('fuera') or {}).get('R_medio'))}).",
         f"2. **Pero casi toda esa ganancia está en acciones que un minorista no puede vender en corto.** "
         f"Solo las fáciles de pedir prestadas: {_r(fa.get('R_medio'))} (stop 15 %), unas {fa.get('ops_anio', 0):.0f} al año → {_p(fa.get('anual_pct'))} al año.",
         f"3. **Mejora probada: stop del 10 %** en vez del 15 %: en las que sí se pueden cortar sube a {_r(fa10.get('R_medio'))} "
         f"(dentro {_r((fa10.get('dentro') or {}).get('R_medio'))}, fuera {_r((fa10.get('fuera') or {}).get('R_medio'))}) → {_p(fa10.get('anual_pct'))} al año. Margen de error amplio: aún sin seguridad.",
         f"4. **El bot real**: {B['dias']} días, {B['candidatas']} candidatas, {B['descartadas_sin_corto']} descartadas porque eToro no deja corto, "
         f"{B['operaciones']} operaciones. Confirma el punto 2.",
         (f"5. **Lo más sólido para ganar dinero es lo aburrido**: cartera de small caps baratas (agente B, «solo valoración») {_p(val['anual_pct'])} al año "
          f"frente a {_p(val['iwm_pct'])} del índice IWM, cambiando 20 empresas cada trimestre. Está inflado por las empresas que quebraron y no salen en los datos."
          if val else "5. Sin datos del agente B."),
         "", "## Corto del hueco: del papel a la realidad", "",
         "| | Escenario | Ops | Al año | R medio | Margen 95 % | 2016-21 | 2022-hoy | % al año* | Peor caída* |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    ic = {"verde": "🟢", "amarillo": "🟡", "rojo": "🔴", "gris": "⚪"}
    for e in C.values():
        if not e.get("n"):
            continue
        m = e["ic95"]
        L.append(f"| {ic[e['semaforo']]} | {e['nombre']} | {e['n']} | {e['ops_anio']:.0f} | {_r(e['R_medio'])} | "
                 f"{_r(m[0])} a {_r(m[1])} | {_r(e['dentro']['R_medio'])} | {_r(e['fuera']['R_medio'])} | {_p(e['anual_pct'])} | {_p(e['peor_caida_pct'])} |")
    L += ["", "\\* Arriesgando el 0,5 % de la cuenta en cada operación (si salta el stop se pierde ese 0,5 %), interés compuesto.", "",
          "**Por qué las difíciles no sirven**: para vender en corto hay que pedir prestada la acción. En las que acaban de subir "
          "un 50-100 % casi nadie las presta; los brókers que lo consiguen cobran un «localizador» que suele ser del 1 al 5 % del importe "
          "*por día*. Con un 4 % la ventaja desaparece (ver la tabla).", "",
          "## Agente B: carteras de 20 small caps (cambio cada trimestre, 0,5 % de coste por operación)", "",
          "| Estrategia | Al año | Peor caída | Universo | IWM | Trimestres que gana al universo |", "|---|---|---|---|---|---|"]
    for a in A:
        L.append(f"| {a['nombre']} | {_p(a['anual_pct'])} | {_p(a['peor_caida_pct'])} | {_p(a['universo_pct'])} | {_p(a['iwm_pct'])} | {a['gana_universo_pct']:.0f} % |")
    if A and A[0].get("desaparecen_pct_anio") is not None:
        L += ["", f"Ojo: cada año desaparece de media el {A[0]['desaparecen_pct_anio']:.0f} % de las empresas de este tamaño (compras y quiebras) y no "
              "están en estos datos. Las baratas quiebran más, así que «solo valoración» sale algo mejor de lo que fue."]
    L += ["", "## Límites (léelos)", "",
          "- «Se puede vender en corto» usa la lista de Alpaca de **hoy**, no la de cada día del pasado. Las acciones que dejaron la bolsa cuentan como difíciles.",
          "- El coste del diferencial es un supuesto prudente por tramos de precio, no un dato medido orden a orden.",
          "- Velas de 1 minuto: dentro del minuto se supone lo peor. El estudio cerraba a las 15:55; el bot cierra a las 15:45.",
          "- Pasado ≠ futuro. Todo esto es para la **cuenta demo**.", "",
          f"_Generado el {res['actualizado']} con `lab laboratorio realista`. Datos: {res['periodo'][0] if res['periodo'] else '—'} a {res['periodo'][1] if res['periodo'] else '—'}._", ""]
    return "\n".join(L)


def escribir(raiz: Path, hoy: date | None = None) -> dict:
    res = calcular(raiz, hoy)
    out = raiz / "investigacion" / "estrategias"
    out.mkdir(parents=True, exist_ok=True)
    (out / "realista.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "REALISTA.md").write_text(informe_md(res), encoding="utf-8")
    return res
