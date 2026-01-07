# -*- coding: utf-8 -*-
{
    'name': 'FURSA Core',
    'version': '1.0.0',
    'category': 'FURSA',
    'summary': 'Core module for FURSA Youth Management Information System',
    'description': """
        FURSA Core Module
        =================
        Provides base models, mixins, and shared utilities for the FURSA ecosystem.
        
        Features:
        - Geospatial mixin for proximity search
        - Base security groups and access control
        - Common utilities and helpers
    """,
    'author': 'Swahilipot Hub Foundation',
    'website': 'https://www.swahilipothub.co.ke',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'mail',
        'portal',
        'web',
    ],
    'data': [
        'security/fursa_security.xml',
        'security/ir.model.access.csv',
        'data/ir_sequence_data.xml',
        'views/fursa_menus.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
