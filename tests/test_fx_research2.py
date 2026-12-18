"""Pruebas de invariantes de estrategia del Agente C FX v2."""
from datetime import datetime, timedelta, timezone
import numpy as np
import pandas as pd
import pytest

from tradinglab.fx.research2 import NAMES, prepare, signals, simulate, summarize


def synthetic(n=600):
    # Datos sintéticos SOLO para tests del SOFTWARE, nunca para presumir beneficios.
    start=datetime(2026,11,2,0,tzinfo=timezone.utc)
    rows=[]
    for i in range(n):
        p=1.1 + .0003*np.sin(i/7) + .000002*i
        rows.append({"timestamp":start+timedelta(minutes=5*i),
                     "open":p,"high":p+.00015,"low":p-.00015,
                     "close":p+.00001,"spread_pips":.5})
    return pd.DataFrame(rows)


def test_all_twelve_hypotheses_and_data_integrity():
    f=prepare(synthetic())
    s=signals(f)
    assert set(s.columns)==set(NAMES)
    assert all(x in (-1,0,1) for x in np.unique(s.to_numpy()))
    assert s.iloc[:200].to_numpy().sum()==0


def test_no_future_data_affects_past_signal():
    d=synthetic()
    f=prepare(d)
    original=signals(f).iloc[:490].copy()
    d.loc[490:,"close"]+=.002
    # corrija high/low de esas velas, ya no afectan a las primeras 490
    d.loc[490:,"high"]+=.002
    d.loc[490:,"low"]+=.002
    d.loc[490:,"open"]+=.002
    modified=signals(prepare(d)).iloc[:490]
    pd.testing.assert_frame_equal(original,modified)


def test_cost_multiplier_doubles_spread_without_changing_trade_selection():
    # Mercado plano sintético: una señal forzada permite aislar costes.
    d=synthetic(300)
    d["open"]=1.1
    d["high"]=1.10001
    d["low"]=1.09999
    d["close"]=1.1
    f=prepare(d)
    sig=pd.DataFrame({"dema_band":np.zeros(len(f),dtype=np.int8)})
    sig.loc[201,"dema_band"]=1
    normal=simulate(f,sig,cost_multiplier=1)["dema_band"]
    doubled=simulate(f,sig,cost_multiplier=2)["dema_band"]
    assert len(normal)==len(doubled)==1
    assert normal[["start","end","side"]].reset_index(drop=True).equals(
        doubled[["start","end","side"]].reset_index(drop=True))
    # Solo se duplica el spread; slippage y comisión mantienen sus propios multiplicadores.
    assert normal.iloc[0].pips-doubled.iloc[0].pips == pytest.approx(0.5,abs=1e-8)
    with pytest.raises(ValueError):
        simulate(f,sig,cost_multiplier=0)


def test_invalid_spread_rejected():
    d=synthetic()
    d.loc[1,"spread_pips"]=0
    with pytest.raises(ValueError):
        prepare(d)


def test_summary_negative_example():
    s=pd.DataFrame({"R":[-1.,-1.,1.5]})
    result=summarize(s)
    assert result["operations"]==3
    assert result["profit_factor"]==.75
    assert result["total_R"]==-.5
