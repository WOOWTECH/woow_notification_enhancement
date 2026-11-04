# -*- coding: utf-8 -*-
# Copyright 2025-2026 WOOWTECH. License LGPL-3 (see LICENSE at the repository root).
from odoo import models

from .res_users import NOTIFICATION_TYPE_BOTH


def _recipients_as(recipients_data, notif):
    """Return ``recipients_data`` with the dual recipients handed over as ``notif`` ones.

    Core notification channels pick their recipients by ``notif`` (the user's
    ``notification_type``, see ``mail.followers._get_recipient_data``). The
    list is returned unchanged, same object, when nobody has the dual
    preference, so the notification flow of 'email' and 'inbox' recipients is
    exactly core's.
    """
    if not any(r.get('notif') == NOTIFICATION_TYPE_BOTH for r in recipients_data):
        return recipients_data
    return [
        dict(r, notif=notif) if r.get('notif') == NOTIFICATION_TYPE_BOTH else r
        for r in recipients_data
    ]


class MailThread(models.AbstractModel):
    """Notify 'Handle by both ways' users through both core channels.

    Odoo's own methods do all the work: ``_notify_thread_by_inbox`` and
    ``_notify_thread_by_web_push`` treat the dual users as inbox recipients
    (unread notification, Inbox bus update, browser push like inbox users) and
    ``_notify_thread_by_email`` treats them as email recipients (rendering,
    ``mail.mail``, delivery tracking).

    A message can have only one ``mail.notification`` per partner (unique
    index). The email step therefore reuses the notification the inbox step
    created: it becomes the ``email`` notification of the outgoing mail
    (core's ``resend_existing`` path links it to the ``mail.mail``), and it
    stays unread, so the message stays in the user's Inbox while core records
    the delivery status (sent, exception, bounce) on it like for any email
    recipient.
    """
    _inherit = 'mail.thread'

    def _notify_thread_by_inbox(self, message, recipients_data, msg_vals=False, **kwargs):
        return super()._notify_thread_by_inbox(
            message, _recipients_as(recipients_data, 'inbox'), msg_vals=msg_vals, **kwargs)

    def _notify_thread_by_email(self, message, recipients_data, msg_vals=False, **kwargs):
        dual_partner_ids = [r['id'] for r in recipients_data if r.get('notif') == NOTIFICATION_TYPE_BOTH]
        if dual_partner_ids:
            # sudo: mail.notification - managing notifications is the purpose of notify methods
            self.env['mail.notification'].sudo().search([
                ('mail_message_id', '=', message.id),
                ('res_partner_id', 'in', dual_partner_ids),
                ('notification_type', '=', 'inbox'),
            ]).write({'notification_type': 'email'})
            # core links the mail to existing email notifications instead of creating
            # duplicates; dual users without one (e.g. a model that skips the inbox
            # for comments) get a regular email notification
            kwargs['resend_existing'] = True
        return super()._notify_thread_by_email(
            message, _recipients_as(recipients_data, 'email'), msg_vals=msg_vals, **kwargs)

    def _notify_thread_by_web_push(self, message, recipients_data, msg_vals=False, **kwargs):
        # core pushes non-comment notifications (assignments, ...) to inbox users only
        return super()._notify_thread_by_web_push(
            message, _recipients_as(recipients_data, 'inbox'), msg_vals=msg_vals, **kwargs)
