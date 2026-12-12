import pandas as pd

from risk_engine import kpis, score_risk, validate_columns


def sample():
    return pd.DataFrame({
        "shipment_id": ["A", "B"], "origin": ["X", "Y"], "destination": ["Z", "W"],
        "status": ["in_transit", "delayed"], "promised_date": ["2026-01-01"] * 2,
        "delivery_date": [None, "2026-01-04"], "distance_km": [100, 1000],
        "delay_days": [0, 2], "temperature_excursion": [False, True],
    })


def test_all_required_columns_exist():
    assert validate_columns(sample()).__len__() == 0


def test_high_risk_is_explainable():
    result = score_risk(sample())
    assert result.iloc[1].risk_score == 77
    assert result.iloc[1].risk_band == "Alto"


def test_kpis():
    result = kpis(score_risk(sample()))
    assert result["shipments"] == 2
    assert result["high_risk"] == 1
