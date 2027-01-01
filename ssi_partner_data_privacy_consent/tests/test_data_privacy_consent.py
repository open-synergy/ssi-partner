# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestDataPrivacyConsent(YamlTransactionCase):
    """Cover ``res.partner.consent`` and its related master data models.

    Exercises purpose/notice master data CRUD, ACL for the
    configurator group, immutability of consent records, required
    fields, and the derivation of ``active_consent_purpose_ids`` on
    ``res.partner`` from the consent log.
    """

    def test_data_privacy_consent(self):
        """Run the data privacy consent YAML scenario."""
        self.run_yaml_scenario("test_data_privacy_consent.yaml")

    def _create_consent(self):
        """Create one consent record with its partner, notice, and purpose.

        The consent log is append-only, so callers only read the record.

        :return: ``res.partner.consent`` record
        """
        partner = self.env["res.partner"].create({"name": "Consent Subject Alpha"})
        purpose = self.env["partner_consent_purpose"].create(
            {"name": "Display Newsletter Purpose", "code": "PURPOSE-NAME"}
        )
        notice = self.env["partner_consent_notice"].create(
            {
                "name": "Display Privacy Notice",
                "code": "NOTICE-NAME",
                "version": "1.0",
                "body": "Exact text of the privacy notice.",
            }
        )
        return self.env["res.partner.consent"].create(
            {
                "partner_id": partner.id,
                "notice_id": notice.id,
                "purpose_id": purpose.id,
            }
        )

    def test_consent_display_name_and_search(self):
        """Show and find a consent by its partner and purpose names.

        Pure Python -- trigger P1 (L-01: the ``call`` action discards the
        return value of ``name_get`` and ``name_search``).
        """
        consent = self._create_consent()
        self.assertEqual(
            consent.name_get(),
            [(consent.id, "Consent Subject Alpha - Display Newsletter Purpose")],
        )
        for name in ("Consent Subject Alpha", "Display Newsletter Purpose"):
            found = consent.name_search(name)
            self.assertIn(consent.id, [item[0] for item in found])

    def test_consent_name_search_negative(self):
        """Skip unrelated text and defer negative operators to the core.

        Pure Python -- trigger P1 (L-01: the ``call`` action discards the
        return value of ``name_search``).
        """
        consent = self._create_consent()
        model = self.env["res.partner.consent"]
        found = model.name_search("zzz-no-such-consent")
        self.assertNotIn(consent.id, [item[0] for item in found])
        # The core implementation logs a warning for a model without
        # ``_rec_name``; capturing it proves ``super()`` was reached.
        with self.assertLogs("odoo.models", level="WARNING"):
            result = model.name_search(
                "Consent Subject Alpha",
                args=[("id", "=", consent.id)],
                operator="not ilike",
            )
        self.assertEqual([item[0] for item in result], [consent.id])
