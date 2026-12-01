"""Radar de fases III (agente B): biotecs pequeñas con datos de un ensayo final en los próximos 12 meses.

Idea (Ruben, 30-nov-2026, tras SMMT +83 % y SLS ×3): que no se escape ninguna. El radar hace 3 cosas, sin IA y gratis:
  1. CENSO: todos los ensayos de fase 3 de empresas en ClinicalTrials.gov cuyo objetivo principal termina entre
     hace 4 meses y dentro de 12. Cada patrocinador se cruza con su ticker de la SEC; se quedan las de < 8.000 M$.
  2. NOTA 0-100 con 7 piezas explicadas: área (tasa histórica), fase 2 previa, mecanismo, objetivo principal claro,
     diseño del ensayo, caja (meses que aguanta) y palanca (lo pequeña que es la empresa).
  3. Guarda investigacion/fase3/radar.json + radar.md y una foto en historico/ para comprobar más adelante si las
     notas altas aciertan más (validación hacia delante).

Palabras: «fase 3» = ensayo final antes de pedir permiso a la FDA. «Lectura» = el día que la empresa publica si
funcionó. «Objetivo principal» = lo que el ensayo tiene que demostrar. «Doble ciego» = ni médico ni paciente saben
quién toma el fármaco. ⚠️ Es una apuesta binaria: ver el tamaño de posición en config/fase3.yaml.
"""
from __future__ import annotations

import csv
import json
import re
import time
import urllib.parse
from datetime import date, timedelta
from pathlib import Path

from ..common.config import cargar, ruta
from .fuentes_publicas import CT_API, SEC_TICKERS, _fecha, _get, nombre_simple

ESTADOS = "RECRUITING,ACTIVE_NOT_RECRUITING,ENROLLING_BY_INVITATION,NOT_YET_RECRUITING,COMPLETED"
CAMPOS = ",".join(f"protocolSection.{m}" for m in (
    "identificationModule", "statusModule", "sponsorCollaboratorsModule", "conditionsModule", "designModule",
    "armsInterventionsModule", "outcomesModule")) + ",hasResults"

# Palabras (en inglés, como en ClinicalTrials.gov) → área. El orden importa: cáncer antes que sangre, etc.
AREAS = [
    ("oncologia", r"cancer|carcinoma|tumou?r|lymphoma|leuk(a)?emia|myeloma|melanoma|sarcoma|glioblastoma|glioma|"
                  r"neoplas|nsclc|metasta|oncolog|myelodysplastic|mesothelioma"),
    ("psiquiatria", r"depress|schizophren|bipolar|anxiety|ptsd|adhd|insomnia|autism|agitation|psychos|"
                    r"substance|alcohol use|opioid use|binge"),
    ("neurologia", r"alzheimer|parkinson|epilep|seizure|sclerosis|\bals\b|migraine|neuropath|huntington|ataxia|"
                   r"dystroph|spinal muscular|myasthenia|tremor|dementia|stroke|narcolep|rett|dravet|lennox"),
    ("infecciosas", r"infect|viral|virus|\bhiv\b|hepatitis b|influenza|covid|sars-cov|bacteri|vaccin|\brsv\b|"
                    r"fungal|candid|pneumonia|sepsis|urinary tract|gonorr|malaria|tubercul|c\. ?diff"),
    ("hematologia", r"an(a)?emia|h(a)?emophilia|sickle|thalass|thrombocytopen|neutropen|hemoglobin|"
                    r"paroxysmal|amyloidosis|iron"),
    ("oftalmologia", r"macular|retin|glaucoma|\beye\b|ocular|dry eye|uveitis|keratit|myopia|presbyopia|thyroid eye"),
    ("respiratorio", r"pulmonary|copd|asthma|cystic fibrosis|bronchiectasis|lung disease|\bipf\b|cough"),
    ("dermatologia", r"acne|alopecia|vitiligo|epidermolysis|hidradenitis|rosacea|wound|skin"),
    ("inmunologia", r"arthritis|lupus|psoriasis|dermatitis|eczema|colitis|crohn|bowel disease|urticaria|"
                    r"\biga\b|nephropathy|sjogren|vasculitis|gout|celiac|eosinophil|myositis|scleroderma"),
    ("cardiometab", r"hypertension|heart|cardi|obes|diabet|lipid|cholesterol|nash|mash|steatohepatitis|"
                    r"kidney|renal|hyperkal|lipoprotein|triglycer|atheroscl|weight|metabolic|hypogly"),
]
PALABRAS_COMPARADOR = re.compile(r"placebo|vehicle|standard of care|best supportive|saline|sham|matching", re.I)


