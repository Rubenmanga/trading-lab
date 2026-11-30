from datetime import date

from tradinglab.intradia import control_riesgo as cr

LIM = dict(cr.LIMITES)
HOY = date(2026, 12, 2)  # miércoles


def ops(*pares):
    return [{"dia": d, "R": r} for d, r in pares]


def test_sin_operaciones_puede_abrir():
    r = cr.evaluar([], HOY, 1.0, LIM)
    assert r["puede_abrir"] and r["resultado_total_pct"] == 0


def test_tope_diario():
    r = cr.evaluar(ops(("2026-12-02", -1), ("2026-12-02", -1), ("2026-12-02", -1)), HOY, 1.0, LIM)
    assert not r["puede_abrir"] and r["resultado_dia_pct"] == -3.0


def test_tope_semanal_solo_cuenta_desde_el_lunes():
    viejas = ops(*[("2026-11-27", -1)] * 6)          # viernes pasado: no cuenta en la semana
    r = cr.evaluar(viejas + ops(("2026-12-01", 2)), HOY, 1.0, {**LIM, "tope_caida_total_pct": 99, "racha_perdidas_pausa": 99})
    assert r["resultado_semana_pct"] == 2.0 and r["puede_abrir"]
    r = cr.evaluar(ops(("2026-11-30", -2), ("2026-12-01", -2), ("2026-12-01", -2)), HOY, 1.0, LIM)
    assert not r["puede_abrir"] and any("semana" in m for m in r["motivos"])


def test_parada_total_y_reanudar():
    malas = ops(("2026-11-10", 3), *[("2026-11-1%d" % i, -1) for i in range(1, 9)], ("2026-11-20", -1),
                ("2026-11-21", -1), ("2026-11-24", -1))
    lim = {**LIM, "racha_perdidas_pausa": 99}
    r = cr.evaluar(malas, HOY, 1.0, lim)
    assert r["caida_desde_maximo_pct"] >= 10 and not r["puede_abrir"]
    assert cr.evaluar(malas, HOY, 1.0, lim, reanudar_desde="2026-11-25")["puede_abrir"]


def test_racha_de_perdidas():
    r = cr.evaluar(ops(*[("2026-12-01", -0.1)] * 5), HOY, 1.0, LIM)
    assert not r["puede_abrir"] and r["racha_perdidas"] == 5


def test_dinero_en_juego():
    r = cr.evaluar([], HOY, 1.0, LIM, abiertas=3)
    assert r["en_juego_pct"] == 3.0 and not r["puede_abrir"]


def test_liston_real():
    cfg = {"liston_real": dict(cr.LISTON)}
    cuenta = cr.evaluar([], HOY, 1.0, LIM)
    assert not cr.liston("x", [0.19, 0.3], 10, 0.3, cuenta, cfg)["lista"]       # pocas operaciones
    assert not cr.liston("x", [-0.01, 0.3], 50, 0.3, cuenta, cfg)["lista"]      # backtest dudoso
    assert cr.liston("x", [0.19, 0.3], 50, 0.2, cuenta, cfg)["lista"]


def test_puede_abrir_frena_si_falla(tmp_path, monkeypatch):
    monkeypatch.setattr(cr, "cargar_cfg", lambda: (_ for _ in ()).throw(ValueError("roto")))
    ok, motivos = cr.puede_abrir(tmp_path / "no.csv", 15, 1, HOY)
    assert not ok and "roto" in motivos[0]


def test_config_del_repo_es_demo():
    cfg = cr.cargar_cfg()
    assert cfg["modo_cuenta"] == "demo" and cfg["paso_a_real"]["activar"] is False
