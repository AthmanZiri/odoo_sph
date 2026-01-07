# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import date


class MenteeProfile(models.Model):
    """
    Youth/Mentee Profile Model
    Extends res.partner to manage youth profiles in the FURSA system.
    """
    _name = 'fursa.mentee.profile'
    _description = 'FURSA Youth/Mentee Profile'
    _inherit = ['mail.thread', 'mail.activity.mixin', 'fursa.geo.mixin']
    _inherits = {'res.partner': 'partner_id'}
    _order = 'create_date desc'

    # FR-1.1: Unique Identification
    partner_id = fields.Many2one(
        'res.partner',
        string='Related Partner',
        required=True,
        ondelete='cascade',
        help='Linked contact record'
    )
    
    fursa_id = fields.Char(
        string='FURSA ID',
        readonly=True,
        copy=False,
        index=True,
        default=lambda self: self.env['ir.sequence'].next_by_code('fursa.mentee'),
        help='Unique FURSA identification number'
    )

    # FR-1.3: Profile Details
    bio = fields.Html(
        string='Biography',
        tracking=True,
        help='Personal biography and background'
    )
    
    occupation_profile = fields.Selection([
        ('student', 'Student'),
        ('unemployed', 'Unemployed'),
        ('employed_part_time', 'Employed (Part-Time)'),
        ('employed_full_time', 'Employed (Full-Time)'),
        ('self_employed', 'Self-Employed'),
        ('entrepreneur', 'Entrepreneur'),
        ('freelancer', 'Freelancer'),
    ], string='Occupation Status', tracking=True)
    
    date_of_birth = fields.Date(
        string='Date of Birth',
        tracking=True
    )
    
    age = fields.Integer(
        string='Age',
        compute='_compute_age',
        store=True
    )
    
    gender = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
        ('prefer_not_to_say', 'Prefer Not to Say'),
    ], string='Gender', tracking=True)
    
    education_level = fields.Selection([
        ('primary', 'Primary'),
        ('secondary', 'Secondary/High School'),
        ('certificate', 'Certificate'),
        ('diploma', 'Diploma'),
        ('undergraduate', 'Undergraduate'),
        ('bachelors', 'Bachelor\'s Degree'),
        ('masters', 'Master\'s Degree'),
        ('phd', 'PhD'),
    ], string='Highest Education Level', tracking=True)
    
    institution_name = fields.Char(
        string='Institution Name',
        help='Current or most recent educational institution'
    )
    
    field_of_study = fields.Char(
        string='Field of Study/Major'
    )
    
    # Work History
    work_history = fields.Html(
        string='Work History',
        help='Previous work experience'
    )
    
    # Document Upload
    cv_attachment_id = fields.Many2one(
        'ir.attachment',
        string='CV/Resume',
        help='Upload your CV or resume'
    )
    
    # FR-1.3: Profile Completion
    profile_completion = fields.Float(
        string='Profile Completion (%)',
        compute='_compute_profile_completion',
        store=True,
        help='Percentage of profile completion'
    )
    
    profile_badge = fields.Selection([
        ('none', 'No Badge'),
        ('bronze', 'Bronze (25-49%)'),
        ('silver', 'Silver (50-74%)'),
        ('gold', 'Gold (75-100%)'),
    ], string='Profile Badge', compute='_compute_profile_badge', store=True)

    # FR-1.4: Skills & Interests
    skill_ids = fields.Many2many(
        'fursa.skill',
        'fursa_mentee_skill_rel',
        'mentee_id',
        'skill_id',
        string='Skills'
    )
    
    interest_ids = fields.Many2many(
        'fursa.interest',
        'fursa_mentee_interest_rel',
        'mentee_id',
        'interest_id',
        string='Interests'
    )
    
    skill_assessment_id = fields.Many2one(
        'survey.user_input',
        string='Skills Assessment',
        help='Link to completed skills assessment survey'
    )
    
    interest_assessment_id = fields.Many2one(
        'survey.user_input',
        string='Interest Assessment',
        help='Link to completed interest assessment survey'
    )

    # FR-1.6: Privacy Controls
    data_sharing_consent = fields.Boolean(
        string='Data Sharing Consent',
        default=False,
        help='Consent to share data with partners and employers'
    )
    
    profile_visibility = fields.Selection([
        ('public', 'Public'),
        ('partners', 'Partners Only'),
        ('private', 'Private'),
    ], string='Profile Visibility', default='partners',
       help='Control who can view your profile')
    
    # Registration metadata
    registration_source = fields.Selection([
        ('web', 'Web Registration'),
        ('linkedin', 'LinkedIn'),
        ('facebook', 'Facebook'),
        ('google', 'Google'),
        ('manual', 'Manual Entry'),
        ('import', 'Data Import'),
    ], string='Registration Source', default='web', readonly=True)
    
    email_verified = fields.Boolean(
        string='Email Verified',
        default=False
    )
    
    phone_verified = fields.Boolean(
        string='Phone Verified',
        default=False
    )
    
    # Status
    active = fields.Boolean(
        string='Active',
        default=True
    )
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('suspended', 'Suspended'),
        ('archived', 'Archived'),
    ], string='Status', default='draft', tracking=True)

    @api.depends('date_of_birth')
    def _compute_age(self):
        """Calculate age from date of birth."""
        today = date.today()
        for record in self:
            if record.date_of_birth:
                record.age = today.year - record.date_of_birth.year - (
                    (today.month, today.day) < (record.date_of_birth.month, record.date_of_birth.day)
                )
            else:
                record.age = 0

    @api.depends(
        'bio', 'occupation_profile', 'date_of_birth', 'gender', 'education_level',
        'skill_ids', 'interest_ids', 'cv_attachment_id', 'latitude', 'longitude',
        'work_history', 'field_of_study'
    )
    def _compute_profile_completion(self):
        """
        Calculate profile completion percentage based on filled fields.
        Weighted scoring system:
        - Basic info (30%): bio, occupation, DOB, gender, education
        - Skills & Interests (40%): skills (20%), interests (20%)
        - Documents & Location (20%): CV (10%), location (10%)
        - Additional info (10%): work history, field of study
        """
        for record in self:
            score = 0.0
            
            # Basic info (30 points total, 6 points each)
            if record.bio:
                score += 6
            if record.occupation_profile:
                score += 6
            if record.date_of_birth:
                score += 6
            if record.gender:
                score += 6
            if record.education_level:
                score += 6
            
            # Skills & Interests (40 points total)
            if record.skill_ids:
                score += 20
            if record.interest_ids:
                score += 20
            
            # Documents & Location (20 points total)
            if record.cv_attachment_id:
                score += 10
            if record.latitude and record.longitude:
                score += 10
            
            # Additional info (10 points total)
            if record.work_history:
                score += 5
            if record.field_of_study:
                score += 5
            
            record.profile_completion = score

    @api.depends('profile_completion')
    def _compute_profile_badge(self):
        """Assign badge based on profile completion."""
        for record in self:
            if record.profile_completion < 25:
                record.profile_badge = 'none'
            elif record.profile_completion < 50:
                record.profile_badge = 'bronze'
            elif record.profile_completion < 75:
                record.profile_badge = 'silver'
            else:
                record.profile_badge = 'gold'

    @api.constrains('email')
    def _check_email_unique(self):
        """Ensure email is unique across mentee profiles."""
        for record in self:
            if record.email:
                existing = self.search([
                    ('email', '=', record.email),
                    ('id', '!=', record.id)
                ], limit=1)
                if existing:
                    raise ValidationError(
                        _('A youth profile with email %s already exists (FURSA ID: %s)') % 
                        (record.email, existing.fursa_id)
                    )

    @api.model
    def create(self, vals):
        """Override create to set partner flags."""
        # Ensure partner is created with portal user group
        if 'partner_id' not in vals:
            partner_vals = {
                'name': vals.get('name', 'New Youth'),
                'email': vals.get('email'),
                'phone': vals.get('phone'),
                'is_company': False,
            }
            partner = self.env['res.partner'].create(partner_vals)
            vals['partner_id'] = partner.id
        
        record = super(MenteeProfile, self).create(vals)
        
        # Auto-activate if profile is sufficiently complete
        if record.profile_completion >= 50:
            record.state = 'active'
        
        return record

    def action_send_verification_email(self):
        """Send email verification link to youth."""
        self.ensure_one()
        # TODO: Implement email verification logic
        return True

    def action_send_completion_reminder(self):
        """Send reminder to complete profile."""
        self.ensure_one()
        # TODO: Implement reminder email logic
        return True

    def action_export_my_data(self):
        """Export user data for GDPR compliance."""
        self.ensure_one()
        # TODO: Implement data export logic
        return True
