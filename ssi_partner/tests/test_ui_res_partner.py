# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiResPartner(HttpSavepointCase):
    """UI/UX tour test for the ``res.partner`` work instruction.

    ``test_create`` runs the tour paired with the IK file named in its
    docstring. Pre-Condition data is prepared here in Python -- never
    through UI steps -- so the tour only walks the documented click-flow.
    """

    @classmethod
    def setUpClass(cls):
        """Prepare the IK Pre-Conditions for the create tour.

        Covers ``Access`` (admin is put in the Contacts group) and
        ``Data`` (a religion and a father contact to select).
        """
        super().setUpClass()

        cls.user_admin = cls.env.ref("base.user_admin")
        cls.env.ref("ssi_partner.contacts_configurator_group").sudo().write(
            {"users": [(4, cls.user_admin.id)]}
        )
        cls.env["res_partner_religion"].create(
            {"name": "TOUR Contact Religion", "code": "TOUR-CON-REL"}
        )
        cls.env["res.partner"].create(
            {"name": "TOUR Contact Father", "is_company": False}
        )

    def test_create(self):
        """Run the create tour for ``res.partner``.

        IK: docs/res_partner/01-create.md
        """
        self.start_tour("/web", "ssi_partner_res_partner_create", login="admin")
