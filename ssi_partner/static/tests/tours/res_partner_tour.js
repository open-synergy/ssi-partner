// Copyright 2027 OpenSynergy Indonesia
// Copyright 2027 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_partner.res_partner_tour", function (require) {
    "use strict";

    var tour = require("web_tour.tour");

    // IK: docs/res_partner/01-create.md
    tour.register(
        "ssi_partner_res_partner_create",
        {
            test: true,
            url: "/web",
        },
        [
            // ── Flow 1 — Open the Contacts > Contacts menu.
            tour.stepUtils.showAppsMenuItem(),
            {
                content: "Open the Contacts app",
                trigger: '.o_app[data-menu-xmlid="contacts.menu_contacts"]',
            },
            {
                content: "Contacts app landing page is displayed",
                trigger: ".o_control_panel .breadcrumb-item.active:contains(Contacts)",
                extra_trigger: ".o_kanban_view",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
            {
                content: "Open the Contacts menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="contacts.res_partner_menu_contacts"]',
                run: function (actions) {
                    // The menu is the app landing page, so it reloads the same
                    // action: mark the old controller to detect the remount.
                    $(".o_control_panel").addClass("oe_tour_stale");
                    actions.click();
                },
            },
            {
                content: "Contacts action is remounted",
                trigger: ".o_control_panel:not(.oe_tour_stale)",
                extra_trigger: ".o_kanban_view",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },

            // ── Flow 2 — Click the Create button.
            {
                content: "Click Create",
                trigger: ".o-kanban-button-new",
                extra_trigger: ".o_kanban_view",
            },
            {
                content: "Form is open in edit mode",
                trigger: ".o_form_view.o_form_editable",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },

            // ── Flow 3 — Choose Individual.
            {
                content: "Choose Individual",
                trigger:
                    ".o_field_widget[name='company_type'] input[data-value='person']",
                extra_trigger: ".o_form_view.o_form_editable",
            },

            // ── Flow 4 — Fill in the required field (Name). The combined
            // selector covers the partner_autocomplete widget, which is only
            // installed in one of the CI jobs.
            {
                content: "Fill in Name",
                trigger:
                    "input.o_field_widget[name='name'], .o_field_widget[name='name'] input",
                extra_trigger: ".o_form_view.o_form_editable",
                run: "text TOUR Contact Create",
            },

            // ── Flow 5 — Personal Information page, identity fields.
            {
                content: "Open the Personal Information page",
                trigger: ".o_notebook .nav-link:contains(Personal Information)",
            },
            {
                content: "Fill in Nickname",
                trigger: ".tab-pane.active .o_field_widget[name='nickname']",
                run: "text TOUR Nick",
            },
            {
                content: "Search the Religion",
                trigger: ".tab-pane.active .o_field_many2one[name='religion_id'] input",
                run: "text TOUR Contact Religion",
            },
            {
                content: "Select the Religion",
                trigger:
                    ".ui-autocomplete .ui-menu-item a:contains(TOUR Contact Religion)",
                in_modal: false,
            },

            // ── Flow 6 — Family group.
            {
                content: "Search the Father",
                trigger: ".tab-pane.active .o_field_many2one[name='father_id'] input",
                run: "text TOUR Contact Father",
            },
            {
                content: "Select the Father",
                trigger:
                    ".ui-autocomplete .ui-menu-item a:contains(TOUR Contact Father)",
                in_modal: false,
            },

            // ── Flow 7 applies to companies only.

            // ── Flow 8 — Click Save.
            {
                content: "Save the record",
                trigger: ".o_form_button_save",
            },

            // ── Post-Condition — the contact is created and displayed.
            {
                content: "Contact is saved and displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(TOUR Contact Create)",
                extra_trigger: ".o_form_view.o_form_readonly",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
        ]
    );
});
