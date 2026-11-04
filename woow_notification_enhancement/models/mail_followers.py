# -*- coding: utf-8 -*-
# Copyright 2026 WOOWTECH. License LGPL-3 (see LICENSE at the repository root).
from odoo import models

from .res_users import NOTIFICATION_TYPE_BOTH

# context key: classify dual users as plain email recipients
CTX_BOTH_AS_EMAIL = 'woow_notification_both_as_email'


class MailFollowers(models.Model):
    _inherit = 'mail.followers'

    def _get_recipient_data(self, records, message_type, subtype_id, pids=None):
        """Classify dual users as 'email' recipients when ``CTX_BOTH_AS_EMAIL`` is set.

        Used by flows that only deal with emails, such as resending a failed
        notification email (see ``mail.resend.partner``).
        """
        recipients_data = super()._get_recipient_data(records, message_type, subtype_id, pids=pids)
        if self.env.context.get(CTX_BOTH_AS_EMAIL):
            for partners_data in recipients_data.values():
                for partner_data in partners_data.values():
                    if partner_data.get('notif') == NOTIFICATION_TYPE_BOTH:
                        partner_data['notif'] = 'email'
        return recipients_data
