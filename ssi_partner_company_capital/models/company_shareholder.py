# Copyright 2023 OpenSynergy Indonesia
# Copyright 2023 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.osv import expression


class CompanyShareholder(models.Model):
    """
    Represents a single shareholder holding shares of a company contact.
    Each record links one company partner to a shareholder partner and
    records how many shares that shareholder holds, and is edited
    inline from the Capital tab of the company's own contact form.
    """

    _name = "company.shareholder"
    _description = "Company Shareholder"
    _order = "partner_id, sequence, id"

    partner_id = fields.Many2one(
        string="Partner",
        comodel_name="res.partner",
        required=True,
        ondelete="cascade",
    )
    sequence = fields.Integer(
        string="Sequence",
        required=True,
        default=10,
    )
    shareholder_id = fields.Many2one(
        string="Shareholder",
        comodel_name="res.partner",
        required=True,
    )
    number_of_share = fields.Integer(
        string="Num. Of Share",
        required=True,
        default=1,
    )

    def name_get(self):
        """Override to identify a row by its company and shareholder.

        The model has no ``name`` field, so the default display name would
        be the technical model name followed by the record id.

        :return: list of ``(id, "<partner> - <shareholder>")`` tuples
        """
        result = []
        for record in self:
            name = "%s - %s" % (
                record.partner_id.name or "/",
                record.shareholder_id.name or "",
            )
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Override to search rows by company or shareholder name.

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
            ("partner_id.name", operator, name),
            ("shareholder_id.name", operator, name),
        ]
        return self._search(
            expression.AND([domain, args or []]),
            limit=limit,
            access_rights_uid=name_get_uid,
        )
