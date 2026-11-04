# -*- coding: utf-8 -*-
# Copyright 2026 WOOWTECH. License LGPL-3 (see LICENSE at the repository root).
from odoo import models

from ..models.mail_followers import CTX_BOTH_AS_EMAIL


class MailResendPartner(models.TransientModel):
    _inherit = 'mail.resend.partner'

    def action_resend(self):
        """Resend the failed email of dual users too.

        Core only resends to recipients classified as 'email'; a dual user's
        failed notification is an email notification as well.
        """
        return super(MailResendPartner, self.with_context(**{CTX_BOTH_AS_EMAIL: True})).action_resend()
