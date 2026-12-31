# Copyright 2023 OpenSynergy Indonesia
# Copyright 2023 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.osv import expression


class ResPartnerEvaluationResult(models.Model):
    """
    Tracks, per partner and evaluation type, the latest and previous
    ``done`` evaluation results.

    Created once a partner completes its first evaluation of a given
    type, then kept up to date as new evaluations reach ``done``, so
    reports can show whether the partner's result changed.
    """

    _name = "res.partner.evaluation_result"
    _description = "res.partner - Evaluation Result"

    partner_id = fields.Many2one(
        string="Partner",
        comodel_name="res.partner",
        ondelete="cascade",
        required=True,
    )
    type_id = fields.Many2one(
        string="Evaluation Type",
        comodel_name="partner_evaluation_type",
        ondelete="restrict",
        required=True,
    )
    latest_evaluation_id = fields.Many2one(
        string="Latest Evaluation",
        comodel_name="partner_evaluation",
        compute="_compute_latest_evaluation_id",
        store=True,
        compute_sudo=True,
    )
    result_id = fields.Many2one(
        string="Result",
        related="latest_evaluation_id.final_result_id",
        store=True,
        compute_sudo=True,
    )
    date = fields.Date(
        related="latest_evaluation_id.date",
        store=True,
        compute_sudo=True,
    )

    previous_evaluation_id = fields.Many2one(
        string="Previous Evaluation",
        comodel_name="partner_evaluation",
        compute="_compute_latest_evaluation_id",
        store=True,
        compute_sudo=True,
    )
    previous_result_id = fields.Many2one(
        string="Previous Result",
        related="previous_evaluation_id.final_result_id",
        store=True,
        compute_sudo=True,
    )
    previous_date = fields.Date(
        related="previous_evaluation_id.date",
        store=True,
        compute_sudo=True,
    )
    diff_evaluation = fields.Boolean(
        string="Latest Diff Than Previous",
        compute="_compute_latest_evaluation_id",
        store=True,
        compute_sudo=True,
    )

    def name_get(self):
        """Override to identify a row by its partner and evaluation type.

        The model has no ``name`` field, so the default display name would
        be the technical model name followed by the record id.

        :return: list of ``(id, "<partner> - <type>")`` tuples
        """
        result = []
        for record in self:
            name = "%s - %s" % (
                record.partner_id.name or "/",
                record.type_id.name or "",
            )
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Override to search rows by partner or evaluation type name.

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
            ("type_id.name", operator, name),
        ]
        return self._search(
            expression.AND([domain, args or []]),
            limit=limit,
            access_rights_uid=name_get_uid,
        )

    @api.depends(
        "partner_id",
        "partner_id.partner_evaluation_ids",
        "partner_id.partner_evaluation_ids.type_id",
        "partner_id.partner_evaluation_ids.state",
        "partner_id.partner_evaluation_ids.final_result_id",
    )
    def _compute_latest_evaluation_id(self):
        """Resolve the latest/previous ``done`` evaluation of the type.

        Filters the partner's evaluations of ``type_id`` to ``done``
        state, ordered by the model's default order (most recent
        first): the first becomes ``latest_evaluation_id``, the
        second ``previous_evaluation_id``, and
        ``diff_evaluation`` is set when both exist and differ.
        """
        for record in self:
            latest = previous = diff = False
            evaluations = record.partner_id.partner_evaluation_ids.filtered(
                lambda r: r.state == "done" and r.type_id.id == record.type_id.id
            )
            if evaluations:
                latest = evaluations[0]

            if len(evaluations) >= 2:
                previous = evaluations[1]

            if latest != previous and previous:
                diff = True

            record.latest_evaluation_id = latest
            record.previous_evaluation_id = previous
            record.diff_evaluation = diff