# ------------------------------------------------------------------ piezas puras (sin internet)
def area_de(texto: str) -> str:
    t = (texto or "").lower()
    for area, patron in AREAS:
        if re.search(patron, t):
            return area
    return "otras"


def leer_estudio(est: dict) -> dict:
    """Un estudio de la API v2 de ClinicalTrials.gov → fila plana con lo que usa la nota."""
    ps = est.get("protocolSection") or {}
    ide, st = ps.get("identificationModule") or {}, ps.get("statusModule") or {}
    dis, arm = ps.get("designModule") or {}, ps.get("armsInterventionsModule") or {}
    info = dis.get("designInfo") or {}
    grupos = arm.get("armGroups") or []
    fármacos = [i.get("name") or "" for i in arm.get("interventions") or []
                if (i.get("type") or "").upper() in ("DRUG", "BIOLOGICAL", "GENETIC", "COMBINATION_PRODUCT", "")]
    condiciones = (ps.get("conditionsModule") or {}).get("conditions") or []
    return dict(
        nct=ide.get("nctId"), titulo=(ide.get("briefTitle") or "")[:200],
        patrocinador=(((ps.get("sponsorCollaboratorsModule") or {}).get("leadSponsor") or {}).get("name") or ""),
        estado=st.get("overallStatus"), fin_principal=(st.get("primaryCompletionDateStruct") or {}).get("date"),
        fin_tipo=(st.get("primaryCompletionDateStruct") or {}).get("type"),
        fases=dis.get("phases") or [], condiciones=condiciones[:4],
        farmacos=[f for f in fármacos if f and not PALABRAS_COMPARADOR.search(f)][:4],
        aleatorizado=(info.get("allocation") or "").upper() == "RANDOMIZED",
        ciego=((info.get("maskingInfo") or {}).get("masking") or "NONE").upper(),
        con_comparador=any((g.get("type") or "").upper() in ("PLACEBO_COMPARATOR", "ACTIVE_COMPARATOR", "SHAM_COMPARATOR")
                           for g in grupos) or any(PALABRAS_COMPARADOR.search(i.get("name") or "")
                                                   for i in arm.get("interventions") or []),
        pacientes=(dis.get("enrollmentInfo") or {}).get("count"),
        n_objetivos=len((ps.get("outcomesModule") or {}).get("primaryOutcomes") or []),
        objetivo=(((ps.get("outcomesModule") or {}).get("primaryOutcomes") or [{}])[0].get("measure") or "")[:160],
        con_resultados=bool(est.get("hasResults")),
        area=area_de(" ".join(condiciones) + " " + (ide.get("briefTitle") or "")),
    )


def indice_sec(tickers_json: dict) -> dict[str, str]:
    """{'0': {'ticker','title'}, …} de la SEC → {nombre simple: ticker} (se queda el primer ticker de cada empresa)."""
    out: dict[str, str] = {}
    for x in (tickers_json or {}).values():
        n = nombre_simple(x.get("title"))
        if n and n not in out:
            out[n] = x.get("ticker")
    return out


