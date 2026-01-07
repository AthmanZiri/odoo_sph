# -*- coding: utf-8 -*-

from odoo import models, fields


class Interest(models.Model):
    """Career interests and sectors that youth are interested in."""
    _name = 'fursa.interest'
    _description = 'FURSA Interest/Sector'
    _order = 'name'

    name = fields.Char(
        string='Interest/Sector Name',
        required=True,
        translate=True,
        index=True
    )
    
    description = fields.Text(
        string='Description',
        translate=True
    )
    
    parent_id = fields.Many2one(
        'fursa.interest',
        string='Parent Interest',
        ondelete='cascade',
        help='For creating hierarchical interest categories'
    )
    
    child_ids = fields.One2many(
        'fursa.interest',
        'parent_id',
        string='Sub-Interests'
    )
    
    active = fields.Boolean(
        string='Active',
        default=True
    )
    
    # Statistics
    mentee_count = fields.Integer(
        string='Youth Count',
        compute='_compute_mentee_count',
        help='Number of youth interested in this sector'
    )

    _sql_constraints = [
        ('name_unique', 'UNIQUE(name)', 'Interest name must be unique!')
    ]

    def _compute_mentee_count(self):
        """Count how many youth have this interest."""
        for record in self:
            record.mentee_count = self.env['fursa.mentee.profile'].search_count([
                ('interest_ids', 'in', record.id)
            ])

    def name_get(self):
        """Display full path for hierarchical interests."""
        result = []
        for record in self:
            if record.parent_id:
                name = f"{record.parent_id.name} / {record.name}"
            else:
                name = record.name
            result.append((record.id, name))
        return result
