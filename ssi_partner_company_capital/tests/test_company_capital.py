# Copyright 2024 OpenSynergy Indonesia
# Copyright 2024 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestCompanyCapital(YamlTransactionCase):
    """Cover the shareholder relationship on ``res.partner``."""

    def test_company_capital(self):
        """Run the create-shareholder scenario for company capital."""
        self.run_yaml_scenario("test_data_company_capital.yaml")

    def _create_company_shareholder(self):
        """Create one company, one shareholder and the row linking them.

        :return: the new ``company.shareholder`` record
        """
        company = self.env["res.partner"].create(
            {"name": "Capital Alpha Company", "is_company": True}
        )
        shareholder = self.env["res.partner"].create(
            {"name": "Capital Beta Holder", "is_company": True}
        )
        return self.env["company.shareholder"].create(
            {
                "partner_id": company.id,
                "shareholder_id": shareholder.id,
                "number_of_share": 100,
            }
        )

    def test_company_shareholder_display_name_and_search(self):
        """Show and find a shareholder row by company or shareholder name.

        Pure Python -- trigger P1 (L-01: the ``call`` action discards the
        return value of ``name_get`` and ``name_search``).
        """
        record = self._create_company_shareholder()
        model = self.env["company.shareholder"]
        self.assertEqual(
            record.name_get(),
            [(record.id, "Capital Alpha Company - Capital Beta Holder")],
        )
        for term in ("Capital Alpha Company", "Capital Beta Holder"):
            found = [item[0] for item in model.name_search(term)]
            self.assertIn(record.id, found)

    def test_company_shareholder_name_search_negative(self):
        """Skip unrelated text and defer negative operators to the core.

        Pure Python -- trigger P1 (L-01: the ``call`` action discards the
        return value of ``name_search``).
        """
        record = self._create_company_shareholder()
        model = self.env["company.shareholder"]
        found = [item[0] for item in model.name_search("zzz-no-such-holder")]
        self.assertNotIn(record.id, found)
        # The core implementation logs a warning for a model without
        # ``_rec_name``; capturing it proves ``super()`` was reached.
        with self.assertLogs("odoo.models", level="WARNING"):
            result = model.name_search(
                "Capital Alpha Company",
                args=[("id", "=", record.id)],
                operator="not ilike",
            )
        self.assertEqual([item[0] for item in result], [record.id])
