# -*- coding: utf-8 -*-
import threading
from odoo import models
from odoo.tools.misc import split_every, clean_context


class MailThread(models.AbstractModel):
    """Extend mail.thread to handle 'both' notification type.

    This override ensures that users with notification_type='both' receive
    notifications through both email and Odoo inbox simultaneously.

    Key considerations:
    - mail.notification has a unique constraint on (mail_message_id, res_partner_id)
    - We create ONE notification record (type='inbox') for inbox display
    - We create mail.mail record for email delivery
    - We skip creating a second notification record for email
    """
    _inherit = 'mail.thread'

    def _notify_thread(self, message, msg_vals=False, **kwargs):
        """Override to handle 'both' notification type in the main orchestrator.

        This method marks 'both' users so they can be processed by both
        inbox and email notification methods without duplicate records.
        """
        # Add lang to context immediately since it will be useful in various rendering later
        self = self._fallback_lang()
        self._raise_for_invalid_parameters(
            set(kwargs.keys()),
            restricting_names=self._get_notify_valid_parameters()
        )

        msg_vals = msg_vals if msg_vals else {}
        recipients_data = self._notify_get_recipients(message, msg_vals, **kwargs)
        if not recipients_data:
            return recipients_data

        # Mark 'both' users for special handling
        both_partner_ids = set()
        for r in recipients_data:
            if r.get("notif") == "both":
                both_partner_ids.add(r["id"])

        # Cache data fetched by manual query to avoid extra queries
        for r in filter(lambda r: r["uid"], recipients_data):
            user = self.env["res.users"].browse(r["uid"])
            self.env.cache.insert_missing(user, user._fields["partner_id"], [r["id"]])

        # Check for scheduled notifications
        scheduled_date = self._is_notification_scheduled(kwargs.pop('scheduled_date', None))
        if scheduled_date:
            import json
            self.env['mail.message.schedule'].sudo().create({
                'scheduled_datetime': scheduled_date,
                'mail_message_id': message.id,
                'notification_parameters': json.dumps(kwargs),
            })
        else:
            # Pass both_partner_ids to notification methods via context
            self_with_both = self.with_context(both_notification_partner_ids=both_partner_ids)
            self_with_both._notify_thread_by_inbox(message, recipients_data, msg_vals=msg_vals, **kwargs)
            self_with_both._notify_thread_by_email(message, recipients_data, msg_vals=msg_vals, **kwargs)
            self_with_both._notify_thread_by_web_push(message, recipients_data, msg_vals, **kwargs)

        return recipients_data

    def _notify_thread_by_inbox(self, message, recipients_data, msg_vals=False, **kwargs):
        """Override to include 'both' users in inbox notifications.

        Users with notification_type='both' should receive inbox notifications
        in addition to email notifications.
        """
        # Get 'both' partner IDs from context
        both_partner_ids = self.env.context.get('both_notification_partner_ids', set())

        # Include 'both' users in inbox processing
        inbox_pids_uids = sorted(
            [(r["id"], r["uid"]) for r in recipients_data
             if r["notif"] == "inbox" or r["id"] in both_partner_ids]
        )

        if inbox_pids_uids:
            notif_create_values = [
                {
                    "author_id": message.author_id.id,
                    "mail_message_id": message.id,
                    "notification_status": "sent",
                    "notification_type": "inbox",
                    "res_partner_id": pid_uid[0],
                }
                for pid_uid in inbox_pids_uids
            ]
            # sudo: mail.notification - creating notifications is the purpose of notify methods
            self.env["mail.notification"].sudo().create(notif_create_values)

            users = self.env["res.users"].browse(i[1] for i in inbox_pids_uids if i[1])
            # sudo: mail.followers - reading followers of target users in batch
            followers = self.env["mail.followers"].sudo().search(
                [
                    ("res_model", "=", message.model),
                    ("res_id", "=", message.res_id),
                    ("partner_id", "in", users.partner_id.ids),
                ]
            )
            for user in users:
                user._bus_send_store(
                    message.with_user(user).with_context(allowed_company_ids=[]),
                    msg_vals=msg_vals,
                    for_current_user=True,
                    add_followers=True,
                    followers=followers,
                    notification_type="mail.message/inbox",
                )

    def _notify_thread_by_email(self, message, recipients_data, msg_vals=False,
                                mail_auto_delete=True,
                                model_description=False, force_email_company=False,
                                force_email_lang=False, subtitles=None,
                                resend_existing=False, force_send=True,
                                send_after_commit=True, **kwargs):
        """Override to include 'both' users in email notifications.

        Users with notification_type='both' should receive email notifications.
        IMPORTANT: We skip creating mail.notification records for 'both' users
        since they already have inbox notification records (unique constraint).
        """
        # Get 'both' partner IDs from context
        both_partner_ids = self.env.context.get('both_notification_partner_ids', set())

        # Include 'both' users in email processing
        partners_data = [r for r in recipients_data
                        if r['notif'] == 'email' or r['id'] in both_partner_ids]
        if not partners_data:
            return True

        base_mail_values = self._notify_by_email_get_base_mail_values(
            message,
            additional_values={'auto_delete': mail_auto_delete}
        )

        # Clean the context to get rid of residual default_* keys
        SafeMail = self.env['mail.mail'].sudo().with_context(clean_context(self._context))
        SafeNotification = self.env['mail.notification'].sudo().with_context(clean_context(self._context))
        emails = self.env['mail.mail'].sudo()

        gen_batch_size = int(
            self.env['ir.config_parameter'].sudo().get_param('mail.batch_size')
        ) or 50
        notif_create_values = []

        for _lang, render_values, recipients_group in self._notify_get_classified_recipients_iterator(
            message,
            partners_data,
            msg_vals=msg_vals,
            model_description=model_description,
            force_email_company=force_email_company,
            force_email_lang=force_email_lang,
            subtitles=subtitles,
        ):
            # Generate notification email content
            mail_body = self._notify_by_email_render_layout(
                message,
                recipients_group,
                msg_vals=msg_vals,
                render_values=render_values,
            )
            recipients_ids = recipients_group.pop('recipients')

            # Create email
            for recipients_ids_chunk in split_every(gen_batch_size, recipients_ids):
                mail_values = self._notify_by_email_get_final_mail_values(
                    recipients_ids_chunk,
                    base_mail_values,
                    additional_values={'body_html': mail_body}
                )
                new_email = SafeMail.create(mail_values)

                if new_email and recipients_ids_chunk:
                    # Filter out 'both' users from notification creation
                    # They already have inbox notifications (unique constraint)
                    tocreate_recipient_ids = [
                        rid for rid in recipients_ids_chunk
                        if rid not in both_partner_ids
                    ]

                    if resend_existing and tocreate_recipient_ids:
                        existing_notifications = self.env['mail.notification'].sudo().search([
                            ('mail_message_id', '=', message.id),
                            ('notification_type', '=', 'email'),
                            ('res_partner_id', 'in', tocreate_recipient_ids)
                        ])
                        if existing_notifications:
                            tocreate_recipient_ids = [
                                rid for rid in tocreate_recipient_ids
                                if rid not in existing_notifications.mapped('res_partner_id.id')
                            ]
                            existing_notifications.write({
                                'notification_status': 'ready',
                                'mail_mail_id': new_email.id,
                            })

                    # Create notification records only for non-'both' users
                    notif_create_values += [{
                        'author_id': message.author_id.id,
                        'is_read': True,  # discard Inbox notification for email users
                        'mail_mail_id': new_email.id,
                        'mail_message_id': message.id,
                        'notification_status': 'ready',
                        'notification_type': 'email',
                        'res_partner_id': recipient_id,
                    } for recipient_id in tocreate_recipient_ids]

                    # For 'both' users, update their inbox notification with mail_mail_id
                    both_recipients_in_chunk = [
                        rid for rid in recipients_ids_chunk
                        if rid in both_partner_ids
                    ]
                    if both_recipients_in_chunk:
                        existing_inbox_notifs = self.env['mail.notification'].sudo().search([
                            ('mail_message_id', '=', message.id),
                            ('res_partner_id', 'in', both_recipients_in_chunk),
                        ])
                        if existing_inbox_notifs:
                            existing_inbox_notifs.write({
                                'mail_mail_id': new_email.id,
                                'notification_status': 'ready',  # Email is ready to send
                            })

                emails += new_email

        if notif_create_values:
            SafeNotification.create(notif_create_values)

        # Send emails
        test_mode = getattr(threading.current_thread(), 'testing', False)
        if force_send := self.env.context.get('mail_notify_force_send', force_send):
            force_send_limit = int(
                self.env['ir.config_parameter'].sudo().get_param('mail.mail.force.send.limit', 100)
            )
            force_send = len(emails) < force_send_limit
        if force_send and (not self.pool._init or test_mode):
            if not test_mode and send_after_commit:
                emails.send_after_commit()
            else:
                emails.send()

        return True
