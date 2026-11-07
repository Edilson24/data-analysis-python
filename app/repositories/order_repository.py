from pathlib import Path

import pandas as pd

from app.config import DATA_FILE, ORDERS_SHEET


REQUIRED_COLUMNS = {
    "Data",
    "ID_Pedido",
    "Produto",
    "Quantidade",
    "Regiao",
    "Tempo_de_Entrega_h",
    "Prazo_Entrega_h",
    "Pedido_Perfeito",
    "Custo_Envio_MZN",
    "Stock_Disponivel",
    "Capacidade_Armazem_Unidades",
    "Prioridade",
}


class OrderRepository:
    def __init__(self, path: Path = DATA_FILE):
        self.path = Path(path)

    def load_orders(self) -> pd.DataFrame:
        if not self.path.exists():
            raise FileNotFoundError(
                f"Ficheiro de dados nao encontrado: {self.path}. "
                "Execute `python scripts/gerar_dados.py` para criar os dados de exemplo."
            )

        try:
            orders = pd.read_excel(self.path, sheet_name=ORDERS_SHEET)
        except ValueError as exc:
            raise ValueError(
                f"A folha '{ORDERS_SHEET}' nao existe em {self.path.name}. "
                "Execute `python scripts/gerar_dados.py` para gerar a estrutura esperada."
            ) from exc

        missing = REQUIRED_COLUMNS.difference(orders.columns)
        if missing:
            missing_columns = ", ".join(sorted(missing))
            raise ValueError(
                f"A folha '{ORDERS_SHEET}' nao tem as colunas obrigatorias: "
                f"{missing_columns}. Execute `python scripts/gerar_dados.py` "
                "para repor os dados ficticios do projeto."
            )
        if orders.empty:
            raise ValueError(
                f"A folha '{ORDERS_SHEET}' esta vazia. "
                "Execute `python scripts/gerar_dados.py` para criar dados de exemplo."
            )

        orders["Data"] = pd.to_datetime(orders["Data"], errors="raise")
        numeric_columns = [
            "Quantidade",
            "Tempo_de_Entrega_h",
            "Prazo_Entrega_h",
            "Pedido_Perfeito",
            "Custo_Envio_MZN",
            "Stock_Disponivel",
            "Capacidade_Armazem_Unidades",
        ]
        for column in numeric_columns:
            orders[column] = pd.to_numeric(orders[column], errors="raise")

        if orders[list(REQUIRED_COLUMNS)].isnull().any().any():
            raise ValueError("A folha de pedidos contem valores vazios em campos obrigatorios.")
        if (orders["Quantidade"] <= 0).any():
            raise ValueError("A quantidade de cada pedido deve ser maior que zero.")
        if (orders["Capacidade_Armazem_Unidades"] <= 0).any():
            raise ValueError("A capacidade do armazem deve ser maior que zero.")

        return orders.sort_values("Data").reset_index(drop=True)
