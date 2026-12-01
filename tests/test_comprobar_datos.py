"""Comprobación automática de los datos del panel (30-nov-2026)."""
import csv
import json
from datetime import date

from tradinglab.medio_plazo.comprobar_datos import revisar
from tradinglab.medio_plazo.novedades import sin_articulo


def _base(tmp_path, entrada_lista="9.8"):
    inv = tmp_path / "investigacion"
    (inv / "seleccion").mkdir(parents=True)
    (inv / "fase3").mkdir()
    (inv / "propuestas").mkdir()
    (tmp_path / "config").mkdir()
    (inv / "seleccion" / "seleccion.json").write_text(json.dumps(dict(estado="publicada", filas=[dict(
        ticker="ZVRA", entrada=9.8, stop=7.7, objetivo=14, fecha_precio="2026-11-27", catalizadores=[])])))
    with open(inv / "watchlist.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["ticker", "zona_entrada_max", "stop_tesis", "precio_objetivo_12m"])
        w.writerow(["ZVRA", entrada_lista, "7.7", "14"])
    (tmp_path / "config" / "mi_cartera.csv").write_text("ticker,estado\nSLS,abierta\n")
    return inv


def test_todo_cuadra(tmp_path):
    _base(tmp_path)
    assert revisar(tmp_path, date(2026, 11, 30)) == []


def test_lista_y_seleccion_con_niveles_distintos(tmp_path):
    _base(tmp_path, entrada_lista="9.5")
    P = revisar(tmp_path, date(2026, 11, 30))
    assert any(p["gravedad"] == "grave" and "entrada distinta" in p["problema"] for p in P)


def test_radar_fecha_inventada_y_repetidos(tmp_path):
    inv = _base(tmp_path)
    fila = dict(ticker="AKBA", nct="N1", farmaco="Vadadustat", enfermedad="Anemia", fin_principal="2026-08-12",
                lectura_estimada="2026-11-30")
    (inv / "fase3" / "radar.json").write_text(json.dumps(dict(actualizado="2026-11-30", filas=[fila, dict(fila, nct="N2")],
                                                              fda=[dict(ticker="X", fecha="2026-12-22")])))
    P = revisar(tmp_path, date(2026, 11, 30))
    txt = " ".join(p["problema"] for p in P)
    assert "terminó el 2026-08-12" in txt and "repetido" in txt and "sin fuente" in txt


def test_ideas_de_acciones_que_ya_no_se_siguen(tmp_path):
    inv = _base(tmp_path)
    (inv / "propuestas" / "2026-11-30.md").write_text(
        "| ticker | idea | precio | entrada | stop | objetivo | motivo |\n|---|---|---|---|---|---|---|\n"
        "| PGY | comprar_en_zona | 14.9 | 14.2 | 12.5 | 25 | x |\n")
    assert any("PGY ya no se sigue" in p["problema"] for p in revisar(tmp_path, date(2026, 11, 30)))


def test_sin_articulo():
    assert sin_articulo("https://www.quantisnow.com/sec-api/full-text-search")
    assert sin_articulo("https://fiscal.ai")
    assert not sin_articulo("https://www.sec.gov/Archives/edgar/data/1390478/x.htm")
    assert not sin_articulo("")
