# -*- coding: utf-8 -*-
{
    'name': 'FURSA Youth Database',
    'version': '1.0.0',
    'category': 'FURSA',
    'summary': 'Youth Database and Profile Management for FURSA',
    'description': """
        FURSA Youth Database Module
        ============================
        Manages youth profiles, registration, skills assessment, and privacy controls.
        
        Features:
        - Youth profile management with unique FURSA ID
        - Skills and interests assessment
        - Profile completion tracking and gamification
        - Social media integration for registration
        - Privacy controls and GDPR compliance
        - Data management tools (import, export, deduplication)
    """,
    'author': 'Swahilipot Hub Foundation',
    'website': 'https://www.swahilipothub.co.ke',
    'license': 'LGPL-3',
    'depends': [
        'fursa_core',
        'survey',
        'portal',
        'mail',
        'contacts',
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/fursa_youth_security.xml',
        'data/skill_data.xml',
        'data/interest_data.xml',
        'views/mentee_profile_views.xml',
        'views/skill_views.xml',
        'views/interest_views.xml',
        'views/portal_templates.xml',
        'wizard/duplicate_detection_views.xml',
        'wizard/bulk_import_views.xml',
        'views/menu_views.xml',
    ],
    'demo': [],
    'installable': True,
    'application': False,
    'auto_install': False,
}
