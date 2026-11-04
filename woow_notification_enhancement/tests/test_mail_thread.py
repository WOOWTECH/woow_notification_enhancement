# -*- coding: utf-8 -*-
# Copyright 2025-2026 WOOWTECH. License LGPL-3 (see LICENSE at the repository root).
import json
from datetime import timedelta
from unittest.mock import patch

from odoo import fields
from odoo.addons.mail.models import mail_thread as core_mail_thread
from odoo.addons.mail.models.mail_thread import MailThread as CoreMailThread
from odoo.addons.mail.tests.common import MailCommon, mail_new_test_user
from odoo.tests import tagged
from odoo.tools import mute_logger


@tagged('-at_install', 'post_install', 'woow_notification')
class TestNotificationDelivery(MailCommon):
    """A posted message reaches each recipient through the channels of its
    notification preference: email, inbox, both (this module), portal users
    and partners without user (email)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # woow_portal_notification, when installed, keeps portal email
        # notifications unread: pin Odoo's default, these tests are about
        # this module only
        cls.env['ir.config_parameter'].sudo().set_param('woow_portal_notification.portal_unread', '0')

        def new_user(login, groups, notification_type):
            return mail_new_test_user(
                cls.env, login=login, groups=groups, email=f'{login}@example.com',
                name=login.replace('_', ' ').title(), notification_type=notification_type,
            )

        cls.user_email = new_user('wne_email', 'base.group_user', 'email')
        cls.user_inbox = new_user('wne_inbox', 'base.group_user', 'inbox')
        cls.user_both = new_user('wne_both', 'base.group_user', 'both')
        cls.user_portal = new_user('wne_portal', 'base.group_portal', 'email')
        cls.partner_customer = cls.env['res.partner'].create({
            'name': 'Wne Customer', 'email': 'wne_customer@example.com',
        })
        cls.test_record = cls.env['res.partner'].with_context(cls._test_context).create({
            'name': 'Wne Notified Record',
        })

    # ------------------------------------------------------------
    # helpers
    # ------------------------------------------------------------

    def _post(self, followers=None, **post_values):
        """Post a comment as admin on the test record; return the message and,
        per follower, how much its needaction (Inbox) counter grew."""
        followers = followers or self.env['res.partner']
        if followers:
            self.test_record.message_subscribe(partner_ids=followers.ids)
        watched = followers | self.env['res.partner'].browse(post_values.get('partner_ids', []))
        before = {partner: partner._get_needaction_count() for partner in watched}
        with self.mock_mail_gateway(), self.mock_bus():
            message = self.test_record.with_user(self.user_admin).message_post(
                body='<p>Woow notification test</p>',
                message_type='comment',
                subtype_xmlid='mail.mt_comment',
                **post_values,
            )
        needaction_delta = {
            partner: partner._get_needaction_count() - count for partner, count in before.items()
        }
        return message, needaction_delta

    def _notification(self, message, partner):
        notification = message.notification_ids.filtered(lambda n: n.res_partner_id == partner)
        self.assertEqual(len(notification), 1, f'exactly one notification for {partner.name}')
        return notification

    def _mails_to(self, message, partner):
        return self._new_mails.filtered(
            lambda mail: mail.mail_message_id == message and partner in mail.recipient_ids
        )

    def _emails_to(self, partner):
        return [email for email in self._mails if any(partner.email in to for to in email['email_to'])]

    def _needaction(self, message, user):
        # mail.message.needaction does not depend on the user in the cache
        message.invalidate_recordset(['needaction'])
        return message.with_user(user).needaction

    def _inbox_bus_notifications(self, partner):
        channel = [self.env.cr.dbname, 'res.partner', partner.id]
        return self._new_bus_notifs.filtered(
            lambda n: json.loads(n.channel) == channel
            and json.loads(n.message)['type'] == 'mail.message/inbox'
        )

    def _assert_email_recipient(self, message, needaction_delta, partner, user=None):
        """Notified by email only: read email notification linked to the sent mail."""
        notification = self._notification(message, partner)
        self.assertEqual(notification.notification_type, 'email')
        self.assertTrue(notification.is_read)
        self.assertEqual(notification.notification_status, 'sent')
        mail = self._mails_to(message, partner)
        self.assertEqual(len(mail), 1)
        self.assertEqual(notification.mail_mail_id, mail)
        self.assertSentEmail(self.partner_admin, [partner])
        self.assertEqual(needaction_delta[partner], 0)
        self.assertFalse(self._inbox_bus_notifications(partner))
        if user:
            self.assertFalse(self._needaction(message, user))

    def _assert_inbox_recipient(self, message, needaction_delta, partner, user):
        """Notified in the Inbox only: unread inbox notification, no email."""
        notification = self._notification(message, partner)
        self.assertEqual(notification.notification_type, 'inbox')
        self.assertFalse(notification.is_read)
        self.assertEqual(notification.notification_status, 'sent')
        self.assertFalse(notification.mail_mail_id)
        self.assertFalse(self._mails_to(message, partner))
        self.assertFalse(self._emails_to(partner))
        self.assertEqual(needaction_delta[partner], 1)
        self.assertEqual(len(self._inbox_bus_notifications(partner)), 1)
        self.assertTrue(self._needaction(message, user))

    def _assert_both_recipient(self, message, needaction_delta, partner, user):
        """Notified both ways: one notification, unread (Inbox) and tracking the sent email."""
        notification = self._notification(message, partner)
        self.assertEqual(notification.notification_type, 'email')
        self.assertFalse(notification.is_read)
        self.assertEqual(notification.notification_status, 'sent')
        mail = self._mails_to(message, partner)
        self.assertEqual(len(mail), 1)
        self.assertEqual(notification.mail_mail_id, mail)
        self.assertSentEmail(self.partner_admin, [partner])
        self.assertEqual(needaction_delta[partner], 1)
        self.assertEqual(len(self._inbox_bus_notifications(partner)), 1)
        self.assertTrue(self._needaction(message, user))

    # ------------------------------------------------------------
    # tests
    # ------------------------------------------------------------

    def test_post_email_user(self):
        partner = self.user_email.partner_id
        message, needaction_delta = self._post(partner)
        self._assert_email_recipient(message, needaction_delta, partner, self.user_email)

    def test_post_inbox_user(self):
        partner = self.user_inbox.partner_id
        message, needaction_delta = self._post(partner)
        self._assert_inbox_recipient(message, needaction_delta, partner, self.user_inbox)

    def test_post_both_user(self):
        partner = self.user_both.partner_id
        message, needaction_delta = self._post(partner)
        self._assert_both_recipient(message, needaction_delta, partner, self.user_both)

    def test_post_portal_user(self):
        partner = self.user_portal.partner_id
        message, needaction_delta = self._post(partner)
        self._assert_email_recipient(message, needaction_delta, partner)

    def test_post_partner_without_user(self):
        message, needaction_delta = self._post(self.partner_customer)
        self._assert_email_recipient(message, needaction_delta, self.partner_customer)

    def test_post_all_recipient_kinds(self):
        """Direct recipients of every kind in one message."""
        recipients = (
            self.user_email.partner_id | self.user_inbox.partner_id | self.user_both.partner_id
            | self.user_portal.partner_id | self.partner_customer
        )
        message, needaction_delta = self._post(partner_ids=recipients.ids)
        self.assertEqual(message.notification_ids.res_partner_id, recipients)
        self.assertEqual(len(message.notification_ids), len(recipients))
        self._assert_email_recipient(message, needaction_delta, self.user_email.partner_id, self.user_email)
        self._assert_inbox_recipient(message, needaction_delta, self.user_inbox.partner_id, self.user_inbox)
        self._assert_both_recipient(message, needaction_delta, self.user_both.partner_id, self.user_both)
        self._assert_email_recipient(message, needaction_delta, self.user_portal.partner_id)
        self._assert_email_recipient(message, needaction_delta, self.partner_customer)
        # core renders the email of the dual user exactly as the one of an email user
        self.assertEqual(
            self._mails_to(message, self.user_both.partner_id),
            self._mails_to(message, self.user_email.partner_id),
        )

    def test_message_notify_both_user(self):
        """User notifications (e.g. assignments) reach dual users both ways too."""
        partner = self.user_both.partner_id
        before = partner._get_needaction_count()
        with self.mock_mail_gateway(), self.mock_bus():
            message = self.test_record.with_user(self.user_admin).message_notify(
                body='<p>Woow assignment</p>', partner_ids=partner.ids, subject='Assigned',
            )
        self._assert_both_recipient(message, {partner: partner._get_needaction_count() - before},
                                    partner, self.user_both)

    def test_scheduled_post_both_user(self):
        """Scheduled notifications go through the same core methods when sent."""
        partner = self.user_both.partner_id
        self.test_record.message_subscribe(partner_ids=partner.ids)
        before = partner._get_needaction_count()
        message = self.test_record.with_user(self.user_admin).message_post(
            body='<p>Woow scheduled</p>', message_type='comment', subtype_xmlid='mail.mt_comment',
            scheduled_date=fields.Datetime.now() + timedelta(days=1),
        )
        self.assertFalse(message.notification_ids)
        schedule = self.env['mail.message.schedule'].search([('mail_message_id', '=', message.id)])
        self.assertEqual(len(schedule), 1)
        with self.mock_mail_gateway(), self.mock_bus():
            schedule.force_send()
        self._assert_both_recipient(message, {partner: partner._get_needaction_count() - before},
                                    partner, self.user_both)

    @mute_logger('odoo.addons.mail.models.mail_mail')
    def test_both_user_failed_email_is_tracked_and_resent(self):
        """The delivery of the dual user's email is tracked like for email users:
        a failure is reported on the notification and can be resent."""
        partner = self.user_both.partner_id
        self.test_record.message_subscribe(partner_ids=partner.ids)
        with self.mock_mail_gateway():
            self.connect_mocked.side_effect = Exception('SMTP server down')
            message = self.test_record.with_user(self.user_admin).message_post(
                body='<p>Woow failure</p>', message_type='comment', subtype_xmlid='mail.mt_comment',
            )
        notification = self._notification(message, partner)
        self.assertEqual(notification.notification_type, 'email')
        self.assertEqual(notification.notification_status, 'exception')
        self.assertEqual(notification.failure_type, 'mail_smtp')
        self.assertFalse(notification.is_read, 'the message stays in the Inbox')

        wizard = self.env['mail.resend.message'].with_user(self.user_admin).with_context(
            mail_message_to_resend=message.id,
        ).create({})
        self.assertEqual(wizard.partner_ids.partner_id, partner)
        with self.mock_mail_gateway():
            wizard.resend_mail_action()
        self.assertEqual(notification.notification_status, 'sent')
        self.assertEqual(len(message.notification_ids), 1)
        self.assertSentEmail(self.partner_admin, [partner])
        self.assertFalse(notification.is_read)

    def test_both_user_when_inbox_is_skipped(self):
        """A model may skip inbox notifications (website_forum and website_blog do
        it for comments): the dual user then gets the email, tracked as usual."""
        partner = self.user_both.partner_id
        with patch.object(CoreMailThread, '_notify_thread_by_inbox', lambda *args, **kwargs: None):
            message, needaction_delta = self._post(partner)
        self._assert_email_recipient(message, needaction_delta, partner, self.user_both)

    def test_web_push_like_inbox_users(self):
        """Browser push: comments reach every recipient with a device; other
        notifications (assignments, ...) reach inbox users, and dual users."""
        users = self.user_email | self.user_inbox | self.user_both
        self.env['mail.push.device'].get_web_push_vapid_public_key()  # server keys
        endpoints = {user: f'https://push.example.com/{user.login}' for user in users}
        self.env['mail.push.device'].sudo().create([{
            'endpoint': endpoint,
            'keys': json.dumps({'p256dh': 'test-p256dh', 'auth': 'test-auth'}),
            'partner_id': user.partner_id.id,
        } for user, endpoint in endpoints.items()])

        def pushed(push_mock):
            return {call.kwargs['device']['endpoint'] for call in push_mock.call_args_list}

        with self.mock_mail_gateway(), patch.object(core_mail_thread, 'push_to_end_point') as push_mock:
            self.test_record.with_user(self.user_admin).message_notify(
                body='<p>Woow assignment</p>', partner_ids=users.partner_id.ids, subject='Assigned',
            )
        self.assertEqual(pushed(push_mock), {endpoints[self.user_inbox], endpoints[self.user_both]})

        with self.mock_mail_gateway(), patch.object(core_mail_thread, 'push_to_end_point') as push_mock:
            self.test_record.with_user(self.user_admin).message_post(
                body='<p>Woow comment</p>', message_type='comment', subtype_xmlid='mail.mt_comment',
                partner_ids=users.partner_id.ids,
            )
        self.assertEqual(pushed(push_mock), set(endpoints.values()))
