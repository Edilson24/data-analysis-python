import customtkinter as ctk

from app.views.chart_helpers import chart_colors, create_figure, embed_figure


class ForecastView(ctk.CTkFrame):
    def __init__(self, master, on_product_change):
        super().__init__(master, fg_color="transparent")
        self.on_product_change = on_product_change
        self.products = ctk.CTkOptionMenu(
            self, values=[""], command=self.on_product_change, width=260
        )
        self.products.pack(anchor="w", padx=20, pady=(20, 10))
        self.result = ctk.CTkLabel(self, text="", anchor="w", justify="left")
        self.result.pack(fill="x", padx=20, pady=(0, 12))
        self.chart_container = ctk.CTkFrame(self, corner_radius=14)
        self.chart_container.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self._figure_canvas = None
        self._appearance_mode = None

    def set_products(self, products: list[str]):
        self.products.configure(values=products)
        if products:
            self.products.set(products[0])

    def render(self, result):
        months = (
            "janeiro", "fevereiro", "março", "abril", "maio", "junho",
            "julho", "agosto", "setembro", "outubro", "novembro", "dezembro",
        )
        month_label = (
            f"{months[result.forecast_month.month - 1]} "
            f"de {result.forecast_month.year}"
        )
        self.result.configure(
            text=(
                f"Previsão de procura para {result.product} em {month_label}: "
                f"{result.predicted_quantity:.0f} unidades\n"
                f"Erro Médio Absoluto (MAE) no conjunto de teste: "
                f"{result.mean_absolute_error:.1f} unidades. "
                "O MAE é uma estimativa do erro médio, não uma garantia."
            )
        )
        if self._figure_canvas:
            self._figure_canvas.get_tk_widget().destroy()
        figure = create_figure(
            self.chart_container, "Histórico e previsão de procura", "Unidades"
        )
        axis = figure.axes[0]
        _, _, muted, accent, _ = chart_colors()
        history = result.history
        axis.plot(
            history["Mes"],
            history["Procura"],
            color=accent,
            marker="o",
            linewidth=2,
            label="Histórico",
        )
        axis.scatter(
            [13],
            [result.predicted_quantity],
            color="#F6AA45",
            marker="D",
            s=65,
            label="Previsão",
            zorder=3,
        )
        axis.set_xticks(range(1, 14))
        axis.set_xticklabels(
            [
                "Jan", "Fev", "Mar", "Abr", "Mai", "Jun",
                "Jul", "Ago", "Set", "Out", "Nov", "Dez", "Jan+",
            ],
            color=muted,
        )
        axis.tick_params(axis="y", colors=muted)
        axis.set_xlim(0.5, 13.5)
        axis.legend(frameon=False, labelcolor=muted)
        self._figure_canvas = embed_figure(self.chart_container, figure)
        self._appearance_mode = ctk.get_appearance_mode()
