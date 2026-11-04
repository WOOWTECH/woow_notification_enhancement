# -*- coding: utf-8 -*-
# Copyright 2026 WOOWTECH. License LGPL-3 (see LICENSE at the repository root).
from .models.res_users import NOTIFICATION_TYPE_BOTH


def uninstall_hook(env):
    """Set dual users back to 'email' while the module is still loaded.

    The write goes through the ORM, so the inverse of ``notification_type``
    also takes them out of the inbox notification group; left in it, they
    would become 'inbox' users on their next change of groups.

    Odoo's ``ondelete='set default'`` on the selection value normally does the
    same write later in the uninstallation; when that write fails, Odoo falls
    back to an SQL update that skips the inverse. The hook does not depend on
    it.
    """
    env['res.users'].with_context(active_test=False).search([
        ('notification_type', '=', NOTIFICATION_TYPE_BOTH),
    ]).write({'notification_type': 'email'})
