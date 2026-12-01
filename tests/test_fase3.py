from datetime import date, timedelta

import yaml

from tradinglab.common.config import ruta
from tradinglab.medio_plazo import carpeta_dia, fase3
from tradinglab.medio_plazo import fase3_backtest as bt

CFG = yaml.safe_load(open(ruta("config", "fase3.yaml"), encoding="utf-8"))
HOY = date(2026, 11, 30)


def _estudio(**kw):
    base = {"protocolSection": {
        "identificationModule": {"nctId": "NCT01", "briefTitle": "Drug X in Non-Small Cell Lung Cancer"},
        "statusModule": {"overallStatus": "ACTIVE_NOT_RECRUITING", "primaryCompletionDateStruct": {"date": "2027-02"}},
        "sponsorCollaboratorsModule": {"leadSponsor": {"name": "Summit Therapeutics Inc."}},
        "conditionsModule": {"conditions": ["NSCLC"]},
        "designModule": {"phases": ["PHASE3"], "enrollmentInfo": {"count": 420},
                         "designInfo": {"allocation": "RANDOMIZED", "maskingInfo": {"masking": "DOUBLE"}}},
        "armsInterventionsModule": {"armGroups": [{"type": "EXPERIMENTAL"}, {"type": "PLACEBO_COMPARATOR"}],
                                    "interventions": [{"type": "DRUG", "name": "Ivonescimab"},
                                                      {"type": "DRUG", "name": "Placebo"}]},
        "outcomesModule": {"primaryOutcomes": [{"measure": "Progression-free survival"}]}}, "hasResults": False}
    base.update(kw)
    return base


def test_leer_estudio_y_area():
    e = fase3.leer_estudio(_estudio())
    assert e["nct"] == "NCT01" and e["area"] == "oncologia"
    assert e["farmacos"] == ["Ivonescimab"] and e["aleatorizado"] and e["con_comparador"]
    assert e["ciego"] == "DOUBLE" and e["n_objetivos"] == 1
    assert fase3.area_de("Major Depressive Disorder") == "psiquiatria"
    assert fase3.area_de("Hypertension") == "cardiometab"
    assert fase3.area_de("algo raro") == "otras"


def test_ticker_de_sponsor():
    ind = fase3.indice_sec({"0": {"ticker": "SMMT", "title": "Summit Therapeutics Inc."},
                            "1": {"ticker": "PFE", "title": "PFIZER INC"}})
    assert fase3.ticker_de("Summit Therapeutics Inc.", ind) == "SMMT"
    assert fase3.ticker_de("Summit Therapeutics Sub Inc", ind) == "SMMT"
    assert fase3.ticker_de("Universidad de Nadie", ind) is None


def test_meses_de_caja():
    facts = {"facts": {"us-gaap": {
        "CashAndCashEquivalentsAtCarryingValue": {"units": {"USD": [{"end": "2026-09-30", "val": 100e6}]}},
        "ShortTermInvestments": {"units": {"USD": [{"end": "2026-09-30", "val": 20e6}]}},
        "NetCashProvidedByUsedInOperatingActivities": {"units": {"USD": [
            {"start": "2025-01-01", "end": "2025-12-31", "val": -60e6},
            {"start": "2026-01-01", "end": "2026-09-30", "val": -50e6}]}}}}}
    assert fase3.meses_de_caja(facts) == 24.0      # 120 M$ / 5 M$ al mes
    assert fase3.meses_de_caja({}) is None


def test_puntuar_y_ficha():
    e = fase3.leer_estudio(_estudio())
    sin = fase3.puntuar(e, CFG, dict(cap_musd=500, meses_caja=30))
    con = fase3.puntuar(e, CFG, dict(cap_musd=500, meses_caja=30, ficha={"fase2": "fuerte", "mecanismo": "validado"}))
    assert 0 <= sin["nota"] < con["nota"] <= 100
    assert con["prob_aprox"] > sin["prob_aprox"]
    assert sin["piezas"]["diseno"] == 15 and sin["piezas"]["objetivo"] == 10
    vende = fase3.puntuar(e, CFG, dict(cap_musd=500, meses_caja=30, ventas_musd=300))
    assert vende["piezas"]["palanca"] == sin["piezas"]["palanca"] - 6


def test_fecha_lectura_no_inventa_hoy():
    assert fase3.fecha_lectura("2026-08-12", HOY) == (None, None)   # terminado sin fecha: no es «hoy»
    assert fase3.fecha_lectura("2027-02", HOY)[0] == "2027-05-17"


def test_ventas_toma_el_total_del_ultimo_ano():
    facts = {"facts": {"us-gaap": {"Revenues": {"units": {"USD": [
        {"start": "2025-01-01", "end": "2025-12-31", "val": 0},
        {"start": "2025-01-01", "end": "2025-12-31", "val": 180e6},
        {"start": "2020-01-01", "end": "2020-12-31", "val": 999e6}]}}}}}
    assert fase3.ventas_musd(facts) == 180.0


def test_fase2_auto():
    f2 = [{"farmacos": ["Ivonescimab (AK112)"], "estado": "COMPLETED", "con_resultados": True},
          {"farmacos": ["Otro"], "estado": "RECRUITING", "con_resultados": False}]
    assert fase3.fase2_auto(f2, ["Ivonescimab"]) == "con_resultados"
    assert fase3.fase2_auto(f2, ["Nada"]) is None


