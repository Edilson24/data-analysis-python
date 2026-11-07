import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from app.models.analytics import ForecastResult, Kpi


class AnalyticsService:
    def calculate_kpis(self, orders: pd.DataFrame) -> list[Kpi]:
        order_count = len(orders)
        perfect_rate = orders["Pedido_Perfeito"].mean() * 100
        on_time_rate = (
            orders["Tempo_de_Entrega_h"] <= orders["Prazo_Entrega_h"]
        ).mean() * 100
        average_occupancy = (
            orders["Stock_Disponivel"].sum()
            / orders["Capacidade_Armazem_Unidades"].sum()
            * 100
        )

        return [
            Kpi(
                "Tempo médio de entrega",
                f"{orders['Tempo_de_Entrega_h'].mean():.1f} h",
                "Média entre a expedição e a entrega dos pedidos.",
            ),
            Kpi(
                "Pedidos perfeitos",
                f"{perfect_rate:.1f}%",
                "Pedidos entregues completos e sem erros.",
            ),
            Kpi(
                "Entregas no prazo",
                f"{on_time_rate:.1f}%",
                "Entregas concluídas dentro do prazo definido.",
            ),
            Kpi(
                "Ocupação do armazém",
                f"{average_occupancy:.1f}%",
                "Stock registado dividido pela capacidade total.",
            ),
            Kpi(
                "Custo médio por envio",
                f"{orders['Custo_Envio_MZN'].mean():,.0f} MZN",
                "Custo médio de transporte por pedido.",
            ),
        ]

    @staticmethod
    def monthly_demand(orders: pd.DataFrame) -> pd.DataFrame:
        demand = orders.assign(Mes=orders["Data"].dt.month).groupby(
            ["Produto", "Mes"], as_index=False
        )["Quantidade"].sum()
        return demand.rename(columns={"Quantidade": "Procura"})

    def forecast_next_month(
        self, orders: pd.DataFrame, product: str
    ) -> ForecastResult:
        demand = self.monthly_demand(orders)
        if demand.empty or demand["Produto"].nunique() < 2:
            raise ValueError(
                "São necessários dados de pelo menos dois produtos para treinar "
                "e avaliar o modelo."
            )
        if product not in set(demand["Produto"]):
            raise ValueError(f"Nao existem dados de procura para o produto '{product}'.")

        features = demand.copy()
        features["Mes_sin"] = np.sin(2 * np.pi * features["Mes"] / 12)
        features["Mes_cos"] = np.cos(2 * np.pi * features["Mes"] / 12)
        x = features[["Produto", "Mes", "Mes_sin", "Mes_cos"]]
        y = features["Procura"]
        if len(features) < 10:
            raise ValueError(
                "Existem poucos registos mensais para avaliar uma previsão. "
                "Inclua mais meses ou produtos no ficheiro."
            )

        preprocessor = ColumnTransformer(
            transformers=[
                ("produto", OneHotEncoder(handle_unknown="ignore"), ["Produto"]),
                ("mes", "passthrough", ["Mes", "Mes_sin", "Mes_cos"]),
            ]
        )
        model = Pipeline(
            steps=[
                ("preprocessor", preprocessor),
                ("regressor", LinearRegression()),
            ]
        )
        x_train, x_test, y_train, y_test = train_test_split(
            x, y, test_size=0.2, random_state=42
        )
        model.fit(x_train, y_train)
        mae = mean_absolute_error(y_test, model.predict(x_test))

        last_date = pd.to_datetime(orders["Data"]).max().to_period("M")
        forecast_month = (last_date + 1).to_timestamp()
        month = forecast_month.month
        next_month = pd.DataFrame(
            {
                "Produto": [product],
                "Mes": [month],
                "Mes_sin": [np.sin(2 * np.pi * month / 12)],
                "Mes_cos": [np.cos(2 * np.pi * month / 12)],
            }
        )
        predicted_quantity = max(0.0, float(model.predict(next_month)[0]))
        history = demand[demand["Produto"] == product].sort_values("Mes").copy()

        return ForecastResult(
            product=product,
            forecast_month=forecast_month,
            predicted_quantity=predicted_quantity,
            mean_absolute_error=float(mae),
            history=history,
        )