def ticker_de(patrocinador: str, indice: dict[str, str]) -> str | None:
    n = nombre_simple(patrocinador)
    if not n:
        return None
    if n in indice:
        return indice[n]
    # «Summit Therapeutics Sub Inc» → «summit therapeutics»: se recorta palabra a palabra (mínimo 2 palabras o 8 letras)
    palabras = n.split()
    for k in range(len(palabras) - 1, 0, -1):
        corto = " ".join(palabras[:k])
        if (k >= 2 or len(corto) >= 8) and corto in indice:
            return indice[corto]
    return None


def ventas_musd(facts: dict | None) -> float | None:
    """Ventas del último año completo (M$). Si ya vende mucho, un ensayo mueve menos la acción."""
    g = ((facts or {}).get("facts") or {}).get("us-gaap") or {}
    anuales = []
    for n in ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"):
        for v in ((g.get(n) or {}).get("units") or {}).get("USD") or []:
            ini, fin = _fecha(v.get("start")), _fecha(v.get("end"))
            if ini and fin and 330 <= (fin - ini).days <= 380:
                anuales.append(v)
    if not anuales:
        return None
    ultimo = max(v["end"] for v in anuales)   # el último año; si hay trozos (segmentos), el total es el mayor
    return round(max(v["val"] for v in anuales if v["end"] == ultimo) / 1e6, 1)


def meses_de_caja(facts: dict | None) -> float | None:
    """Meses que aguanta la caja (caja + inversiones a corto) al ritmo de gasto del último año (flujo operativo).
    999 = no quema caja. None = sin datos (empresas extranjeras con IFRS, etc.)."""
    g = ((facts or {}).get("facts") or {}).get("us-gaap") or {}

    def ultimo(nombres, anual=False):
        mejor = None
        for n in nombres:
            for v in ((g.get(n) or {}).get("units") or {}).get("USD") or []:
                if anual:
                    ini, fin = _fecha(v.get("start")), _fecha(v.get("end"))
                    if not ini or not fin or not (330 <= (fin - ini).days <= 380):
                        continue
                if mejor is None or (v.get("end") or "") > mejor["end"]:
                    mejor = v
            if mejor:
                return mejor
        return None
    caja = ultimo(["CashAndCashEquivalentsAtCarryingValue",
                   "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"])
    if not caja:
        return None
    inv = ultimo(["ShortTermInvestments", "MarketableSecuritiesCurrent", "AvailableForSaleSecuritiesDebtSecuritiesCurrent"])
    total = caja["val"] + (inv["val"] if inv and inv.get("end") == caja.get("end") else 0)
    flujo = ultimo(["NetCashProvidedByUsedInOperatingActivities"], anual=True)
    if not flujo:
        return None
    if flujo["val"] >= 0:
        return 999.0
    return round(total / (-flujo["val"] / 12), 1)


