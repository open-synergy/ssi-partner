# Copyright 2022 OpenSynergy Indonesia
# Copyright 2022 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.osv import expression


class PartnerEvaluationTypeQuestion(models.Model):
    """
    Detail line configuring one question of a
    ``partner_evaluation_type``.

    Each line links a ``partner_evaluation_question_type`` to the
    parent evaluation type in a given ``sequence``, and is used as
    the template to create a ``partner_evaluation.question`` when an
    evaluation of that type is opened.
    """

    _name = "partner_evaluation_type.question"
    _description = "Partner Evaluation Type - Question"
    _order = "type_id, sequence"

    type_id = fields.Many2one(
        string="Partner Evaluation Type",
        comodel_name="partner_evaluation_type",
        required=True,
        ondelete="cascade",
    )
    sequence = fields.Integer(
        string="Sequence",
        required=True,
        default=5,
        readonly=True,
    )
    question_type_id = fields.Many2one(
        string="Question Type",
        comodel_name="partner_evaluation_question_type",
        required=True,
    )

    def name_get(self):
        """Override to identify a row by its evaluation type and question type.

        The model has no ``name`` field, so the default display name would
        be the technical model name followed by the record id.

        :return: list of ``(id, "<type> - <question type>")`` tuples
        """
        result = []
        for record in self:
            name = "%s - %s" % (
                record.type_id.name or "/",
                record.question_type_id.name or "",
            )
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Override to search rows by evaluation type or question type name.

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
            ("type_id.name", operator, name),
            ("question_type_id.name", operator, name),
        ]
        return self._search(
            expression.AND([domain, args or []]),
            limit=limit,
            access_rights_uid=name_get_uid,
        )

    def _create_evaluation_question(self, evaluation):
        """Create a ``partner_evaluation.question`` from this line.

        :param evaluation: the ``partner_evaluation`` record the new
            question line is attached to
        """
        self.ensure_one()
        self.env["partner_evaluation.question"].create(
            {
                "evaluation_id": evaluation.id,
                "sequence": self.sequence,
                "question_type_id": self.question_type_id.id,
            }
        )
