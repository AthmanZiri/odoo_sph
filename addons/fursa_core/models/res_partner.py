# -*- coding: utf-8 -*-

from odoo import models, fields


class ResPartner(models.Model):
    """Extend res.partner to add FURSA-specific fields."""
    _inherit = 'res.partner'

    is_mentor = fields.Boolean(
        string='Is Mentor',
        default=False,
        help='Check if this partner is a mentor in the FURSA system'
    )
    
    is_service_provider = fields.Boolean(
        string='Is Service Provider',
        default=False,
        help='Check if this partner is a service provider'
    )
    
    is_youth_hub = fields.Boolean(
        string='Is Youth Hub',
        default=False,
        help='Check if this partner is a youth hub location'
    )