def puntuar(e: dict, cfg: dict, extra: dict | None = None) -> dict:
    """Nota 0-100 en 7 piezas. `extra` = {cap_musd, meses_caja, fase2_auto, ficha}. Devuelve nota + piezas + motivo."""
    extra = extra or {}
    ficha = extra.get("ficha") or {}
    areas = cfg.get("areas") or {}
    tasa = (areas.get(e["area"]) or areas.get("otras") or {}).get("tasa", 0.58)
    p = {}
    p["area"] = round(max(0, min(20, (tasa - 0.45) / 0.25 * 15 + 5)))
    f2 = ficha.get("fase2")
    if f2:
        p["fase2"] = {"fuerte": 20, "moderada": 12, "debil": 4, "sin_fase2": 2}.get(f2, 8)
    else:
        p["fase2"] = {"con_resultados": 13, "terminada": 10, "en_marcha": 6}.get(extra.get("fase2_auto"), 4)
    p["mecanismo"] = {"validado": 10, "nuevo": 4}.get(ficha.get("mecanismo"), 6)
    n = e.get("n_objetivos") or 0
    p["objetivo"] = 10 if n == 1 else 7 if n == 2 else 4 if n >= 3 else 0
    pac = e.get("pacientes") or 0
    p["diseno"] = (5 if e.get("aleatorizado") else 0) + (4 if e.get("ciego") in ("DOUBLE", "TRIPLE", "QUADRUPLE") else
                                                       1 if e.get("ciego") == "SINGLE" else 0) \
        + (3 if e.get("con_comparador") else 0) + (3 if pac >= 150 else 1 if pac >= 60 else 0)
    m = extra.get("meses_caja")
    p["caja"] = 6 if m is None else 15 if m >= 24 else 10 if m >= 12 else 4 if m >= 6 else 0
    cap = extra.get("cap_musd")
    p["palanca"] = 5 if cap is None else 10 if cap < 300 else 9 if cap < 1000 else 7 if cap < 2000 else 4 if cap < 5000 else 1
    if (extra.get("ventas_musd") or 0) >= 100:   # ya vende: el ensayo no es «todo o nada»
        p["palanca"] = max(0, p["palanca"] - 6)
    if extra.get("ya_aprobado"):                 # el fármaco ya está aprobado: es una ampliación, no un salto
        p["palanca"] = 0
        p["aprobado"] = -15
    nota = sum(p.values())
    ajuste = {"fuerte": 0.10, "moderada": 0.03, "debil": -0.10, "sin_fase2": -0.12}.get(f2, 0)
    return dict(nota=nota, piezas=p, prob_aprox=round(max(0.2, min(0.85, tasa + ajuste)), 2), tasa_area=tasa)


def fecha_lectura(fin_principal: str | None, hoy: date, meses: int = 3) -> tuple[str | None, int | None]:
    d = _fecha(fin_principal)
    if not d:
        return None, None
    lect = d + timedelta(days=int(meses * 30.4))
    if lect < hoy:
        return None, None   # ya terminó y la empresa no ha dado fecha: NO es un evento de hoy
    return lect.isoformat(), (lect - hoy).days


def fase2_auto(ensayos_f2: list[dict], farmacos: list[str]) -> str | None:
    """¿La misma empresa probó ese fármaco en fase 2? con_resultados > terminada > en_marcha > None."""
    claves = {re.sub(r"[^a-z0-9]", "", f.lower()) for f in farmacos if len(f) >= 4}
    if not claves:
        return None
    mejor = None
    for x in ensayos_f2:
        nombres = {re.sub(r"[^a-z0-9]", "", f.lower()) for f in x.get("farmacos") or []}
        if not any(c in n or n in c for c in claves for n in nombres if len(n) >= 4):
            continue
        nivel = "con_resultados" if x.get("con_resultados") else "terminada" if x.get("estado") == "COMPLETED" else "en_marcha"
        orden = ["en_marcha", "terminada", "con_resultados"]
        if mejor is None or orden.index(nivel) > orden.index(mejor):
            mejor = nivel
    return mejor


def motivo(e: dict, r: dict, extra: dict, cfg: dict) -> str:
    areas = cfg.get("areas") or {}
    trozos = [f"{(areas.get(e['area']) or {}).get('nombre', 'Otras')}: suele salir bien ~{round(r['tasa_area'] * 100)} % de las fases 3"]
    f2 = (extra.get("ficha") or {}).get("fase2") or {"con_resultados": "fase 2 del mismo fármaco con resultados publicados",
                                                     "terminada": "fase 2 del mismo fármaco terminada",
                                                     "en_marcha": "fase 2 aún en marcha"}.get(extra.get("fase2_auto"), "sin fase 2 propia en ClinicalTrials.gov")
    trozos.append(f"fase 2: {f2}")
    trozos.append(("aleatorizado" if e.get("aleatorizado") else "sin sorteo") + (", doble ciego" if e.get("ciego") in ("DOUBLE", "TRIPLE", "QUADRUPLE") else "")
                  + (f", {e['pacientes']} pacientes" if e.get("pacientes") else ""))
    if (extra.get("ventas_musd") or 0) >= 100:
        trozos.append(f"ya vende ~{extra['ventas_musd']:.0f} M$/año: el ensayo mueve menos la acción")
    ap = extra.get("ya_aprobado")
    if ap:
        trozos.append(f"⚠️ el fármaco YA está aprobado ({ap.get('marca') or 'FDA'}): este ensayo amplía su uso, no es todo o nada")
    m = extra.get("meses_caja")
    if m is not None:
        trozos.append("no quema caja" if m >= 999 else f"caja para ~{m:.0f} meses")
    return "; ".join(trozos) + "."


