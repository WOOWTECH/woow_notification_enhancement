# -*- coding: utf-8 -*-
from odoo import api, fields, models, Command


class ResUsers(models.Model):
    """Extend res.users to add 'both' notification type option."""
    _inherit = 'res.users'

    notification_type = fields.Selection(
        selection_add=[('both', 'Handle by both ways')],
        ondelete={'both': 'set default'},
    )

    _sql_constraints = [(
        "notification_type_both_internal_only",
        "CHECK (notification_type != 'both' OR NOT share)",
        "Only internal users can receive notifications in both ways",
    )]

    @api.depends('share', 'groups_id')
    def _compute_notification_type(self):
        """Override to handle 'both' type when user becomes portal.

        When an internal user with 'both' notification type is converted to
        portal user, their notification type must change to 'email' since
        portal users cannot receive inbox notifications.
        """
        super()._compute_notification_type()
        # Convert 'both' to 'email' when user becomes portal
        portal_with_both = self.filtered_domain([
            ('share', '=', True),
            ('notification_type', '=', 'both')
        ])
        if portal_with_both:
            portal_with_both.notification_type = 'email'

    def _inverse_notification_type(self):
        """Override to handle 'both' type group assignment.

        Users with 'both' notification type need to be in the inbox group
        to receive inbox notifications. This method ensures they are added
        to the appropriate group.
        """
        both_users = self.filtered(lambda u: u.notification_type == 'both')
        other_users = self - both_users

        # 'both' users need inbox group for inbox functionality
        if both_users:
            inbox_group = self.env.ref('mail.group_mail_notification_type_inbox')
            both_users.write({"groups_id": [Command.link(inbox_group.id)]})

        # Let parent handle 'inbox' and 'email' users
        if other_users:
            super(ResUsers, other_users)._inverse_notification_type()
