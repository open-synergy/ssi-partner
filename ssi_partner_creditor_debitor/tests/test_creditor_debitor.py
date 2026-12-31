# Copyright 2024 OpenSynergy Indonesia
# Copyright 2024 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestCreditorDebitor(YamlTransactionCase):
    """Cover the creditor/debitor relationship on ``res.partner``."""

    def test_creditor_debitor(self):
        """Run the create-relationship scenario for creditor/debtor."""
        self.run_yaml_scenario("test_data_creditor_debitor.yaml")

    def _create_creditor_debtor(self):
        """Create one creditor, one debtor and the row linking them.

        :return: the new ``partner_creditor_debtor`` record
        """
        creditor = self.env["res.partner"].create(
            {"name": "Relation Alpha Creditor", "is_company": True}
        )
        debtor = self.env["res.partner"].create(
            {"name": "Relation Beta Debtor", "is_company": True}
        )
        return self.env["partner_creditor_debtor"].create(
            {"creditor_id": creditor.id, "debtor_id": debtor.id}
        )

    def test_partner_creditor_debtor_display_name_and_search(self):
        """Show and find a relationship row by creditor or debtor name.

        Pure Python -- trigger P1 (L-01: the ``call`` action discards the
        return value of ``name_get`` and ``name_search``).
        """
        record = self._create_creditor_debtor()
        model = self.env["partner_creditor_debtor"]
        self.assertEqual(
            record.name_get(),
            [(record.id, "Relation Alpha Creditor - Relation Beta Debtor")],
        )
        for term in ("Relation Alpha Creditor", "Relation Beta Debtor"):
            found = [item[0] for item in model.name_search(term)]
            self.assertIn(record.id, found)

    def test_partner_creditor_debtor_name_search_negative(self):
        """Skip unrelated text and defer negative operators to the core.

        Pure Python -- trigger P1 (L-01: the ``call`` action discards the
        return value of ``name_search``).
        """
        record = self._create_creditor_debtor()
        model = self.env["partner_creditor_debtor"]
        found = [item[0] for item in model.name_search("zzz-no-such-partner")]
        self.assertNotIn(record.id, found)
        # The core implementation logs a warning for a model without
        # ``_rec_name``; capturing it proves ``super()`` was reached.
        with self.assertLogs("odoo.models", level="WARNING"):
            result = model.name_search(
                "Relation Alpha Creditor",
                args=[("id", "=", record.id)],
                operator="not ilike",
            )
        self.assertEqual([item[0] for item in result], [record.id])
