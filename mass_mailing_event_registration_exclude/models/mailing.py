# Copyright 2016 Tecnativa - Antonio Espinosa
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models
from odoo.fields import Domain


class MassMailing(models.Model):
    _inherit = "mailing.mailing"

    def event_filtered_ids(self, model, domain, field="email"):
        field = field or "email"
        exclude_emails = []
        if self.event_id:
            exclude = self.exclude_event_state_ids.mapped("code")
            reg_domain = False
            registrations = self.env["event.registration"]
            if exclude:
                reg_domain = [
                    ("event_id", "=", self.event_id.id),
                    ("state", "in", exclude),
                ]
            if reg_domain:
                registrations = registrations.search(reg_domain)
            if registrations:
                exclude_emails = registrations.mapped("email")
        # The domain can arrive as a list or as a Domain object (Odoo 19.0+)
        apply_domain = Domain(domain or [])
        if exclude_emails:
            apply_domain &= Domain(field, "not in", exclude_emails)
        rows = model.search(apply_domain)
        return rows.ids

    def _default_exclude_event_state_ids(self):
        # All the states are wanted: the list is small and fixed by the data file
        # pylint: disable=no-search-all
        return self.env["event.registration.state"].search([])

    event_id = fields.Many2one(string="Event related", comodel_name="event.event")
    exclude_event_state_ids = fields.Many2many(
        comodel_name="event.registration.state",
        string="Exclude",
        default=lambda self: self._default_exclude_event_state_ids(),
    )

    def _get_recipients(self):
        res_ids = super()._get_recipients()
        if res_ids:
            domain = [("id", "in", res_ids)]
            res_ids = self.event_filtered_ids(
                self.env[self.mailing_model_real], domain, field="email"
            )
        return res_ids
