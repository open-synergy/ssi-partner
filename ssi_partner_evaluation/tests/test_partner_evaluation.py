# Copyright 2024 OpenSynergy Indonesia
# Copyright 2024 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestPartnerEvaluation(YamlTransactionCase):
    """Cover master data creation for the partner evaluation models."""

    def test_partner_evaluation(self):
        """Run the evaluation result/type creation scenario."""
        self.run_yaml_scenario("test_data_partner_evaluation.yaml")

    def _create_row_records(self):
        """Create one row of each model that has no ``name`` field.

        The value set item, the type question, the evaluation question and
        the evaluation result each link two records with unique names, so
        that a search on either name can only match that row.

        :return: dict of records keyed by model name
        """
        value_set = self.env["partner_evaluation_value_set"].create(
            {"name": "Row Alpha Value Set", "code": "ROW-VS"}
        )
        item = self.env["partner_evaluation_value_item"].create(
            {"name": "Row Beta Item", "code": "ROW-VI"}
        )
        set_item = self.env["partner_evaluation_value_set.item"].create(
            {"set_id": value_set.id, "item_id": item.id}
        )
        question_type = self.env["partner_evaluation_question_type"].create(
            {"name": "Row Gamma Question", "code": "ROW-QT"}
        )
        evaluation_type = self.env["partner_evaluation_type"].create(
            {
                "name": "Row Delta Type",
                "code": "ROW-ET",
                "result_computation_code": "result = False",
                "question_ids": [(0, 0, {"question_type_id": question_type.id})],
            }
        )
        partner = self.env["res.partner"].create({"name": "Row Epsilon Partner"})
        evaluation = self.env["partner_evaluation"].create(
            {
                "name": "ROW-ZETA-001",
                "partner_id": partner.id,
                "type_id": evaluation_type.id,
                "date": "2026-01-15",
                "date_start": "2026-01-01",
                "date_end": "2026-01-31",
            }
        )
        evaluation_type.question_ids._create_evaluation_question(evaluation)
        result = self.env["res.partner.evaluation_result"].create(
            {"partner_id": partner.id, "type_id": evaluation_type.id}
        )
        return {
            "partner_evaluation.question": evaluation.question_ids,
            "partner_evaluation_type.question": evaluation_type.question_ids,
            "partner_evaluation_value_set.item": set_item,
            "res.partner.evaluation_result": result,
        }

    def _get_row_expectations(self):
        """Return the display name and search terms expected per model.

        :return: dict of ``(display name, search terms)`` keyed by model
        """
        return {
            "partner_evaluation.question": (
                "ROW-ZETA-001 - Row Gamma Question",
                ("ROW-ZETA-001", "Row Gamma Question"),
            ),
            "partner_evaluation_type.question": (
                "Row Delta Type - Row Gamma Question",
                ("Row Delta Type", "Row Gamma Question"),
            ),
            "partner_evaluation_value_set.item": (
                "Row Alpha Value Set - Row Beta Item",
                ("Row Alpha Value Set", "Row Beta Item"),
            ),
            "res.partner.evaluation_result": (
                "Row Epsilon Partner - Row Delta Type",
                ("Row Epsilon Partner", "Row Delta Type"),
            ),
        }

    def test_row_models_display_name_and_search(self):
        """Show and find each row model by its two identifying names.

        Pure Python -- trigger P1 (L-01: the ``call`` action discards the
        return value of ``name_get`` and ``name_search``).
        """
        records = self._create_row_records()
        for model_name, expected in self._get_row_expectations().items():
            display_name, terms = expected
            record = records[model_name]
            self.assertEqual(record.name_get(), [(record.id, display_name)])
            for term in terms:
                found = [item[0] for item in self.env[model_name].name_search(term)]
                self.assertIn(record.id, found, "%s: %s" % (model_name, term))

    def test_row_models_name_search_negative(self):
        """Skip unrelated text and defer negative operators to the core.

        Pure Python -- trigger P1 (L-01: the ``call`` action discards the
        return value of ``name_search``).
        """
        records = self._create_row_records()
        for model_name, expected in self._get_row_expectations().items():
            record = records[model_name]
            model = self.env[model_name]
            found = [item[0] for item in model.name_search("zzz-no-such-row")]
            self.assertNotIn(record.id, found, model_name)
            # The core implementation logs a warning for a model without
            # ``_rec_name``; capturing it proves ``super()`` was reached.
            with self.assertLogs("odoo.models", level="WARNING"):
                result = model.name_search(
                    expected[1][0],
                    args=[("id", "=", record.id)],
                    operator="not ilike",
                )
            self.assertEqual([item[0] for item in result], [record.id], model_name)

    def test_value_set_item_ordered_by_sequence(self):
        """Read the items of a value set back in ``sequence`` order.

        Pure Python -- trigger P3 (L-06: the row order of a one2many field
        cannot be asserted from YAML).
        """
        value_set = self.env["partner_evaluation_value_set"].create(
            {"name": "Ordered Value Set", "code": "ORD-VS"}
        )
        set_items = self.env["partner_evaluation_value_set.item"]
        for sequence in (20, 10):
            item = self.env["partner_evaluation_value_item"].create(
                {"name": "Item %s" % sequence, "code": "ORD-%s" % sequence}
            )
            set_items.create(
                {"set_id": value_set.id, "item_id": item.id, "sequence": sequence}
            )
        value_set.invalidate_cache()
        self.assertEqual(value_set.value_ids.mapped("sequence"), [10, 20])
