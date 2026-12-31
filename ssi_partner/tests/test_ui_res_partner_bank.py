# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiResPartnerBank(HttpSavepointCase):
    """UI/UX tour test for the ``res.partner.bank`` work instruction.

    ``test_create`` runs the tour paired with the IK file named in its
    docstring. Pre-Condition data is prepared here in Python -- never
    through UI steps -- so the tour only walks the documented click-flow.
    """

    @classmethod
    def setUpClass(cls):
        """Prepare the IK Pre-Conditions for the create tour.

        Covers ``Access`` (admin is put in the Banks Account group) and
        ``Data`` (an account holder, a bank, and an account usage).
        """
        super().setUpClass()

        cls.user_admin = cls.env.ref("base.user_admin")
        cls.env.ref("ssi_partner.banks_account_configurator_group").sudo().write(
            {"users": [(4, cls.user_admin.id)]}
        )
        cls.env["res.partner"].create({"name": "TOUR Bank Holder", "is_company": True})
        cls.env["res.bank"].create({"name": "TOUR Tour Bank"})
        cls.env["res_partner_bank_usage"].create(
            {"name": "TOUR Account Usage", "code": "TOUR-ACC-USG"}
        )

    def test_create(self):
        """Run the create tour for ``res.partner.bank``.

        IK: docs/res_partner_bank/01-create.md
        """
        self.start_tour("/web", "ssi_partner_res_partner_bank_create", login="admin")
