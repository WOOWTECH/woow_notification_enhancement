# -*- coding: utf-8 -*-
# Copyright 2025-2026 WOOWTECH. License LGPL-3 (see LICENSE at the repository root).
from odoo import api, fields, models, Command

# res.users.notification_type value added by this module: Inbox and Email
NOTIFICATION_TYPE_BOTH = 'both'


class ResUsers(models.Model):
    """Extend res.users to add 'both' notification type option."""
    _inherit = 'res.users'

    notification_type = fields.Selection(
        selection_add=[(NOTIFICATION_TYPE_BOTH, 'Handle by both ways')],
        ondelete={NOTIFICATION_TYPE_BOTH: 'set default'},
    )

    _sql_constraints = [(
        "notification_type_both_internal_only",
        "CHECK (notification_type != 'both' OR NOT share)",
        "Only internal users can receive notifications in both ways",
    )]

    @api.depends('share', 'groups_id')
    def _compute_notification_type(self):
        """Keep the dual preference of internal users.

        Core derives 'inbox' from membership of the inbox notification group,
        which dual users also belong to: left to core, any change of groups
        (or the user creation itself) would silently turn 'both' into 'inbox'.
        Share users cannot be dual (SQL constraint) and fall back to 'email',
        as core does for 'inbox'.
        """
        internal_dual_users = self.filtered(
            lambda user: user.notification_type == NOTIFICATION_TYPE_BOTH and not user.share
        )
        super(ResUsers, self - internal_dual_users)._compute_notification_type()
        self.filtered_domain([
            ('share', '=', True), ('notification_type', '=', NOTIFICATION_TYPE_BOTH),
        ]).notification_type = 'email'

    def _inverse_notification_type(self):
        """Put dual users in the inbox notification group, like inbox users.

        Core's inverse would remove that group from them (they are not
        'inbox' users), so it only handles the other users.
        """
        dual_users = self.filtered(lambda u: u.notification_type == NOTIFICATION_TYPE_BOTH)
        if dual_users:
            inbox_group = self.env.ref('mail.group_mail_notification_type_inbox')
            dual_users.write({"groups_id": [Command.link(inbox_group.id)]})
        if other_users := self - dual_users:
            super(ResUsers, other_users)._inverse_notification_type()
