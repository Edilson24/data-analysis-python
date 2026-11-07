from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Kpi:
    name: str
    value: str
    description: str


@dataclass(frozen=True)
class ForecastResult:
    product: str
    forecast_month: pd.Timestamp
    predicted_quantity: float
    mean_absolute_error: float
    history: pd.DataFrame
