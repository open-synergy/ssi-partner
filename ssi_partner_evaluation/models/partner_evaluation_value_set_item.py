# Copyright 2022 OpenSynergy Indonesia
# Copyright 2022 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.osv import expression


class PartnerEvaluationValueSetItem(models.Model):
    """
    Detail line linking a ``partner_evaluation_value_item`` into a
    ``partner_evaluation_value_set``, in a given display ``sequence``.
    """

    _name = "partner_evaluation_value_set.item"
    _description = "Partner Evaluation Value Set - Item"
    _order = "set_id, sequence, id"

    set_id = fields.Many2one(
        string="Value Set",
        comodel_name="partner_evaluation_value_set",
        required=True,
        ondelete="cascade",
    )
    sequence = fields.Integer(
        string="Sequence",
        required=True,
        default=5,
    )
    item_id = fields.Many2one(
        string="Item",
        comodel_name="partner_evaluation_value_item",
        required=True,
        ondelete="restrict",
    )

    def name_get(self):
        """Override to identify a row by its value set and item.

        The model has no ``name`` field, so the default display name would
        be the technical model name followed by the record id.

        :return: list of ``(id, "<value set> - <item>")`` tuples
        """
        result = []
        for record in self:
            name = "%s - %s" % (
                record.set_id.name or "/",
                record.item_id.name or "",
            )
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Override to search rows by value set or item name.

        An empty ``name`` or a negative operator is left to the standard
        implementation.

        :param name: text typed by the user
        :param args: additional search domain
        :param operator: domain operator used to match ``name``
        :param limit: maximum number of records to return
        :param name_get_uid: user used for the access rights check
        :return: ids of the matching records
        """
        if not name or operator in expression.NEGATIVE_TERM_OPERATORS:
            return super()._name_search(
                name,
                args=args,
                operator=operator,
                limit=limit,
                name_get_uid=name_get_uid,
            )
        domain = [
            "|",
            ("set_id.name", operator, name),
            ("item_id.name", operator, name),
        ]
        return self._search(
            expression.AND([domain, args or []]),
            limit=limit,
            access_rights_uid=name_get_uid,
        )
