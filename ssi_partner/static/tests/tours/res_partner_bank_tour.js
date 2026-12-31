// Copyright 2027 OpenSynergy Indonesia
// Copyright 2027 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_partner.res_partner_bank_tour", function (require) {
    "use strict";

    var tour = require("web_tour.tour");

    // IK: docs/res_partner_bank/01-create.md
    tour.register(
        "ssi_partner_res_partner_bank_create",
        {
            test: true,
            url: "/web",
        },
        [
            // ── Flow 1 — Open the Bank Accounts menu. The "Bank Accounts"
            // section header is not clickable, only its leaf is.
            tour.stepUtils.showAppsMenuItem(),
            {
                content: "Open the Contacts app",
                trigger: '.o_app[data-menu-xmlid="contacts.menu_contacts"]',
            },
            {
                content: "Open the Configuration menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_partner.res_partner_menu_config"]',
            },
            {
                content: "Open the Bank Accounts menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="contacts.menu_action_res_partner_bank_form"]',
            },
            {
                content: "Bank Accounts list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Bank Accounts)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },

            // ── Flow 2 — Click the Create button.
            {
                content: "Click Create",
                trigger: ".o_list_button_add",
                extra_trigger: ".o_list_view",
            },
            {
                content: "Form is open in edit mode",
                trigger: ".o_form_view.o_form_editable",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },

            // ── Flow 3 — Fill in the required fields.
            {
                content: "Fill in Account Number",
                trigger: ".o_field_widget[name='acc_number']",
                extra_trigger: ".o_form_view.o_form_editable",
                run: "text TOUR-ACC-0001",
            },
            {
                content: "Search the Account Holder",
                trigger: ".o_field_many2one[name='partner_id'] input",
                run: "text TOUR Bank Holder",
            },
            {
                content: "Select the Account Holder",
                trigger: ".ui-autocomplete .ui-menu-item a:contains(TOUR Bank Holder)",
                in_modal: false,
            },

            // ── Flow 4 — Optional fields: Bank and Usage.
            {
                content: "Search the Bank",
                trigger: ".o_field_many2one[name='bank_id'] input",
                run: "text TOUR Tour Bank",
            },
            {
                content: "Select the Bank",
                trigger: ".ui-autocomplete .ui-menu-item a:contains(TOUR Tour Bank)",
                in_modal: false,
            },
            {
                content: "Search the Usage",
                trigger: ".o_field_many2one[name='usage_id'] input",
                run: "text TOUR Account Usage",
            },
            {
                content: "Select the Usage",
                trigger:
                    ".ui-autocomplete .ui-menu-item a:contains(TOUR Account Usage)",
                in_modal: false,
            },

            // ── Flow 5 — Click Save.
            {
                content: "Save the record",
                trigger: ".o_form_button_save",
            },

            // ── Post-Condition — the bank account is created and displayed.
            {
                content: "Bank account is saved and displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(TOUR-ACC-0001)",
                extra_trigger: ".o_form_view.o_form_readonly",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
        ]
    );
});
