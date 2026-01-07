# -*- coding: utf-8 -*-
{
    'name': 'FURSA Intervention Management',
    'version': '1.0.0',
    'category': 'FURSA',
    'summary': 'Manage Service Providers, Programs, and Interventions',
    'description': """
        FURSA Intervention Management Module
        ====================================
        Manages the ecosystem of service providers and their interventions.
        
        Features:
        - Service Provider registration and verification
        - Program and Event management
        - Geospatial mapping of providers and programs
        - Outcome monitoring and impact measurement
    """,
    'author': 'Swahilipot Hub Foundation',
    'website': 'https://www.swahilipothub.co.ke',
    'license': 'LGPL-3',
    'depends': [
        'fursa_core',
        'event',
        'crm',
        'website_event',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/service_provider_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