# ------------------------------------------------------------------ descargas (solo funcionan en GitHub Actions)
def _ct(params: dict) -> list[dict]:
    estudios, token = [], None
    for _ in range(20):
        q = dict(params, pageSize=1000, fields=CAMPOS, **({"pageToken": token} if token else {}))
        r = _get(f"{CT_API}?{urllib.parse.urlencode(q)}", cab={"Accept": "application/json"})
        if r is None and "fields" in q:   # por si la API no acepta la lista de campos
            q.pop("fields")
            r = _get(f"{CT_API}?{urllib.parse.urlencode(q)}", cab={"Accept": "application/json"})
        if not r:
            break
        estudios += r.get("studies") or []
        token = r.get("nextPageToken")
        if not token:
            break
        time.sleep(0.4)
    return estudios


def censo(hoy: date, cfg: dict) -> list[dict]:
    c = cfg.get("censo") or {}
    desde, hasta = hoy - timedelta(days=c.get("dias_atras", 120)), hoy + timedelta(days=c.get("dias_adelante", 365))
    adv = (f"AREA[Phase]PHASE3 AND AREA[LeadSponsorClass]INDUSTRY AND "
           f"AREA[PrimaryCompletionDate]RANGE[{desde.isoformat()},{hasta.isoformat()}]")
    filas = [leer_estudio(s) for s in _ct({"filter.advanced": adv, "filter.overallStatus": ESTADOS})]
    # Terminados que ya publicaron resultados en la web del registro: ya no hay sorpresa pendiente.
    return [f for f in filas if not (f["estado"] == "COMPLETED" and f["con_resultados"])]


def fase2_de(patrocinador: str) -> list[dict]:
    q = nombre_simple(patrocinador)
    if len(q) < 3:
        return []
    return [leer_estudio(s) for s in _ct({"query.lead": q, "filter.advanced": "AREA[Phase]PHASE2"})][:300]


def caps_yahoo(tickers: list[str]) -> dict[str, dict]:
    out = {}
    try:
        import yfinance as yf
    except ImportError:
        return out
    for t in tickers:
        try:
            fi = yf.Ticker(t).fast_info
            cap, pr = fi.get("market_cap") or fi.get("marketCap"), fi.get("last_price") or fi.get("lastPrice")
            if cap:
                out[t] = dict(cap_musd=round(cap / 1e6, 1), precio=round(float(pr), 2) if pr else None)
        except Exception:  # noqa: BLE001
            continue
        time.sleep(0.15)
    return out


def caja_sec(tickers: list[str], ciks: dict[str, str], ventas: dict | None = None) -> dict[str, float]:
    from .sec_cuentas import SEC_FACTS, _get_gz
    out = {}
    for t in tickers:
        cik = ciks.get(t)
        if not cik:
            continue
        facts = _get_gz(SEC_FACTS.format(cik=cik))
        if ventas is not None:
            ventas[t] = ventas_musd(facts)
        m = meses_de_caja(facts)
        if m is not None:
            out[t] = m
        time.sleep(0.15)
    return out


def aprobado_de(farmacos: list[str], ticker: str, cfg: dict, fda: dict | None = None) -> dict | None:
    """¿El fármaco del ensayo ya está aprobado por la FDA? Primero la lista a mano (config `ya_aprobados`,
    con fuente), después lo que devolvió openFDA (`fda` = {nombre_en_minúsculas: {marca, empresa, fecha}})."""
    a_mano = (cfg.get("ya_aprobados") or {}).get(ticker)
    if a_mano:
        claves = [k.lower() for k in a_mano.get("farmacos") or []]
        if not claves or any(k in f.lower() for f in farmacos for k in claves):
            return dict(a_mano, origen="lista revisada a mano")
    for f in farmacos:
        for nombre in _nombres_farmaco(f):
            if fda and nombre in fda:
                return dict(fda[nombre], origen="openFDA (Drugs@FDA)")
    return None


