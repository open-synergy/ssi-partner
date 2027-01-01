# Copyright 2024 OpenSynergy Indonesia
# Copyright 2024 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestInsuranceProvider(YamlTransactionCase):
    """Cover the insurance coverage, product, and rate models."""

    def test_insurance_provider(self):
        """Run the coverage/product creation scenarios."""
        self.run_yaml_scenario("test_data_insurance_provider.yaml")

    def _create_rate(self):
        """Create one insurance product holding a single rate line.

        :return: ``insurance_product.rate`` record
        """
        provider = self.env["res.partner"].create(
            {"name": "Rate Test Provider", "is_company": True}
        )
        coverage = self.env["insurance_product_coverage"].create(
            {"name": "Rate Test Coverage", "code": "RATE-COV"}
        )
        product = self.env["insurance_product"].create(
            {
                "name": "Rate Alpha Product",
                "code": "RATE-PRD",
                "provider_id": provider.id,
                "coverage_type_id": coverage.id,
                "currency_id": self.env.ref("base.IDR").id,
            }
        )
        return self.env["insurance_product.rate"].create(
            {
                "insurance_product_id": product.id,
                "effective_date": "2026-01-15",
                "employer_rate": 4.0,
                "employee_rate": 1.0,
            }
        )

    def test_rate_display_name_and_search(self):
        """Show and find a rate line by its insurance product name.

        Pure Python -- trigger P1 (L-01: the ``call`` action discards the
        return value of ``name_get`` and ``name_search``).
        """
        rate = self._create_rate()
        self.assertEqual(
            rate.name_get(), [(rate.id, "Rate Alpha Product - 2026-01-15")]
        )
        found = rate.name_search("Rate Alpha Product")
        self.assertIn(rate.id, [item[0] for item in found])

    def test_rate_name_search_negative(self):
        """Skip unrelated text and defer negative operators to the core.

        Pure Python -- trigger P1 (L-01: the ``call`` action discards the
        return value of ``name_search``).
        """
        rate = self._create_rate()
        model = self.env["insurance_product.rate"]
        found = model.name_search("zzz-no-such-rate")
        self.assertNotIn(rate.id, [item[0] for item in found])
        # The core implementation logs a warning for a model without
        # ``_rec_name``; capturing it proves ``super()`` was reached.
        with self.assertLogs("odoo.models", level="WARNING"):
            result = model.name_search(
                "Rate Alpha Product",
                args=[("id", "=", rate.id)],
                operator="not ilike",
            )
        self.assertEqual([item[0] for item in result], [rate.id])
