import customtkinter as ctk


class OrdersView(ctk.CTkFrame):
    COLUMNS = [
        ("ID_Pedido", "Pedido"),
        ("Data", "Data"),
        ("Produto", "Produto"),
        ("Quantidade", "Qtd."),
        ("Regiao", "Região"),
        ("Prioridade", "Prioridade"),
        ("Tempo_de_Entrega_h", "Entrega (h)"),
    ]

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.summary = ctk.CTkLabel(self, text="", anchor="w")
        self.summary.pack(fill="x", padx=20, pady=(18, 8))
        self.table = ctk.CTkScrollableFrame(self, corner_radius=12)
        self.table.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    def render(self, orders):
        for child in self.table.winfo_children():
            child.destroy()
        for column, (_, heading) in enumerate(self.COLUMNS):
            self.table.grid_columnconfigure(column, weight=1)
            ctk.CTkLabel(
                self.table,
                text=heading,
                font=ctk.CTkFont(weight="bold"),
                anchor="w",
            ).grid(row=0, column=column, sticky="ew", padx=8, pady=(10, 8))

        displayed = orders.tail(100)
        for row_number, (_, order) in enumerate(displayed.iterrows(), start=1):
            values = [
                order["ID_Pedido"],
                order["Data"].strftime("%d/%m/%Y"),
                order["Produto"],
                f"{int(order['Quantidade'])}",
                order["Regiao"],
                order["Prioridade"],
                f"{order['Tempo_de_Entrega_h']:.1f}",
            ]
            for column, value in enumerate(values):
                ctk.CTkLabel(
                    self.table,
                    text=str(value),
                    anchor="w",
                    font=ctk.CTkFont(size=12),
                ).grid(
                    row=row_number,
                    column=column,
                    sticky="ew",
                    padx=8,
                    pady=5,
                )
        self.summary.configure(
            text=f"{len(orders)} pedidos carregados · a mostrar os 100 mais recentes"
            if len(orders) > 100
            else f"{len(orders)} pedidos carregados"
        )
