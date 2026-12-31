# Copyright 2023 OpenSynergy Indonesia
# Copyright 2023 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.osv import expression


class PartnerCreditorDebtor(models.Model):
    """
    Represents a single creditor/debtor relationship between two
    ``res.partner`` records. Each record links one partner acting as
    creditor to another partner acting as debtor, and is edited inline
    from the Creditor & Debtor tab of either partner's form.
    """

    _name = "partner_creditor_debtor"
    _description = "Partner Creditors Debtors"
    _order = "sequence, id"

    sequence = fields.Integer(
        string="Sequence",
        required=True,
        default=10,
    )
    creditor_id = fields.Many2one(
        string="Creditor",
        comodel_name="res.partner",
        required=True,
    )

    debtor_id = fields.Many2one(
        string="Debtor",
        comodel_name="res.partner",
        required=True,
    )

    def name_get(self):
        """Override to identify a row by its creditor and debtor.

        The model has no ``name`` field, so the default display name would
        be the technical model name followed by the record id.

        :return: list of ``(id, "<creditor> - <debtor>")`` tuples
        """
        result = []
        for record in self:
            name = "%s - %s" % (
                record.creditor_id.name or "/",
                record.debtor_id.name or "",
            )
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Override to search rows by creditor or debtor name.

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
            ("creditor_id.name", operator, name),
            ("debtor_id.name", operator, name),
        ]
        return self._search(
            expression.AND([domain, args or []]),
            limit=limit,
            access_rights_uid=name_get_uid,
        )