def test_montar_filtra_por_tamano_y_guarda(tmp_path):
    e1 = dict(fase3.leer_estudio(_estudio()), ticker="SMMT")
    e2 = dict(fase3.leer_estudio(_estudio()), ticker="PFE", nct="NCT02")
    filas = fase3.montar([e1, e2], CFG, HOY, {"SMMT": {"cap_musd": 900, "precio": 19.8}, "PFE": {"cap_musd": 150000}},
                         {}, {"SMMT": 40})
    assert [f["ticker"] for f in filas] == ["SMMT"]
    assert filas[0]["lectura_estimada"] == "2027-05-17" and filas[0]["fases3_empresa"] == 1
    fase3.guardar(filas, CFG, HOY, {"ensayos_fase3": 2}, tmp_path)
    md = (tmp_path / "radar.md").read_text(encoding="utf-8")
    assert "SMMT" in md and "Resumen en 5 líneas" in md
    assert (tmp_path / "historico" / "radar-2026-11-30.csv").exists()
    # La carpeta del día enseña las de los próximos 60 días (y las fechas de la FDA)
    radar = {"fda": [{"ticker": "MLYS", "fecha": "2026-12-22", "que": "FDA"}],
             "filas": [dict(filas[0], dias=20, nota=70)]}
    lineas = carpeta_dia.fase3_proximas(radar, HOY)
    assert any("MLYS" in x for x in lineas) and any("SMMT" in x for x in lineas)


def _serie(salto_dia: int, salto: float, n=200):
    d0, out, p = date(2024, 1, 1), [], 10.0
    for i in range(n):
        p = p * (1 + salto) if i == salto_dia else p * 1.002
        out.append((d0 + timedelta(days=i), p))
    return out


def test_medir_encuentra_el_dia():
    s = _serie(120, 0.8)
    m = bt.medir(s, s[118][0], "positivo")      # fecha apuntada 2 días antes: lo encuentra igual
    assert m["dia_noticia"] == s[120][0].isoformat() and m["reaccion_pct"] == 80.0
    assert m["previo_60_pct"] > 0 and not m["contradice"]
    assert bt.medir(s, s[120][0], "negativo")["contradice"]


def test_resumir_y_informe():
    filas = [dict(ticker="A", fecha="2024-01-01", resultado="positivo", farmaco="x", ensayo="y",
                  reaccion_pct=80, previo_60_pct=20, previo_20_pct=5, aguantar_60_pct=110, despues_20_pct=5, despues_60_pct=10, dia_noticia="2024-01-01"),
             dict(ticker="B", fecha="2024-02-01", resultado="negativo", farmaco="x", ensayo="y",
                  reaccion_pct=-70, previo_60_pct=15, previo_20_pct=5, aguantar_60_pct=-65, despues_20_pct=-5, despues_60_pct=-10, dia_noticia="2024-02-01"),
             dict(ticker="C", fecha="2024-03-01", resultado="negativo", farmaco="x", ensayo="y", sin_precios=True)]
    r = bt.resumir(filas)
    assert r["medidos"] == 2 and r["valor_esperado_aguantar"]["0.5"] == 22.5
    assert 0 < r["prob_equilibrio"] < 1
    assert "Resumen en 5 líneas" in bt.informe(dict(actualizado="2026-11-30", resumen=r, filas=filas))


def test_casos_csv_valido():
    casos = bt.leer_casos()
    assert len(casos) >= 20
    assert all(c["resultado"] in ("positivo", "negativo") for c in casos)
    assert all(date.fromisoformat(c["fecha"]) for c in casos)


def test_ya_aprobado_y_repetidos():
    from tradinglab.medio_plazo.fase3 import aprobado_de, juntar_repetidos, puntuar
    cfg = {"ya_aprobados": {"AKBA": {"farmacos": ["vadadustat"], "marca": "Vafseo"}}, "areas": {"otras": {"tasa": 0.58}}}
    assert aprobado_de(["Erythropoiesis-Stimulating Agent (ESA), Vadadustat"], "AKBA", cfg)["marca"] == "Vafseo"
    assert aprobado_de(["Risankizumab"], "MLTX", cfg) is None
    fda = {"tenapanor": {"marca": "Ibsrela"}}
    assert aprobado_de(["Tenapanor 50 MG"], "ARDX", {}, fda)["marca"] == "Ibsrela"
    e = dict(area="otras", n_objetivos=1, pacientes=200, aleatorizado=True, ciego="DOUBLE", con_comparador=True)
    con, sin = puntuar(e, cfg, dict(ya_aprobado={"marca": "X"}, cap_musd=100)), puntuar(e, cfg, dict(cap_musd=100))
    assert con["nota"] == sin["nota"] - 25 and con["piezas"]["palanca"] == 0
    f = dict(ticker="CLDX", nct="A", farmaco="barzolvolimab", enfermedad="Urticaria", dias=10, nota=75)
    out = juntar_repetidos([f, dict(f, nct="B", dias=40)])
    assert len(out) == 1 and out[0]["nct"] == "A" and out[0]["ensayos_iguales"] == 2
