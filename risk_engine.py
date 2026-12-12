"""Motor explicável de pontuação de risco para embarques."""
from __future__ import annotations

import pandas as pd

REQUIRED_COLUMNS = {
    "shipment_id", "origin", "destination", "status", "promised_date",
    "delivery_date", "distance_km", "delay_days", "temperature_excursion",
}


def validate_columns(frame: pd.DataFrame) -> list[str]:
    return sorted(REQUIRED_COLUMNS - set(frame.columns))


def score_risk(frame: pd.DataFrame) -> pd.DataFrame:
    """Adiciona score 0-100 e faixas de risco sem usar modelo opaco."""
    data = frame.copy()
    data["risk_score"] = 0.0
    data["risk_score"] += data["delay_days"].clip(lower=0) * 12
    data["risk_score"] += data["temperature_excursion"].astype(int) * 25
    data["risk_score"] += (data["status"].eq("delayed")).astype(int) * 20
    data["risk_score"] += (data["distance_km"] > 800).astype(int) * 8
    data["risk_score"] = data["risk_score"].clip(0, 100).round(1)
    data["risk_band"] = pd.cut(
        data["risk_score"], bins=[-1, 29, 59, 100], labels=["Baixo", "Médio", "Alto"]
    ).astype(str)
    return data


def kpis(scored: pd.DataFrame) -> dict[str, float]:
    if scored.empty:
        return {"shipments": 0, "on_time_rate": 0.0, "high_risk": 0, "avg_risk": 0.0}
    on_time = (scored["delay_days"] <= 0).mean() * 100
    return {
        "shipments": int(len(scored)),
        "on_time_rate": round(float(on_time), 1),
        "high_risk": int((scored["risk_band"] == "Alto").sum()),
        "avg_risk": round(float(scored["risk_score"].mean()), 1),
    }
