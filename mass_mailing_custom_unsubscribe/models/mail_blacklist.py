# Copyright 2019 Tecnativa - Ernesto Tejeda
# Copyright 2024 Tecnativa - David Vidal
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from markupsafe import Markup

from odoo import fields, models


class MailBlackList(models.Model):
    _inherit = "mail.blacklist"

    metadata = fields.Text()

    def _get_metadata_message(self, message):
        if message and self.env.context.get("metadata"):
            return Markup("%s<br/><br/><strong>METADATA</strong><hr/><pre>%s</pre>") % (
                message,
                self.env.context["metadata"],
            )

    def _add(self, email, message=None):
        message = self._get_metadata_message(message) or message
        record = super()._add(email, message)
        if self.env.context.get("metadata"):
            record.metadata = self.env.context["metadata"]
        return record

    def _remove(self, email, message=None):
        message = self._get_metadata_message(message) or message
        record = super()._remove(email, message)
        if self.env.context.get("metadata"):
            record.metadata = self.env.context["metadata"]
        return record
