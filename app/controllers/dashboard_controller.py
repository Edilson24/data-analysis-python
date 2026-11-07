from app.repositories.order_repository import OrderRepository
from app.services.analytics_service import AnalyticsService


class DashboardController:
    def __init__(
        self,
        order_repository: OrderRepository | None = None,
        analytics_service: AnalyticsService | None = None,
    ):
        self.order_repository = order_repository or OrderRepository()
        self.analytics_service = analytics_service or AnalyticsService()

    def load_dashboard(self):
        orders = self.order_repository.load_orders()
        kpis = self.analytics_service.calculate_kpis(orders)
        demand = self.analytics_service.monthly_demand(orders)
        return orders, kpis, demand

    def forecast(self, orders, product: str):
        return self.analytics_service.forecast_next_month(orders, product)
