import unittest
import json
from pathlib import Path
import tempfile
import zipfile

import pandas as pd

from app.config import PROJECT_ROOT
from app.services.analytics_service import AnalyticsService
from app.repositories.order_repository import OrderRepository
from scripts.gerar_dados import build_sample_orders
from scripts.montar_dashboard_pbix import build_dashboard


class AnalyticsServiceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.orders = build_sample_orders()
        cls.service = AnalyticsService()

    def test_sample_data_has_at_least_fifty_orders(self):
        self.assertGreaterEqual(len(self.orders), 50)

    def test_repository_loads_the_excel_workbook(self):
        orders = OrderRepository().load_orders()
        self.assertGreaterEqual(len(orders), 50)
        self.assertIn("Produto", orders.columns)

    def test_kpis_are_computed_from_order_data(self):
        kpis = self.service.calculate_kpis(self.orders)
        self.assertEqual(len(kpis), 5)
        self.assertEqual(kpis[0].name, "Tempo médio de entrega")
        self.assertIn("%", kpis[1].value)

    def test_forecast_returns_non_negative_estimate_and_mae(self):
        result = self.service.forecast_next_month(
            self.orders, self.orders["Produto"].iloc[0]
        )
        self.assertGreaterEqual(result.predicted_quantity, 0)
        self.assertGreaterEqual(result.mean_absolute_error, 0)
        self.assertIsInstance(result.forecast_month, pd.Timestamp)
        self.assertFalse(result.history.empty)

    def test_pbix_dashboard_is_created_without_changing_original_model(self):
        source = PROJECT_ROOT / "power_bi_analise_de_dados.pbix"
        if not source.exists():
            self.skipTest("PBIX original nao disponivel neste ambiente")

        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "dashboard.pbix"
            visual_count = build_dashboard(source, output)

            self.assertEqual(visual_count, 14)
            self.assertTrue(zipfile.is_zipfile(output))
            with zipfile.ZipFile(source) as original, zipfile.ZipFile(output) as result:
                self.assertEqual(result.testzip(), None)
                self.assertEqual(result.read("DataModel"), original.read("DataModel"))
                self.assertEqual(result.read("Version"), original.read("Version"))
                self.assertIn("SecurityBindings", original.namelist())
                self.assertNotIn("SecurityBindings", result.namelist())
                self.assertNotIn(
                    b"/SecurityBindings",
                    result.read("[Content_Types].xml"),
                )
                visuals = [
                    name for name in result.namelist()
                    if "/visuals/" in name and name.endswith("/visual.json")
                ]
                self.assertEqual(len(visuals), 14)
                page_file = next(
                    name for name in result.namelist()
                    if name.endswith("/page.json") and "/pages/" in name
                )
                page = json.loads(result.read(page_file))
                self.assertEqual(page["displayName"], "Dashboard Logística")
                theme = json.loads(
                    result.read(
                        "Report/StaticResources/SharedResources/"
                        "BaseThemes/Fluent2-CY26SU10.json"
                    )
                )
                self.assertEqual(theme["background"], "#F3F7FB")
                self.assertEqual(theme["dataColors"][0], "#1769AA")


if __name__ == "__main__":
    unittest.main()
