# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError


class GDPRRequest(models.Model):
    """
    GDPR Data Deletion Request Model
    Handles "Right to be Forgotten" requests from youth.
    """
    _name = 'fursa.gdpr.request'
    _description = 'GDPR Data Deletion Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'

    name = fields.Char(
        string='Request Reference',
        readonly=True,
        copy=False,
        default=lambda self: _('New')
    )
    
    mentee_id = fields.Many2one(
        'fursa.mentee.profile',
        string='Youth Profile',
        required=True,
        ondelete='cascade'
    )
    
    request_date = fields.Datetime(
        string='Request Date',
        default=fields.Datetime.now,
        readonly=True
    )
    
    reason = fields.Text(
        string='Reason for Deletion',
        help='Optional reason for requesting data deletion'
    )
    
    state = fields.Selection([
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('rejected', 'Rejected'),
    ], string='Status', default='pending', tracking=True)
    
    processed_by_id = fields.Many2one(
        'res.users',
        string='Processed By',
        readonly=True
    )
    
    processed_date = fields.Datetime(
        string='Processed Date',
        readonly=True
    )
    
    rejection_reason = fields.Text(
        string='Rejection Reason'
    )

    @api.model
    def create(self, vals):
        """Generate sequence for request reference."""
        if vals.get('name', _('New')) == _('New'):
            vals['name'] = self.env['ir.sequence'].next_by_code('fursa.gdpr.request') or _('New')
        return super(GDPRRequest, self).create(vals)

    def action_approve(self):
        """Approve the deletion request."""
        self.ensure_one()
        if self.state != 'pending':
            raise UserError(_('Only pending requests can be approved.'))
        
        self.write({
            'state': 'approved',
            'processed_by_id': self.env.user.id,
        })

    def action_reject(self):
        """Reject the deletion request."""
        self.ensure_one()
        if self.state != 'pending':
            raise UserError(_('Only pending requests can be rejected.'))
        
        if not self.rejection_reason:
            raise UserError(_('Please provide a rejection reason.'))
        
        self.write({
            'state': 'rejected',
            'processed_by_id': self.env.user.id,
            'processed_date': fields.Datetime.now(),
        })

    def action_process_deletion(self):
        """
        Process the approved deletion request.
        Anonymizes personal data instead of hard delete to maintain referential integrity.
        """
        self.ensure_one()
        if self.state != 'approved':
            raise UserError(_('Only approved requests can be processed.'))
        
        self.write({'state': 'processing'})
        
        mentee = self.mentee_id
        anonymized_name = f"DELETED_USER_{mentee.id}"
        
        # Anonymize personal data
        mentee.write({
            'name': anonymized_name,
            'email': f"{anonymized_name}@deleted.local",
            'phone': False,
            'mobile': False,
            'bio': False,
            'work_history': False,
            'date_of_birth': False,
            'latitude': False,
            'longitude': False,
            'cv_attachment_id': False,
            'active': False,
            'state': 'archived',
        })
        
        # Archive related partner
        if mentee.partner_id:
            mentee.partner_id.write({
                'active': False,
                'name': anonymized_name,
            })
        
        # Delete attachments
        attachments = self.env['ir.attachment'].search([
            ('res_model', '=', 'fursa.mentee.profile'),
            ('res_id', '=', mentee.id)
        ])
        attachments.unlink()
        
        self.write({
            'state': 'completed',
            'processed_date': fields.Datetime.now(),
        })
        
        return True
