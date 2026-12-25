# -*- coding: utf-8 -*-
{
    'name': 'Notification Enhancement - Both Ways',
    'version': '18.0.1.1.1',
    'category': 'Productivity/Discuss',
    'summary': 'Add "Handle by both ways" notification option',
    'description': """
Notification Enhancement - Both Ways
=====================================

This module adds a new notification preference "Handle by both ways" that
delivers messages to users via both email AND Odoo inbox simultaneously.

Features:
---------
* New notification option: "Handle by both ways"
* Users receive notifications in both their email and Odoo inbox
* Only available for internal users (not portal users)
* Seamlessly integrates with existing notification system: the dual users are
  handed to Odoo's own inbox and email notification methods (no copy of core
  code), so Odoo fixes in those methods apply as they are released
* One notification per message and user: it stays unread in the Inbox and
  tracks the email delivery (sent, failed, bounced, resend) like Odoo does for
  email users
* Browser push notifications like Inbox users
* Uninstallation sets the users back to "Handle by Emails"

Usage:
------
1. Go to User Preferences
2. Select "Handle by both ways" under Notification section
3. Now you will receive notifications in both email and Odoo inbox
    """,
    'author': 'WOOWTECH',
    'website': 'https://github.com/WOOWTECH/woow_notification_enhancement',
    'depends': ['mail'],
    'data': [
        'views/res_users_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'woow_notification_enhancement/static/src/**/*',
        ],
    },
    'uninstall_hook': 'uninstall_hook',
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