def _nombres_farmaco(texto: str) -> list[str]:
    """«Erythropoiesis-Stimulating Agent (ESA), Vadadustat» → ['vadadustat', ...]: palabras de 6+ letras."""
    return [w for w in re.findall(r"[a-z][a-z\-]{5,}", texto.lower())
            if w not in {"tablet", "tablets", "injection", "solution", "topical", "cream", "placebo", "capsule",
                         "capsules", "matching", "intravenous", "subcutaneous", "standard", "agent", "stimulating",
                         "erythropoiesis-stimulating", "followed", "second", "implant", "hydrogel", "intravitreal"}]


def fda_aprobados(ensayos: list[dict]) -> dict:
    """Consulta gratuita a openFDA (Drugs@FDA, sin clave). Solo cuenta si la empresa que lo vende es la misma
    del ensayo (así no marca como «aprobado» el fármaco de la competencia que se usa de comparador)."""
    out = {}
    for e in ensayos:
        primera = (nombre_simple(e.get("patrocinador") or "").split() or [""])[0].lower()
        for f in e.get("farmacos") or []:
            for n in _nombres_farmaco(f):
                if n in out or len(out) > 400:
                    continue
                q = urllib.parse.quote(f'openfda.generic_name:"{n}"')
                d = _get(f"https://api.fda.gov/drug/drugsfda.json?search={q}&limit=5") or {}
                for r in d.get("results") or []:
                    emp = (r.get("sponsor_name") or "").lower()
                    if primera and len(primera) > 3 and primera in emp:
                        marca = ((r.get("products") or [{}])[0].get("brand_name") or "").title()
                        out[n] = dict(marca=marca, empresa=r.get("sponsor_name"), fuente="https://open.fda.gov (Drugs@FDA)")
                        break
                time.sleep(0.25)
    return out


def juntar_repetidos(filas: list[dict]) -> list[dict]:
    """Varios ensayos del mismo fármaco y enfermedad de una empresa = una sola lectura en la lista (antes salían
    duplicados, p. ej. CLDX o VKTX dos veces). Se queda la de lectura más próxima y cuenta cuántos hay."""
    grupos: dict = {}
    for f in filas:
        clave = (f["ticker"], (f.get("farmaco") or "").split(",")[0].strip().lower()[:30],
                 (f.get("enfermedad") or "").split(",")[0].strip().lower()[:30])
        grupos.setdefault(clave, []).append(f)
    out = []
    for g in grupos.values():
        g.sort(key=lambda f: (f["dias"] if f["dias"] is not None else 9999, -f["nota"]))
        prim = dict(g[0], ensayos_iguales=len(g), nct_otros=[x["nct"] for x in g[1:]])
        out.append(prim)
    return out


