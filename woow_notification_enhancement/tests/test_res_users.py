# -*- coding: utf-8 -*-
from odoo.addons.mail.tests.common import MailCommon
from odoo.tests import tagged
from odoo.exceptions import ValidationError
from psycopg2 import IntegrityError
from odoo.tools import mute_logger


@tagged('-at_install', 'post_install', 'woow_notification')
class TestBothNotificationType(MailCommon):
    """Test cases for 'both' notification type in res.users."""

    def test_01_both_option_available(self):
        """Test that 'both' option exists in notification_type selection."""
        field = self.env['res.users']._fields['notification_type']
        selection = dict(field.selection)
        self.assertIn('both', selection,
                      "notification_type should have 'both' option")
        self.assertEqual(selection['both'], 'Handle by both ways',
                        "'both' option should have correct label")

    def test_02_internal_user_can_use_both(self):
        """Test that internal users can select 'both' notification type."""
        user = self.env['res.users'].create({
            'name': 'Test Both User',
            'login': 'test_both_user',
            'email': 'test_both@example.com',
            'notification_type': 'both',
        })
        self.assertEqual(user.notification_type, 'both',
                        "Internal user should be able to use 'both' notification type")

    @mute_logger('odoo.sql_db')
    def test_03_portal_user_cannot_use_both(self):
        """Test that portal users cannot use 'both' notification type."""
        portal_group = self.env.ref('base.group_portal')
        with self.assertRaises(IntegrityError):
            self.env.cr.execute("SAVEPOINT test_portal_constraint")
            try:
                self.env['res.users'].create({
                    'name': 'Test Portal Both',
                    'login': 'test_portal_both',
                    'email': 'test_portal_both@example.com',
                    'notification_type': 'both',
                    'groups_id': [(6, 0, [portal_group.id])],
                })
            finally:
                self.env.cr.execute("ROLLBACK TO SAVEPOINT test_portal_constraint")

    def test_04_both_user_has_inbox_group(self):
        """Test that 'both' users are added to inbox notification group."""
        user = self.env['res.users'].create({
            'name': 'Test Both Group',
            'login': 'test_both_group',
            'email': 'test_both_group@example.com',
            'notification_type': 'both',
        })
        inbox_group = self.env.ref('mail.group_mail_notification_type_inbox')
        self.assertIn(inbox_group, user.groups_id,
                     "'both' user should be in inbox notification group")

    def test_05_both_to_email_on_portal_conversion(self):
        """Test that 'both' converts to 'email' when user becomes portal."""
        user = self.env['res.users'].create({
            'name': 'Test Convert User',
            'login': 'test_convert',
            'email': 'test_convert@example.com',
            'notification_type': 'both',
        })
        self.assertEqual(user.notification_type, 'both')

        # Convert to portal
        portal_group = self.env.ref('base.group_portal')
        user_group = self.env.ref('base.group_user')

        # Remove internal group, add portal group
        user.write({
            'groups_id': [
                (3, user_group.id),  # Remove
                (4, portal_group.id),  # Add
            ]
        })

        # Notification type should convert to 'email'
        self.assertEqual(user.notification_type, 'email',
                        "'both' should convert to 'email' when user becomes portal")

    def test_06_default_is_email(self):
        """Test that default notification_type is 'email'."""
        user = self.env['res.users'].create({
            'name': 'Test Default',
            'login': 'test_default',
            'email': 'test_default@example.com',
        })
        self.assertEqual(user.notification_type, 'email',
                        "Default notification_type should be 'email'")

    def test_07_change_notification_type(self):
        """Test changing notification_type between options."""
        user = self.env['res.users'].create({
            'name': 'Test Change',
            'login': 'test_change',
            'email': 'test_change@example.com',
            'notification_type': 'email',
        })

        # Change to inbox
        user.notification_type = 'inbox'
        self.assertEqual(user.notification_type, 'inbox')

        # Change to both
        user.notification_type = 'both'
        self.assertEqual(user.notification_type, 'both')

        # Change back to email
        user.notification_type = 'email'
        self.assertEqual(user.notification_type, 'email')
