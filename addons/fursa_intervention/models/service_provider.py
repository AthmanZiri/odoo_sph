# -*- coding: utf-8 -*-

from odoo import models, fields, api

class ServiceProvider(models.Model):
    _name = 'fursa.service.provider'
    _inherit = ['mail.thread', 'mail.activity.mixin', 'fursa.geo.mixin']
    _inherits = {'res.partner': 'partner_id'}
    _description = 'Service Provider'
    
    partner_id = fields.Many2one('res.partner', required=True, ondelete='cascade')
    
    provider_type = fields.Selection([
        ('training', 'Training Provider'),
        ('service', 'Service Provider'),
        ('employer', 'Employer'),
        ('ngo', 'NGO/CBO')
    ], string='Provider Type', required=True, tracking=True)
    
    verification_status = fields.Selection([
        ('pending', 'Pending Verification'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected')
    ], string='Status', default='pending', tracking=True)
    
    # Link to CRM for pipeline management
    lead_id = fields.Many2one('crm.lead', string='Related Lead')


    
    program_count = fields.Integer(compute='_compute_program_count', string="Programs")
    
    def _compute_program_count(self):
        for record in self:
            record.program_count = 0  # Placeholder for now
            
    def action_view_programs(self):
        """ Place holder for the smart button action """
        return {}

    def action_verify(self):
        self.write({'verification_status': 'verified'})
        
    def action_reject(self):
        self.write({'verification_status': 'rejected'})
        
    def action_reset(self):
        self.write({'verification_status': 'pending'})
