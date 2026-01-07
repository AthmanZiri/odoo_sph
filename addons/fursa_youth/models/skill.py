# -*- coding: utf-8 -*-

from odoo import models, fields


class Skill(models.Model):
    """Skills that youth can possess or acquire."""
    _name = 'fursa.skill'
    _description = 'FURSA Skill'
    _order = 'category, name'

    name = fields.Char(
        string='Skill Name',
        required=True,
        translate=True,
        index=True
    )
    
    category = fields.Selection([
        ('technical', 'Technical Skills'),
        ('soft', 'Soft Skills'),
        ('language', 'Language Skills'),
        ('digital', 'Digital Literacy'),
        ('vocational', 'Vocational Skills'),
    ], string='Category', required=True, default='technical')
    
    description = fields.Text(
        string='Description',
        translate=True
    )
    
    level_required = fields.Selection([
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
        ('expert', 'Expert'),
    ], string='Typical Level')
    
    active = fields.Boolean(
        string='Active',
        default=True
    )
    
    # Statistics
    mentee_count = fields.Integer(
        string='Youth Count',
        compute='_compute_mentee_count',
        help='Number of youth with this skill'
    )

    _sql_constraints = [
        ('name_unique', 'UNIQUE(name)', 'Skill name must be unique!')
    ]

    def _compute_mentee_count(self):
        """Count how many youth have this skill."""
        for record in self:
            record.mentee_count = self.env['fursa.mentee.profile'].search_count([
                ('skill_ids', 'in', record.id)
            ])
