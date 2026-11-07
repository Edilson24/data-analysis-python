from pathlib import Path
import random

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill

from app.config import DATA_FILE


PRODUCTS = {
    "Caixa pequena": 18,
    "Caixa media": 25,
    "Palete padrao": 10,
    "Embalagem fragil": 14,
    "Pecas automoveis": 22,
    "Equipamento eletronico": 12,
}
REGIONS = ["Nampula", "Nacala", "Pemba", "Lichinga", "Cuamba"]
SEASONALITY = [0.92, 0.88, 0.96, 1.00, 1.04, 1.10, 1.17, 1.12, 1.03, 1.08, 1.22, 1.38]


def build_sample_orders() -> pd.DataFrame:
    rng = random.Random(2026)
    records = []
    capacity = 1_000
    for month in range(1, 13):
        for product_index, (product, base_quantity) in enumerate(PRODUCTS.items()):
            for repetition in range(1, 4):
                order_number = len(records) + 1
                urgency = rng.choices(
                    ["Normal", "Urgente", "Expresso"], weights=[0.65, 0.25, 0.10]
                )[0]
                deadline = {"Normal": 72, "Urgente": 48, "Expresso": 24}[urgency]
                delivery_hours = round(
                    rng.uniform(14, 66) * (1.3 if urgency == "Expresso" else 1), 1
                )
                quantity = max(
                    1,
                    round(
                        base_quantity
                        * SEASONALITY[month - 1]
                        * rng.uniform(0.7, 1.3)
                    ),
                )
                perfect = int(
                    delivery_hours <= deadline and rng.random() > 0.06
                )
                records.append(
                    {
                        "Data": pd.Timestamp(2025, month, 1)
                        + pd.Timedelta(days=(product_index * 3 + repetition * 7) % 27),
                        "ID_Pedido": f"PED-2025-{order_number:04d}",
                        "Produto": product,
                        "Quantidade": quantity,
                        "Regiao": rng.choice(REGIONS),
                        "Tempo_de_Entrega_h": delivery_hours,
                        "Prazo_Entrega_h": deadline,
                        "Pedido_Perfeito": perfect,
                        "Custo_Envio_MZN": round(
                            rng.uniform(650, 6_500)
                            + quantity * 18
                            + (900 if urgency == "Expresso" else 0),
                            2,
                        ),
                        "Stock_Disponivel": rng.randint(480, 920),
                        "Capacidade_Armazem_Unidades": capacity,
                        "Prioridade": urgency,
                    }
                )
    return pd.DataFrame(records)


def save_workbook(path: Path = DATA_FILE) -> int:
    orders = build_sample_orders()
    dictionary = pd.DataFrame(
        [
            ("Data", "Data de registo do pedido (dados ficticios de 2025)."),
            ("ID_Pedido", "Identificador unico do pedido simulado."),
            ("Produto", "Produto associado ao pedido."),
            ("Quantidade", "Unidades pedidas."),
            ("Regiao", "Regiao de destino simulada."),
            ("Tempo_de_Entrega_h", "Tempo de entrega em horas."),
            ("Prazo_Entrega_h", "Prazo acordado de entrega em horas."),
            ("Pedido_Perfeito", "1 se completo e sem erro; 0 caso contrario."),
            ("Custo_Envio_MZN", "Custo simulado do envio em meticais."),
            ("Stock_Disponivel", "Stock simulado observado no registo."),
            ("Capacidade_Armazem_Unidades", "Capacidade total simulada."),
            ("Prioridade", "Prioridade operacional atribuida ao pedido."),
        ],
        columns=["Campo", "Descricao"],
    )

    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        orders.to_excel(writer, sheet_name="Pedidos", index=False)
        dictionary.to_excel(writer, sheet_name="Dicionario", index=False)
        for sheet in writer.book.worksheets:
            sheet.freeze_panes = "A2"
            sheet.auto_filter.ref = sheet.dimensions
            for cell in sheet[1]:
                cell.font = Font(color="FFFFFF", bold=True)
                cell.fill = PatternFill("solid", fgColor="176B5B")
                cell.alignment = Alignment(horizontal="center")
            for column_cells in sheet.columns:
                width = min(
                    max(len(str(cell.value or "")) for cell in column_cells) + 2,
                    42,
                )
                sheet.column_dimensions[column_cells[0].column_letter].width = width
    return len(orders)


if __name__ == "__main__":
    print(f"Ficheiro criado: {DATA_FILE} ({save_workbook()} pedidos ficticios)")
