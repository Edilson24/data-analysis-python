import customtkinter as ctk

from app.models.analytics import Kpi
from app.views.chart_helpers import chart_colors, create_figure, embed_figure


class DashboardView(ctk.CTkFrame):
    KPI_ICONS = {
        "Tempo médio de entrega": "◷",
        "Pedidos perfeitos": "✓",
        "Entregas no prazo": "↗",
        "Ocupação do armazém": "▦",
        "Custo médio por envio": "M",
    }

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.kpi_container = ctk.CTkFrame(self, fg_color="transparent")
        self.kpi_container.pack(fill="x", padx=20, pady=(18, 8))
        self.flow_container = ctk.CTkFrame(self, corner_radius=14)
        self.flow_container.pack(fill="x", padx=20, pady=8)
        self.chart_container = ctk.CTkFrame(self, corner_radius=14)
        self.chart_container.pack(fill="both", expand=True, padx=20, pady=(8, 20))
        self._figure_canvas = None
        self._appearance_mode = None

    def render(self, kpis: list[Kpi], demand):
        for child in self.kpi_container.winfo_children():
            child.destroy()

        for index, kpi in enumerate(kpis):
            column = index % 3
            row = index // 3
            self.kpi_container.grid_columnconfigure(column, weight=1)
            card = ctk.CTkFrame(self.kpi_container, corner_radius=14)
            card.grid(row=row, column=column, sticky="nsew", padx=5, pady=5)
            card.grid_columnconfigure(1, weight=1)
            ctk.CTkLabel(
                card,
                text=self.KPI_ICONS.get(kpi.name, "•"),
                width=30,
                height=30,
                corner_radius=9,
                fg_color=("#DFF4EC", "#173F35"),
                text_color="#65D6AD",
                font=ctk.CTkFont(family="Segoe UI Symbol", size=17, weight="bold"),
            ).grid(row=0, column=0, padx=(14, 8), pady=(14, 6), sticky="w")
            ctk.CTkLabel(
                card,
                text=kpi.name,
                anchor="w",
                justify="left",
                wraplength=145,
                font=ctk.CTkFont(size=12, weight="bold"),
            ).grid(row=0, column=1, padx=(0, 10), pady=(14, 6), sticky="ew")
            ctk.CTkLabel(
                card,
                text=kpi.value,
                anchor="w",
                font=ctk.CTkFont(size=22, weight="bold"),
                text_color="#65D6AD",
            ).grid(row=1, column=0, columnspan=2, sticky="w", padx=14, pady=(0, 5))
            ctk.CTkLabel(
                card,
                text=kpi.description,
                anchor="w",
                justify="left",
                wraplength=215,
                text_color=("gray35", "gray75"),
                font=ctk.CTkFont(size=11),
            ).grid(row=2, column=0, columnspan=2, sticky="ew", padx=14, pady=(0, 14))

        for child in self.flow_container.winfo_children():
            child.destroy()
        ctk.CTkLabel(
            self.flow_container,
            text="Ciclo do pedido",
            anchor="w",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).pack(fill="x", padx=16, pady=(12, 4))
        ctk.CTkLabel(
            self.flow_container,
            text="Receção  →  Validação de stock  →  Priorização  →  Picking  →  Packing  →  Expedição",
            anchor="w",
            text_color=("gray35", "gray75"),
        ).pack(fill="x", padx=16, pady=(0, 12))

        if self._figure_canvas:
            self._figure_canvas.get_tk_widget().destroy()
        figure = create_figure(
            self.chart_container, "Procura mensal por produto", "Unidades pedidas"
        )
        axis = figure.axes[0]
        _, foreground, muted, accent, _ = chart_colors()
        monthly = demand.groupby("Mes")["Procura"].sum().reindex(range(1, 13), fill_value=0)
        axis.plot(
            range(1, 13),
            monthly.values,
            color=accent,
            linewidth=2.5,
            marker="o",
            markersize=5,
        )
        axis.fill_between(range(1, 13), monthly.values, color=accent, alpha=0.12)
        axis.set_xticks(range(1, 13))
        axis.set_xticklabels(
            ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"],
            color=muted,
        )
        axis.tick_params(axis="y", colors=muted)
        axis.set_xlabel("Mes do ano", color=foreground)
        self._figure_canvas = embed_figure(self.chart_container, figure)
        self._appearance_mode = ctk.get_appearance_mode()
