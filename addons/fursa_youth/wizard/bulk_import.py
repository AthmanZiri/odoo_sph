# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError
import base64
import csv
import io


class BulkImportWizard(models.TransientModel):
    """
    Wizard to bulk import youth profiles from CSV/XLSX files.
    """
    _name = 'fursa.bulk.import.wizard'
    _description = 'Bulk Import Wizard'

    file = fields.Binary(
        string='Import File',
        required=True,
        help='Upload CSV or XLSX file with youth profiles'
    )
    
    filename = fields.Char(
        string='Filename'
    )
    
    skip_duplicates = fields.Boolean(
        string='Skip Duplicates',
        default=True,
        help='Skip records with duplicate email addresses'
    )
    
    update_existing = fields.Boolean(
        string='Update Existing',
        default=False,
        help='Update existing records if email matches'
    )
    
    state = fields.Selection([
        ('upload', 'Upload'),
        ('preview', 'Preview'),
        ('done', 'Done'),
    ], default='upload')
    
    preview_line_ids = fields.One2many(
        'fursa.bulk.import.line',
        'wizard_id',
        string='Preview Lines'
    )
    
    total_records = fields.Integer(
        string='Total Records',
        readonly=True
    )
    
    imported_count = fields.Integer(
        string='Imported',
        readonly=True
    )
    
    updated_count = fields.Integer(
        string='Updated',
        readonly=True
    )
    
    skipped_count = fields.Integer(
        string='Skipped',
        readonly=True
    )
    
    error_count = fields.Integer(
        string='Errors',
        readonly=True
    )
    
    log_message = fields.Text(
        string='Import Log',
        readonly=True
    )

    def action_preview(self):
        """Preview the import file."""
        self.ensure_one()
        
        if not self.file:
            raise UserError(_('Please upload a file.'))
        
        # Decode file
        file_data = base64.b64decode(self.file)
        
        # Parse CSV
        try:
            csv_data = io.StringIO(file_data.decode('utf-8'))
            reader = csv.DictReader(csv_data)
            
            # Clear previous preview
            self.preview_line_ids.unlink()
            
            lines = []
            for idx, row in enumerate(reader):
                if idx >= 10:  # Preview first 10 rows only
                    break
                
                lines.append({
                    'wizard_id': self.id,
                    'name': row.get('name', ''),
                    'email': row.get('email', ''),
                    'phone': row.get('phone', ''),
                    'gender': row.get('gender', ''),
                    'occupation_profile': row.get('occupation_profile', ''),
                })
            
            self.env['fursa.bulk.import.line'].create(lines)
            self.state = 'preview'
            
        except Exception as e:
            raise UserError(_('Error parsing file: %s') % str(e))
        
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'fursa.bulk.import.wizard',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }

    def action_import(self):
        """Execute the import."""
        self.ensure_one()
        
        if not self.file:
            raise UserError(_('Please upload a file.'))
        
        # Decode file
        file_data = base64.b64decode(self.file)
        csv_data = io.StringIO(file_data.decode('utf-8'))
        reader = csv.DictReader(csv_data)
        
        imported = 0
        updated = 0
        skipped = 0
        errors = 0
        log_lines = []
        
        for idx, row in enumerate(reader, start=1):
            try:
                email = row.get('email', '').strip()
                
                if not email:
                    skipped += 1
                    log_lines.append(f"Row {idx}: Skipped - No email provided")
                    continue
                
                # Check for existing record
                existing = self.env['fursa.mentee.profile'].search([
                    ('email', '=', email)
                ], limit=1)
                
                vals = {
                    'name': row.get('name', ''),
                    'email': email,
                    'phone': row.get('phone', ''),
                    'gender': row.get('gender', ''),
                    'occupation_profile': row.get('occupation_profile', ''),
                    'registration_source': 'import',
                }
                
                if existing:
                    if self.update_existing:
                        existing.write(vals)
                        updated += 1
                        log_lines.append(f"Row {idx}: Updated - {email}")
                    elif self.skip_duplicates:
                        skipped += 1
                        log_lines.append(f"Row {idx}: Skipped - Duplicate email {email}")
                    else:
                        errors += 1
                        log_lines.append(f"Row {idx}: Error - Duplicate email {email}")
                else:
                    self.env['fursa.mentee.profile'].create(vals)
                    imported += 1
                    log_lines.append(f"Row {idx}: Imported - {email}")
                
            except Exception as e:
                errors += 1
                log_lines.append(f"Row {idx}: Error - {str(e)}")
        
        self.write({
            'state': 'done',
            'total_records': idx,
            'imported_count': imported,
            'updated_count': updated,
            'skipped_count': skipped,
            'error_count': errors,
            'log_message': '\n'.join(log_lines),
        })
        
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'fursa.bulk.import.wizard',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }

    def action_download_template(self):
        """Download CSV template."""
        template_data = "name,email,phone,gender,occupation_profile,date_of_birth,education_level\n"
        template_data += "John Doe,john@example.com,+254712345678,male,student,1995-05-15,undergraduate\n"
        
        return {
            'type': 'ir.actions.act_url',
            'url': f'data:text/csv;base64,{base64.b64encode(template_data.encode()).decode()}',
            'target': 'self',
        }


class BulkImportLine(models.TransientModel):
    """Preview line for bulk import."""
    _name = 'fursa.bulk.import.line'
    _description = 'Bulk Import Preview Line'

    wizard_id = fields.Many2one(
        'fursa.bulk.import.wizard',
        string='Wizard',
        required=True,
        ondelete='cascade'
    )
    
    name = fields.Char(string='Name')
    email = fields.Char(string='Email')
    phone = fields.Char(string='Phone')
    gender = fields.Char(string='Gender')
    occupation_profile = fields.Char(string='Occupation')
