# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from difflib import SequenceMatcher


class DuplicateDetectionWizard(models.TransientModel):
    """
    Wizard to detect and merge duplicate youth profiles.
    Uses fuzzy matching on name, email, and phone.
    """
    _name = 'fursa.duplicate.detection.wizard'
    _description = 'Duplicate Detection Wizard'

    threshold = fields.Float(
        string='Similarity Threshold (%)',
        default=80.0,
        help='Minimum similarity percentage to flag as duplicate (0-100)'
    )
    
    duplicate_line_ids = fields.One2many(
        'fursa.duplicate.line',
        'wizard_id',
        string='Potential Duplicates'
    )
    
    state = fields.Selection([
        ('search', 'Search'),
        ('results', 'Results'),
    ], default='search')

    def action_search_duplicates(self):
        """Search for potential duplicate profiles."""
        self.ensure_one()
        
        # Clear previous results
        self.duplicate_line_ids.unlink()
        
        mentees = self.env['fursa.mentee.profile'].search([('active', '=', True)])
        duplicates = []
        processed = set()
        
        for i, mentee1 in enumerate(mentees):
            if mentee1.id in processed:
                continue
            
            for mentee2 in mentees[i+1:]:
                if mentee2.id in processed:
                    continue
                
                similarity = self._calculate_similarity(mentee1, mentee2)
                
                if similarity >= self.threshold:
                    duplicates.append({
                        'wizard_id': self.id,
                        'mentee1_id': mentee1.id,
                        'mentee2_id': mentee2.id,
                        'similarity_score': similarity,
                    })
                    processed.add(mentee2.id)
        
        # Create duplicate lines
        self.env['fursa.duplicate.line'].create(duplicates)
        
        self.state = 'results'
        
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'fursa.duplicate.detection.wizard',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }

    def _calculate_similarity(self, mentee1, mentee2):
        """
        Calculate similarity score between two mentee profiles.
        Returns percentage (0-100).
        """
        scores = []
        
        # Name similarity (weight: 40%)
        if mentee1.name and mentee2.name:
            name_sim = SequenceMatcher(None, mentee1.name.lower(), mentee2.name.lower()).ratio()
            scores.append(name_sim * 40)
        
        # Email exact match (weight: 30%)
        if mentee1.email and mentee2.email:
            if mentee1.email.lower() == mentee2.email.lower():
                scores.append(30)
        
        # Phone exact match (weight: 30%)
        if mentee1.phone and mentee2.phone:
            # Remove spaces and special characters
            phone1 = ''.join(filter(str.isdigit, mentee1.phone))
            phone2 = ''.join(filter(str.isdigit, mentee2.phone))
            if phone1 == phone2:
                scores.append(30)
        
        return sum(scores) if scores else 0


class DuplicateLine(models.TransientModel):
    """Line item for duplicate detection results."""
    _name = 'fursa.duplicate.line'
    _description = 'Duplicate Detection Line'

    wizard_id = fields.Many2one(
        'fursa.duplicate.detection.wizard',
        string='Wizard',
        required=True,
        ondelete='cascade'
    )
    
    mentee1_id = fields.Many2one(
        'fursa.mentee.profile',
        string='Profile 1',
        required=True
    )
    
    mentee2_id = fields.Many2one(
        'fursa.mentee.profile',
        string='Profile 2',
        required=True
    )
    
    similarity_score = fields.Float(
        string='Similarity (%)',
        digits=(5, 2)
    )
    
    action = fields.Selection([
        ('keep_both', 'Keep Both'),
        ('merge', 'Merge'),
    ], string='Action', default='keep_both')
    
    primary_id = fields.Many2one(
        'fursa.mentee.profile',
        string='Keep as Primary',
        help='Select which profile to keep when merging'
    )

    def action_merge_profiles(self):
        """Merge two profiles, keeping the primary."""
        self.ensure_one()
        
        if not self.primary_id:
            return
        
        secondary = self.mentee2_id if self.primary_id == self.mentee1_id else self.mentee1_id
        
        # Merge data from secondary to primary
        # Update related records to point to primary
        
        # Archive secondary profile
        secondary.write({
            'active': False,
            'state': 'archived',
        })
        
        return True