# ------------------------------------------------------------------ montaje
def montar(ensayos: list[dict], cfg: dict, hoy: date, info: dict[str, dict], fase2: dict[str, list[dict]],
           caja: dict[str, float], fda: dict | None = None) -> list[dict]:
    """Ensayos con ticker → una fila por ensayo, con nota. Puro: recibe todo lo descargado."""
    c, fichas = cfg.get("censo") or {}, cfg.get("fichas") or {}
    filas = []
    for e in ensayos:
        t = e.get("ticker")
        if not t or t not in info:
            continue
        cap = info[t].get("cap_musd")
        if cap is None or not (c.get("cap_min_musd", 30) <= cap <= c.get("cap_max_musd", 8000)):
            continue
        extra = dict(cap_musd=cap, meses_caja=caja.get(t), ventas_musd=info[t].get("ventas_musd"), ficha=fichas.get(t) or {},
                     fase2_auto=fase2_auto(fase2.get(t) or [], e.get("farmacos") or []),
                     ya_aprobado=aprobado_de(e.get("farmacos") or [], t, cfg, fda))
        r = puntuar(e, cfg, extra)
        lect, dias = fecha_lectura(e.get("fin_principal"), hoy, c.get("meses_hasta_datos", 3))
        filas.append(dict(ticker=t, empresa=e["patrocinador"], nct=e["nct"], titulo=e["titulo"],
                          farmaco=", ".join(e.get("farmacos") or [])[:80], area=e["area"],
                          enfermedad=", ".join(e.get("condiciones") or [])[:100], estado=e["estado"],
                          fin_principal=e["fin_principal"], lectura_estimada=lect, dias=dias,
                          terminado_sin_fecha=lect is None and bool(e.get("fin_principal")),
                          pacientes=e.get("pacientes"), objetivo=e.get("objetivo"), cap_musd=cap,
                          precio=info[t].get("precio"), ventas_musd=info[t].get("ventas_musd"), meses_caja=caja.get(t), fase2_auto=extra["fase2_auto"],
                          ficha=extra["ficha"] or None, ya_aprobado=extra["ya_aprobado"], **r, motivo=motivo(e, r, extra, cfg),
                          fuente=f"https://clinicaltrials.gov/study/{e['nct']}"))
    filas = juntar_repetidos(filas)
    # Cuántas fases 3 tiene cada empresa en la ventana: con 1 sola, el día de la lectura se juega casi todo.
    por = {}
    for f in filas:
        por[f["ticker"]] = por.get(f["ticker"], 0) + 1
    for f in filas:
        f["fases3_empresa"] = por[f["ticker"]]
    filas.sort(key=lambda f: (-f["nota"], f["dias"] if f["dias"] is not None else 999))
    return filas


def ejecutar(hoy: date | None = None) -> Path:
    hoy = hoy or date.today()
    cfg = cargar("fase3")
    ensayos = censo(hoy, cfg)
    sec = _get(SEC_TICKERS) or {}
    indice = indice_sec(sec)
    ciks = {x["ticker"]: str(x["cik_str"]).zfill(10) for x in sec.values()}
    for e in ensayos:
        e["ticker"] = ticker_de(e["patrocinador"], indice)
    tickers = sorted({e["ticker"] for e in ensayos if e.get("ticker")})
    info = caps_yahoo(tickers)
    c = cfg.get("censo") or {}
    validos = [t for t in tickers if t in info and c.get("cap_min_musd", 30) <= info[t]["cap_musd"] <= c.get("cap_max_musd", 8000)]
    nombres = {e["ticker"]: e["patrocinador"] for e in ensayos if e.get("ticker") in validos}
    fase2 = {t: fase2_de(nombres[t]) for t in validos[: c.get("max_empresas_fase2", 160)]}
    ventas: dict = {}
    caja = caja_sec(validos, ciks, ventas)
    for t, v in ventas.items():
        info[t]["ventas_musd"] = v
    fda = fda_aprobados([e for e in ensayos if e.get("ticker") in validos])
    filas = montar(ensayos, cfg, hoy, info, fase2, caja, fda)
    return guardar(filas, cfg, hoy, dict(ensayos_fase3=len(ensayos), con_ticker=sum(1 for e in ensayos if e.get("ticker")),
                                         empresas=len(validos)))


