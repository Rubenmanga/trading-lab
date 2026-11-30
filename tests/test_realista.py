"""Prueba de realismo del corto del hueco (laboratorio/realista.py) con datos de juguete."""
import json
from datetime import date

import pandas as pd

from tradinglab.intradia.laboratorio import realista


def _datos(tmp_path):
    carpeta = tmp_path / "investigacion" / "estrategias" / "backtest" / "datos"
    carpeta.mkdir(parents=True)
    filas = []
    for i, f in enumerate(pd.bdate_range("2019-01-01", periods=60).strftime("%Y-%m-%d").tolist()
                          + pd.bdate_range("2023-01-01", periods=60).strftime("%Y-%m-%d").tolist()):
        for sim, precio, ret in (("FACIL", 8.0, 1.0), ("DURA", 1.2, 6.0)):
            filas.append({"fecha": f, "simbolo": sim, "cierre_ant": precio, "hueco": 0.6, "vol_medio14": 1e6,
                          "precio_0935": precio * 1.6, "corto10_ret_pct": ret, "corto15_ret_pct": ret,
                          "corto25_ret_pct": ret})
    pd.DataFrame(filas).to_csv(carpeta / "gainers-2019.csv.gz", index=False)
    pd.DataFrame([{"symbol": "FACIL", "status": "active", "shortable": True, "easy_to_borrow": True, "marginable": True}]
                 ).to_csv(carpeta / "activos-cortables.csv.gz", index=False)
    reg = tmp_path / "investigacion" / "corto-hueco"
    reg.mkdir(parents=True)
    (reg / "registro.csv").write_text("fecha_hora_ny,simbolo,accion,motivo\n2026-11-19 09:34:09,SEAT,candidata,x\n"
                                      "2026-11-19 09:35:02,SEAT,descartada,eToro no permite corto en esta acción\n", encoding="utf-8")
    return carpeta


def test_spread_sube_cuanto_mas_barata():
    s = realista.spread_ida_vuelta(pd.Series([0.5, 3, 50]))
    assert s.iloc[0] > s.iloc[1] > s.iloc[2]


def test_faciles_y_dificiles_y_costes(tmp_path):
    d = realista.cargar_gainers(_datos(tmp_path))
    fa = realista.escenario(d, solo="faciles", coste_real=False)
    du = realista.escenario(d, solo="dificiles", coste_real=False)
    assert fa["n"] == du["n"] == 120
    assert abs(fa["R_medio"] - 1 / 15) < 1e-3 and du["R_medio"] > fa["R_medio"]
    # el coste real del diferencial (3 % en < 1 $... aquí 1,28 $ → 2 %) y el localizador restan
    caro = realista.escenario(d, solo="dificiles", localizador_pct=4.0)
    assert caro["R_medio"] < du["R_medio"]
    assert fa["dentro"]["n"] == 60 and fa["fuera"]["n"] == 60
    assert fa["anual_pct"] > 0


def test_escribir_json_y_md(tmp_path):
    _datos(tmp_path)
    res = realista.escribir(tmp_path, date(2026, 11, 30))
    j = json.loads((tmp_path / "investigacion" / "estrategias" / "realista.json").read_text(encoding="utf-8"))
    assert j["bot_real"]["descartadas_sin_corto"] == 1 and j["bot_real"]["operaciones"] == 0
    assert j["corto_hueco"]["faciles10"]["alcance"] == "demo"
    md = (tmp_path / "investigacion" / "estrategias" / "REALISTA.md").read_text(encoding="utf-8")
    assert md.startswith("# ¿Qué da dinero de verdad?") and "Límites" in md
    assert res["actualizado"] == "2026-11-30"
