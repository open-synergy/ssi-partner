# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.osv import expression


class InsuranceProductRate(models.Model):
    """
    Represents one effective-dated rate line of an insurance product.
    Tracks the employer/employee contribution split, the resulting
    total rate, and an optional cap amount for a given effective date.
    """

    _name = "insurance_product.rate"
    _description = "Insurance Product - Rate"
    _order = "insurance_product_id, effective_date"

    insurance_product_id = fields.Many2one(
        string="Insurance Product",
        comodel_name="insurance_product",
        required=True,
        ondelete="cascade",
        help="Insurance product this rate belongs to.",
    )
    effective_date = fields.Date(
        string="Effective Date",
        required=True,
        help="Date from which this rate becomes effective.",
    )
    employer_rate = fields.Float(
        string="Employer Rate (%)",
        required=True,
        help="Rate contribution percentage by the employer.",
    )
    employee_rate = fields.Float(
        string="Employee Rate (%)",
        required=True,
        help="Rate contribution percentage by the employee.",
    )
    total_rate = fields.Float(
        string="Total Rate (%)",
        compute="_compute_total_rate",
        store=True,
        help="Total rate computed from employer and employee rates.",
    )
    cap_amount = fields.Float(
        string="Cap Amount",
        help="Maximum amount cap for this rate.",
    )

    def name_get(self):
        """Override to identify a rate by its product and effective date.

        The model has no ``name`` field, so the default display name would
        be the technical model name followed by the record id.

        :return: list of ``(id, "<product> - <effective date>")`` tuples
        """
        result = []
        for record in self:
            name = "%s - %s" % (
                record.insurance_product_id.name or "/",
                fields.Date.to_string(record.effective_date) or "",
            )
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Override to search rates by insurance product name.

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
        domain = [("insurance_product_id.name", operator, name)]
        return self._search(
            expression.AND([domain, args or []]),
            limit=limit,
            access_rights_uid=name_get_uid,
        )

    @api.depends("employer_rate", "employee_rate")
    def _compute_total_rate(self):
        """Sum the employer and employee rates into ``total_rate``.

        :return: None. Writes ``total_rate`` on every record in ``self``.
        """
        for rec in self:
            rec.total_rate = rec.employer_rate + rec.employee_rate
