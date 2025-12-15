# -*- coding: utf-8 -*-
from odoo.addons.mail.tests.common import MailCommon
from odoo.tests import tagged


@tagged('-at_install', 'post_install', 'woow_notification')
class TestBothNotificationDelivery(MailCommon):
    """Test cases for 'both' notification delivery."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Create test user with 'both' notification type
        cls.both_user = cls.env['res.users'].create({
            'name': 'Both User',
            'login': 'both_user',
            'email': 'both_user@example.com',
            'notification_type': 'both',
        })
        # Create test user with 'email' notification type
        cls.email_user = cls.env['res.users'].create({
            'name': 'Email User',
            'login': 'email_user',
            'email': 'email_user@example.com',
            'notification_type': 'email',
        })
        # Create test user with 'inbox' notification type
        cls.inbox_user = cls.env['res.users'].create({
            'name': 'Inbox User',
            'login': 'inbox_user',
            'email': 'inbox_user@example.com',
            'notification_type': 'inbox',
        })
        # Create test partner for messaging
        cls.test_partner = cls.env['res.partner'].create({
            'name': 'Test Partner',
        })

    def test_01_both_user_receives_inbox_notification(self):
        """Test that 'both' users receive inbox notifications."""
        # Subscribe both_user to test_partner
        self.test_partner.message_subscribe(
            partner_ids=[self.both_user.partner_id.id]
        )

        # Post a message
        with self.mock_mail_gateway():
            message = self.test_partner.message_post(
                body='Test message for both user inbox',
                message_type='comment',
                subtype_xmlid='mail.mt_comment',
            )

        # Check inbox notification exists
        notif = self.env['mail.notification'].search([
            ('mail_message_id', '=', message.id),
            ('res_partner_id', '=', self.both_user.partner_id.id),
        ])
        self.assertTrue(notif, "Notification should exist for 'both' user")
        self.assertEqual(notif.notification_type, 'inbox',
                        "Notification type should be 'inbox' for 'both' user")

    def test_02_both_user_mail_is_created(self):
        """Test that mail.mail is created for 'both' users."""
        # Subscribe both_user to test_partner
        self.test_partner.message_subscribe(
            partner_ids=[self.both_user.partner_id.id]
        )

        # Post a message
        with self.mock_mail_gateway():
            message = self.test_partner.message_post(
                body='Test message for both user email',
                message_type='comment',
                subtype_xmlid='mail.mt_comment',
            )

        # Check mail.mail was created
        mail = self.env['mail.mail'].search([
            ('mail_message_id', '=', message.id),
        ])
        self.assertTrue(mail, "mail.mail should be created for 'both' user")

        # Check notification has mail_mail_id linked
        notif = self.env['mail.notification'].search([
            ('mail_message_id', '=', message.id),
            ('res_partner_id', '=', self.both_user.partner_id.id),
        ])
        self.assertTrue(notif.mail_mail_id,
                       "Notification should have mail_mail_id linked")

    def test_03_no_duplicate_notifications(self):
        """Test that only one notification record exists per message/partner."""
        # Subscribe both_user to test_partner
        self.test_partner.message_subscribe(
            partner_ids=[self.both_user.partner_id.id]
        )

        # Post a message
        with self.mock_mail_gateway():
            message = self.test_partner.message_post(
                body='Test no duplicates',
                message_type='comment',
                subtype_xmlid='mail.mt_comment',
            )

        # Check only ONE notification exists
        notifs = self.env['mail.notification'].search([
            ('mail_message_id', '=', message.id),
            ('res_partner_id', '=', self.both_user.partner_id.id),
        ])
        self.assertEqual(len(notifs), 1,
                        "Should have exactly one notification record for 'both' user")

    def test_04_email_user_only_gets_email_notification(self):
        """Test that 'email' users only get email notification."""
        # Subscribe email_user to test_partner
        self.test_partner.message_subscribe(
            partner_ids=[self.email_user.partner_id.id]
        )

        # Post a message
        with self.mock_mail_gateway():
            message = self.test_partner.message_post(
                body='Test email user',
                message_type='comment',
                subtype_xmlid='mail.mt_comment',
            )

        # Check notification type is 'email'
        notif = self.env['mail.notification'].search([
            ('mail_message_id', '=', message.id),
            ('res_partner_id', '=', self.email_user.partner_id.id),
        ])
        self.assertEqual(notif.notification_type, 'email',
                        "Email user should have 'email' notification type")

    def test_05_inbox_user_only_gets_inbox_notification(self):
        """Test that 'inbox' users only get inbox notification."""
        # Subscribe inbox_user to test_partner
        self.test_partner.message_subscribe(
            partner_ids=[self.inbox_user.partner_id.id]
        )

        # Post a message
        with self.mock_mail_gateway():
            message = self.test_partner.message_post(
                body='Test inbox user',
                message_type='comment',
                subtype_xmlid='mail.mt_comment',
            )

        # Check notification type is 'inbox'
        notif = self.env['mail.notification'].search([
            ('mail_message_id', '=', message.id),
            ('res_partner_id', '=', self.inbox_user.partner_id.id),
        ])
        self.assertEqual(notif.notification_type, 'inbox',
                        "Inbox user should have 'inbox' notification type")

    def test_06_mixed_notification_types(self):
        """Test mixed notification types in same message."""
        # Subscribe all users to test_partner
        self.test_partner.message_subscribe(
            partner_ids=[
                self.both_user.partner_id.id,
                self.email_user.partner_id.id,
                self.inbox_user.partner_id.id,
            ]
        )

        # Post a message
        with self.mock_mail_gateway():
            message = self.test_partner.message_post(
                body='Test mixed types',
                message_type='comment',
                subtype_xmlid='mail.mt_comment',
            )

        # Check each user has correct notification
        both_notif = self.env['mail.notification'].search([
            ('mail_message_id', '=', message.id),
            ('res_partner_id', '=', self.both_user.partner_id.id),
        ])
        email_notif = self.env['mail.notification'].search([
            ('mail_message_id', '=', message.id),
            ('res_partner_id', '=', self.email_user.partner_id.id),
        ])
        inbox_notif = self.env['mail.notification'].search([
            ('mail_message_id', '=', message.id),
            ('res_partner_id', '=', self.inbox_user.partner_id.id),
        ])

        # Verify counts
        self.assertEqual(len(both_notif), 1, "Both user should have 1 notification")
        self.assertEqual(len(email_notif), 1, "Email user should have 1 notification")
        self.assertEqual(len(inbox_notif), 1, "Inbox user should have 1 notification")

        # Verify types
        self.assertEqual(both_notif.notification_type, 'inbox',
                        "Both user notification type should be 'inbox'")
        self.assertEqual(email_notif.notification_type, 'email',
                        "Email user notification type should be 'email'")
        self.assertEqual(inbox_notif.notification_type, 'inbox',
                        "Inbox user notification type should be 'inbox'")

        # Verify both_user has mail linked
        self.assertTrue(both_notif.mail_mail_id,
                       "Both user should have mail_mail_id linked")
