import customtkinter as ctk

from app.config import APP_TITLE, WINDOW_SIZE
from app.controllers.dashboard_controller import DashboardController
from app.views.dashboard_view import DashboardView
from app.views.forecast_view import ForecastView
from app.views.orders_view import OrdersView
from app.views.security_view import SecurityView


class MainWindow(ctk.CTk):
    def __init__(self, controller: DashboardController | None = None):
        super().__init__()
        self.controller = controller or DashboardController()
        self.title(APP_TITLE)
        self.geometry(WINDOW_SIZE)
        self.minsize(900, 640)

        header = ctk.CTkFrame(self, corner_radius=0)
        header.pack(fill="x", padx=0, pady=0)
        ctk.CTkLabel(
            header,
            text="LOGÍSTICA",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="#65D6AD",
        ).pack(side="left", padx=(22, 8), pady=16)
        ctk.CTkLabel(
            header,
            text="Analítica de operações logísticas",
            font=ctk.CTkFont(size=14),
        ).pack(side="left", pady=16)

        self.workspace = ctk.CTkFrame(self, fg_color="transparent")
        self.workspace.pack(fill="both", expand=True, padx=18, pady=(12, 8))

        self.sidebar = ctk.CTkFrame(self.workspace, width=205, corner_radius=14)
        self.sidebar.pack(side="right", fill="y", padx=(12, 0))
        self.sidebar.pack_propagate(False)
        ctk.CTkLabel(
            self.sidebar,
            text="NAVEGAÇÃO",
            anchor="w",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=("gray45", "gray65"),
        ).pack(fill="x", padx=18, pady=(24, 12))

        self.content = ctk.CTkFrame(self.workspace, fg_color="transparent")
        self.content.pack(side="left", fill="both", expand=True)

        self.dashboard_view = DashboardView(self.content)
        self.orders_view = OrdersView(self.content)
        self.forecast_view = ForecastView(
            self.content, self._on_product_change
        )
        self.security_view = SecurityView(self.content)
        self.pages = {
            "Dashboard": (self.dashboard_view, "▦", "Dashboard"),
            "Pedidos": (self.orders_view, "≡", "Pedidos"),
            "Previsão": (self.forecast_view, "↗", "Previsão"),
            "Segurança e ética": (self.security_view, "◇", "Segurança e ética"),
        }
        for view, _, _ in self.pages.values():
            view.grid(row=0, column=0, sticky="nsew")
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self.nav_buttons = {}
        for page_name, (_, icon, label) in self.pages.items():
            button = ctk.CTkButton(
                self.sidebar,
                text=f"{icon}   {label}",
                anchor="w",
                height=44,
                corner_radius=10,
                fg_color="transparent",
                text_color=("gray20", "gray85"),
                hover_color=("gray85", "gray25"),
                command=lambda name=page_name: self._show_page(name),
            )
            button.pack(fill="x", padx=10, pady=3)
            self.nav_buttons[page_name] = button

        ctk.CTkFrame(self.sidebar, height=2, fg_color=("gray85", "gray25")).pack(
            fill="x", padx=14, pady=(18, 12)
        )
        ctk.CTkLabel(
            self.sidebar, text="Aparência", anchor="w",
            font=ctk.CTkFont(size=12),
        ).pack(fill="x", padx=18, pady=(4, 6))
        self.theme_menu = ctk.CTkOptionMenu(
            self.sidebar,
            values=["Escuro", "Claro"],
            command=self._change_theme,
            width=165,
        )
        self.theme_menu.set("Escuro")
        self.theme_menu.pack(fill="x", padx=12, pady=(0, 12))

        self.status = ctk.CTkLabel(self, text="", anchor="w")
        self.status.pack(fill="x", padx=22, pady=(0, 8))
        self.orders = None
        self.kpis = None
        self.demand = None
        self.current_page = None
        self._show_page("Dashboard")
        self._refresh_data()

    def _show_page(self, page_name: str):
        view, _, _ = self.pages[page_name]
        view.tkraise()
        self.current_page = page_name
        for name, button in self.nav_buttons.items():
            button.configure(
                fg_color="#176B5B" if name == page_name else "transparent",
                text_color="white" if name == page_name else ("gray20", "gray85"),
            )
        if self.orders is None:
            return
        appearance = ctk.get_appearance_mode()
        if (
            page_name == "Dashboard"
            and self.dashboard_view._appearance_mode != appearance
        ):
            self.dashboard_view.render(self.kpis, self.demand)
        elif (
            page_name == "Previsão"
            and self.forecast_view._appearance_mode != appearance
        ):
            self._on_product_change(self.forecast_view.products.get())

    def _refresh_data(self):
        try:
            self.orders, kpis, demand = self.controller.load_dashboard()
            self.kpis, self.demand = kpis, demand
            self.dashboard_view.render(self.kpis, self.demand)
            self.orders_view.render(self.orders)
            products = sorted(self.orders["Produto"].unique().tolist())
            self.forecast_view.set_products(products)
            if products:
                self._on_product_change(products[0])
            self.status.configure(
                text=f"Dados fictícios carregados: {len(self.orders)} pedidos "
                f"· {self.controller.order_repository.path.name}"
            )
        except (FileNotFoundError, ValueError, OSError) as exc:
            self.status.configure(text=f"Erro ao carregar dados: {exc}")
            self._show_page("Pedidos")
            ctk.CTkLabel(
                self.orders_view.table,
                text=str(exc),
                wraplength=800,
                justify="left",
            ).pack(padx=16, pady=20, anchor="w")

    def _on_product_change(self, product: str):
        if self.orders is None or not product:
            return
        try:
            result = self.controller.forecast(self.orders, product)
            self.forecast_view.render(result)
        except ValueError as exc:
            self.forecast_view.result.configure(text=f"Erro na previsão: {exc}")

    def _change_theme(self, theme: str):
        ctk.set_appearance_mode("Dark" if theme == "Escuro" else "Light")
        if self.current_page:
            self._show_page(self.current_page)


def run_app():
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")
    MainWindow().mainloop()