def guardar(filas: list[dict], cfg: dict, hoy: date, cuentas: dict, base: Path | None = None) -> Path:
    out = base or Path(ruta("investigacion", "fase3"))
    (out / "historico").mkdir(parents=True, exist_ok=True)
    datos = dict(actualizado=hoy.isoformat(), cuentas=cuentas, tamano=cfg.get("tamano"),
                 fda=[f for f in cfg.get("fda") or [] if (_fecha(f.get("fecha")) or hoy) >= hoy],
                 areas={k: v for k, v in (cfg.get("areas") or {}).items()}, filas=filas)
    (out / "radar.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(out / "historico" / f"radar-{hoy.isoformat()}.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["fecha", "ticker", "nct", "lectura_estimada", "nota", "prob_aprox", "precio", "cap_musd"])
        for f in filas:
            w.writerow([hoy.isoformat(), f["ticker"], f["nct"], f["lectura_estimada"], f["nota"], f["prob_aprox"],
                        f["precio"], f["cap_musd"]])
    (out / "radar.md").write_text(informe(datos), encoding="utf-8")
    return out / "radar.json"


def informe(d: dict, top: int = 25) -> str:
    filas, t = d["filas"], d.get("tamano") or {}
    pronto = [f for f in filas if f["dias"] is not None and f["dias"] <= 90]
    c = d.get("cuentas") or {}
    lin = [f"# Radar de fases III · {d['actualizado']}", "",
           "**Resumen en 5 líneas**",
           f"1. {c.get('ensayos_fase3', '?')} ensayos de fase 3 de empresas terminan entre hace 4 meses y dentro de 12; "
           f"{len(filas)} son de {len({f['ticker'] for f in filas})} empresas cotizadas de menos de 8.000 M$.",
           f"2. {len(pronto)} pueden dar datos en los próximos 90 días.",
           (f"3. Mejor nota: {filas[0]['ticker']} ({filas[0]['nota']}/100, {filas[0]['farmaco'] or 's/d'})." if filas else "3. Sin candidatas hoy."),
           "4. ⚠️ Alto riesgo: el día de los datos la acción puede subir +80 % o caer −70 %. El stop no protege.",
           f"5. Tamaño: {t.get('por_apuesta_pct', 1.5)} % del capital por apuesta, máx. {t.get('total_binarias_pct', 10)} % entre todas, "
           f"en {t.get('min_apuestas', 5)} o más lecturas distintas.", "",
           "_Fuentes: ClinicalTrials.gov (fechas del ensayo), SEC (caja), Yahoo (precio y tamaño). Sin IA. "
           "«Lectura est.» = fin del objetivo principal + ~3 meses: es una ESTIMACIÓN, no una fecha anunciada; la fecha real la da la empresa. "
           "«Terminado, sin fecha» = el ensayo ya acabó y la empresa no ha dicho cuándo publica._", "",
           "| # | ticker | nota | prob. aprox. | lectura est. | fármaco | enfermedad | cap. M$ | caja (meses) | ensayo |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for i, f in enumerate(filas[:top], 1):
        caja = "—" if f["meses_caja"] is None else "sin quema" if f["meses_caja"] >= 999 else f"{f['meses_caja']:.0f}"
        lin.append(f"| {i} | {f['ticker']} | {f['nota']} | {round(f['prob_aprox'] * 100)} % | {f['lectura_estimada'] or 'terminado, sin fecha'} | "
                   f"{f['farmaco'][:30]} | {f['enfermedad'][:40]} | {f['cap_musd']:.0f} | {caja} | [{f['nct']}]({f['fuente']}) |")
    if d.get("fda"):
        lin += ["", "## Decisiones de la FDA ya con fecha (selección de salud 30-nov)", ""]
        lin += [f"- **{x['ticker']}** {x['fecha']}: {x['que']} _(fuente: {x['fuente']})_" for x in d["fda"]]
    lin += ["", "## Cómo se calcula la nota (0-100)", "",
            "Área 20 (tasa histórica de éxito) · Fase 2 previa 20 · Mecanismo 10 · Objetivo principal claro 10 · "
            "Diseño 15 (sorteo, doble ciego, placebo, tamaño) · Caja 15 (≥24 meses = 15) · Palanca 10 (más pequeña = más subida posible).",
            "La fase 2 «fuerte/moderada/débil» y el mecanismo los apunta Claude a mano en `config/fase3.yaml` (fichas) con su fuente.", ""]
    return "\n".join(lin)
